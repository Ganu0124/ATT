'use client';

import { useState, useCallback, useMemo } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { DndContext, DragOverlay, useDraggable, useDroppable, DragStartEvent, DragEndEvent } from '@dnd-kit/core';
import toast from 'react-hot-toast';
import {
  Sliders, Calendar, AlertTriangle, CheckCircle2, Lock, Unlock,
  RefreshCw, Wrench, Send, Beaker, Clock, ShieldAlert, X, Edit3, Trash2
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, StatusBadge, Modal } from '@/components/ui';
import type { TimetableVersion, TimetableEntry, Section, DayOfWeek, Profile, Room } from '@/types';
import { useAuthStore } from '@/store/auth';
import Link from 'next/link';

interface EditorConflictItem {
  code?: string;
  message?: string;
  entity?: string;
  [key: string]: unknown;
}

const DAYS: DayOfWeek[] = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
const DAY_LABELS = { monday: 'Mon', tuesday: 'Tue', wednesday: 'Wed', thursday: 'Thu', friday: 'Fri', saturday: 'Sat' };

function DraggableSessionCard({
  entry,
  onEdit,
  onToggleLock,
}: {
  entry: TimetableEntry;
  onEdit: (e: TimetableEntry) => void;
  onToggleLock: (e: TimetableEntry) => void;
}) {
  const { attributes, listeners, setNodeRef, isDragging } = useDraggable({
    id: entry.id,
    data: entry,
    disabled: entry.is_locked,
  });

  return (
    <div
      ref={setNodeRef}
      {...listeners}
      {...attributes}
      className={`p-2.5 rounded-xl border text-xs flex flex-col justify-between transition-all select-none ${
        isDragging ? 'opacity-40 scale-95' : 'hover:border-indigo-400/50'
      } ${
        entry.is_locked
          ? 'bg-amber-500/10 border-amber-500/30'
          : entry.is_lab_session
          ? 'bg-emerald-500/15 border-emerald-500/30'
          : 'bg-indigo-500/15 border-indigo-500/30'
      }`}
      onClick={(e) => {
        e.stopPropagation();
        onEdit(entry);
      }}
    >
      <div className="flex items-start justify-between gap-1">
        <span className="font-bold text-white truncate">{entry.subject_code || entry.subject_name}</span>
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            onToggleLock(entry);
          }}
          className="text-slate-400 hover:text-white p-0.5"
          title={entry.is_locked ? 'Unlock session' : 'Lock session to this slot'}
        >
          {entry.is_locked ? (
            <Lock className="w-3 h-3 text-amber-400" />
          ) : (
            <Unlock className="w-3 h-3 text-slate-500" />
          )}
        </button>
      </div>

      <p className="text-[11px] text-slate-300 truncate mt-1">{entry.faculty_name?.split(' ').pop() || 'Faculty'}</p>

      <div className="flex items-center justify-between text-[10px] text-slate-400 mt-2 pt-1 border-t border-white/5">
        <span className="flex items-center gap-0.5 text-indigo-300 font-semibold truncate">
          <Beaker className="w-2.5 h-2.5" />
          {entry.room_code || entry.room_name || 'Room'}
        </span>
        {entry.is_lab_session && (
          <span className="bg-emerald-500/30 text-emerald-300 font-bold px-1 rounded text-[9px]">
            LAB
          </span>
        )}
      </div>
    </div>
  );
}

function DroppableSlotCell({
  day,
  slotId,
  children,
  isEmpty,
}: {
  day: DayOfWeek;
  slotId: string;
  children: React.ReactNode;
  isEmpty: boolean;
}) {
  const { isOver, setNodeRef } = useDroppable({ id: `${day}::${slotId}` });

  return (
    <div
      ref={setNodeRef}
      className={`min-h-[96px] p-1.5 rounded-xl border transition-all ${
        isOver && isEmpty
          ? 'bg-indigo-500/20 border-indigo-400 ring-2 ring-indigo-400/30'
          : isEmpty
          ? 'bg-white/[0.02] border-white/5 hover:border-white/10'
          : 'bg-white/[0.04] border-white/10'
      }`}
    >
      {children}
    </div>
  );
}

export default function InteractiveEditorPage() {
  const queryClient = useQueryClient();
  const user = useAuthStore((s) => s.user);

  const [selectedVersionId, setSelectedVersionId] = useState<string>('');
  const [selectedSectionId, setSelectedSectionId] = useState<string>('sec_mca_1');
  const [activeEntry, setActiveEntry] = useState<TimetableEntry | null>(null);
  const [editingEntry, setEditingEntry] = useState<TimetableEntry | null>(null);
  const [conflicts, setConflicts] = useState<EditorConflictItem[]>([]);
  const [showConflictsModal, setShowConflictsModal] = useState(false);
  const [isRepairing, setIsRepairing] = useState(false);

  // Queries
  const { data: versions } = useQuery<TimetableVersion[]>({
    queryKey: ['editor-versions'],
    queryFn: () => api.getTimetableVersions(),
  });

  const activeVersion = useMemo(() => {
    if (!versions || versions.length === 0) return null;
    return versions.find((v) => v.id === selectedVersionId) || versions[0];
  }, [versions, selectedVersionId]);

  const { data: sections } = useQuery<Section[]>({
    queryKey: ['editor-sections'],
    queryFn: () => api.getSections(),
  });

  const { data: timeSlots } = useQuery({
    queryKey: ['editor-time-slots'],
    queryFn: () => api.getTimeSlots(),
  });

  const { data: rooms } = useQuery<Room[]>({
    queryKey: ['editor-rooms'],
    queryFn: () => api.getRooms(),
  });

  const { data: facultyList } = useQuery<Profile[]>({
    queryKey: ['editor-faculty'],
    queryFn: () => api.getFaculty(),
  });

  const activeSlots = useMemo(() => {
    return ((timeSlots || []) as Array<{ id: string; slot_number: number; label: string; start_time: string; end_time: string; is_break: boolean }>)
      .filter((s) => !s.is_break)
      .sort((a, b) => a.slot_number - b.slot_number);
  }, [timeSlots]);

  const { data: entries, isLoading: entriesLoading } = useQuery<TimetableEntry[]>({
    queryKey: ['editor-entries', activeVersion?.id, selectedSectionId],
    queryFn: () => api.getTimetableEntries(activeVersion?.id || '', { section_id: selectedSectionId }),
    enabled: !!activeVersion?.id,
  });

  // Drag and Drop Handler
  const handleDragStart = (event: DragStartEvent) => {
    const entry = event.active.data.current as TimetableEntry;
    setActiveEntry(entry);
  };

  const handleDragEnd = async (event: DragEndEvent) => {
    const { active, over } = event;
    setActiveEntry(null);

    if (!over || !active) return;
    const [targetDay, targetSlotId] = (over.id as string).split('::');
    const draggedEntry = active.data.current as TimetableEntry;

    if (draggedEntry.day === targetDay && draggedEntry.time_slot_id === targetSlotId) return;

    if (activeVersion?.status === 'published') {
      toast.error('Cannot modify published timetables. Please create a new draft version.');
      return;
    }

    // Prepare speculative entries for live validation
    const updatedEntries = (entries || []).map((e) =>
      e.id === draggedEntry.id ? { ...e, day: targetDay as DayOfWeek, time_slot_id: targetSlotId } : e
    );

    // Live validation against backend H1-H20
    toast.loading('Auditing proposed slot with backend validator...', { id: 'validate' });
    try {
      const report = await api.validateTimetable({
        version_id: activeVersion?.id,
        entries: updatedEntries as unknown as Record<string, unknown>[],
      });

      if (!report.is_valid && report.violations && report.violations.length > 0) {
        toast.dismiss('validate');
        toast.error(`Constraint Violation: ${report.violations[0].message || 'Conflict detected'}`);
        setConflicts(report.violations);
        setShowConflictsModal(true);
        return;
      }

      // Valid: Commit move to database
      await api.moveEntry(draggedEntry.id, {
        day: targetDay,
        time_slot_id: targetSlotId,
      });

      queryClient.invalidateQueries({ queryKey: ['editor-entries'] });
      toast.success('Session moved cleanly with 0 hard violations!', { id: 'validate' });
    } catch (err) {
      toast.dismiss('validate');
      toast.error('Error validating assignment move.');
    }
  };

  // Lock Toggle
  const handleToggleLock = async (entry: TimetableEntry) => {
    const updatedLock = !entry.is_locked;
    try {
      await api.moveEntry(entry.id, { is_locked: updatedLock });
      queryClient.invalidateQueries({ queryKey: ['editor-entries'] });
      toast.success(updatedLock ? 'Session locked to slot' : 'Session unlocked');
    } catch {
      toast.error('Could not toggle lock');
    }
  };

  // Partial Repair Trigger
  const handleTriggerRepair = async () => {
    setIsRepairing(true);
    toast.loading('Running Phase 4 Timetable Repair engine...', { id: 'repair' });
    try {
      const lockedIds = (entries || []).filter((e) => e.is_locked).map((e) => e.id);
      const res = await api.repairTimetable({
        version_id: activeVersion?.id,
        locked_assignment_ids: lockedIds,
        enable_local_search: true,
      });
      queryClient.invalidateQueries({ queryKey: ['editor-entries'] });
      toast.success(`Repair complete: ${res.message || 'Collisions resolved'}`, { id: 'repair' });
      setShowConflictsModal(false);
    } catch (e) {
      toast.error('Repair failed', { id: 'repair' });
    } finally {
      setIsRepairing(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(168, 85, 247, 0.1))', borderColor: 'rgba(99, 102, 241, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-indigo-600 shadow-lg shadow-indigo-500/30">
            <Sliders className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">Interactive Timetable Editor</h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                Memetic Refinement
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Drag-and-drop session placement with live H1–H20 constraint validation and Phase 4 partial repair.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={handleTriggerRepair}
            disabled={isRepairing}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold bg-white/10 hover:bg-white/15 text-white border border-white/10 transition-all"
          >
            <Wrench className="w-3.5 h-3.5 text-amber-400" />
            <span>Auto-Repair Conflicts</span>
          </button>
          <Link
            href="/dashboard/approvals"
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white shadow-lg shadow-indigo-600/30 transition-all"
          >
            <Send className="w-3.5 h-3.5" />
            <span>Submit for Approval</span>
          </Link>
        </div>
      </div>

      {/* Editor Controls Toolbar */}
      <div className="p-4 rounded-xl border bg-white/5 border-white/10 flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          {/* Version Selector */}
          <div className="flex items-center gap-1.5 text-xs text-slate-300">
            <span className="font-semibold">Version:</span>
            <select
              value={selectedVersionId || activeVersion?.id || ''}
              onChange={(e) => setSelectedVersionId(e.target.value)}
              className="text-xs font-bold rounded-lg px-2.5 py-1.5 outline-none border bg-slate-900 border-white/15 text-white cursor-pointer"
            >
              {(versions || []).map((v) => (
                <option key={v.id} value={v.id}>
                  {v.label || 'Timetable'} (Sem {v.semester}) — {v.status.toUpperCase()}
                </option>
              ))}
            </select>
          </div>

          {/* Section Selector */}
          <div className="flex items-center gap-1.5 text-xs text-slate-300">
            <span className="font-semibold">Section:</span>
            <select
              value={selectedSectionId}
              onChange={(e) => setSelectedSectionId(e.target.value)}
              className="text-xs font-bold rounded-lg px-2.5 py-1.5 outline-none border bg-slate-900 border-white/15 text-white cursor-pointer"
            >
              {(sections || []).map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Status Indicator */}
        <div className="flex items-center gap-3 text-xs">
          {activeVersion && <StatusBadge status={activeVersion.status} />}
          <span className="text-slate-400">Fitness: <strong className="text-emerald-400">{activeVersion?.fitness_score || 95}%</strong></span>
        </div>
      </div>

      {/* Drag & Drop Grid */}
      <DndContext onDragStart={handleDragStart} onDragEnd={handleDragEnd}>
        <div className="overflow-x-auto rounded-2xl border border-white/10 bg-white/[0.02] shadow-xl">
          <table className="w-full border-collapse">
            <thead>
              <tr className="border-b border-white/10 bg-black/40 text-slate-400 text-xs">
                <th className="p-3 font-semibold text-center w-24">Day</th>
                {activeSlots.map((slot) => (
                  <th key={slot.id} className="p-3 font-semibold text-center min-w-[140px]">
                    <div>{slot.label}</div>
                    <div className="text-[10px] font-normal text-slate-500">{slot.start_time} - {slot.end_time}</div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {DAYS.map((day) => (
                <tr key={day} className="hover:bg-white/[0.01]">
                  <td className="p-3 font-bold uppercase text-xs text-center border-r border-white/5 text-indigo-300 bg-white/[0.01]">
                    {DAY_LABELS[day]}
                  </td>
                  {activeSlots.map((slot) => {
                    const cellEntry = (entries || []).find(
                      (e) => (e.day || '').toLowerCase() === day && e.time_slot_id === slot.id
                    );

                    return (
                      <td key={slot.id} className="p-1.5 align-top border-r border-white/5 last:border-r-0">
                        <DroppableSlotCell day={day} slotId={slot.id} isEmpty={!cellEntry}>
                          {cellEntry && (
                            <DraggableSessionCard
                              entry={cellEntry}
                              onEdit={(e) => setEditingEntry(e)}
                              onToggleLock={handleToggleLock}
                            />
                          )}
                        </DroppableSlotCell>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Drag Overlay for smooth visual feedback */}
        <DragOverlay>
          {activeEntry ? (
            <div className="p-3 rounded-xl border border-indigo-400 bg-indigo-900/90 shadow-2xl text-xs text-white max-w-[160px]">
              <p className="font-bold">{activeEntry.subject_code || activeEntry.subject_name}</p>
              <p className="text-[11px] text-slate-300 mt-1">{activeEntry.faculty_name}</p>
            </div>
          ) : null}
        </DragOverlay>
      </DndContext>

      {/* Edit Session Modal */}
      {editingEntry && (
        <Modal
          isOpen={!!editingEntry}
          onClose={() => setEditingEntry(null)}
          title="Edit Scheduled Session"
          description={`Reassign classroom or faculty for ${editingEntry.subject_code || editingEntry.subject_name}`}
        >
          <div className="space-y-4 text-xs">
            <div>
              <label className="block text-slate-400 font-semibold mb-1">Subject</label>
              <input
                disabled
                value={`${editingEntry.subject_code} — ${editingEntry.subject_name}`}
                className="w-full bg-slate-900 border border-white/10 rounded-lg p-2.5 text-white"
              />
            </div>

            <div>
              <label className="block text-slate-400 font-semibold mb-1">Assigned Classroom / Lab</label>
              <select
                value={editingEntry.room_id}
                onChange={async (e) => {
                  const newRoomId = e.target.value;
                  await api.moveEntry(editingEntry.id, { room_id: newRoomId });
                  queryClient.invalidateQueries({ queryKey: ['editor-entries'] });
                  setEditingEntry(null);
                  toast.success('Room reassigned cleanly');
                }}
                className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
              >
                {(rooms || []).map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.code} — {r.name} (Cap {r.capacity}, Floor {r.floor || 1}, {r.tier || 'VERIFIED'})
                  </option>
                ))}
              </select>
            </div>

            <div className="pt-4 border-t border-white/10 flex items-center justify-between">
              <button
                type="button"
                onClick={() => handleToggleLock(editingEntry)}
                className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-amber-500/20 text-amber-300 font-semibold"
              >
                {editingEntry.is_locked ? <Unlock className="w-3.5 h-3.5" /> : <Lock className="w-3.5 h-3.5" />}
                <span>{editingEntry.is_locked ? 'Unlock Session' : 'Lock to this Slot'}</span>
              </button>
              <button
                type="button"
                onClick={() => setEditingEntry(null)}
                className="btn btn-secondary px-4 py-2"
              >
                Close
              </button>
            </div>
          </div>
        </Modal>
      )}

      {/* Conflicts Modal */}
      {showConflictsModal && (
        <Modal
          isOpen={showConflictsModal}
          onClose={() => setShowConflictsModal(false)}
          title="Constraint Collisions Detected"
          description="The proposed session movement violates academic or infrastructure rules"
        >
          <div className="space-y-4 text-xs">
            <div className="p-3 rounded-xl border border-rose-500/30 bg-rose-500/10 space-y-2">
              {conflicts.map((c, i) => (
                <div key={i} className="flex items-start gap-2 text-rose-300">
                  <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5 text-rose-400" />
                  <div>
                    <p className="font-bold">{(c.code as string) || 'HARD_CONSTRAINT_VIOLATION'}</p>
                    <p className="text-[11px] text-slate-300 mt-0.5">{(c.message as string) || 'Entity clash'}</p>
                  </div>
                </div>
              ))}
            </div>

            <div className="p-3 rounded-xl border border-indigo-500/20 bg-indigo-500/10 text-slate-300 space-y-1">
              <p className="font-semibold text-white">Recommended Action:</p>
              <p className="text-[11px]">
                Click <strong>Run Phase 4 Auto-Repair</strong> to let the constraint solver find the minimal-perturbation slot automatically.
              </p>
            </div>

            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowConflictsModal(false)}
                className="btn btn-secondary px-3 py-1.5 text-xs"
              >
                Cancel Move
              </button>
              <button
                type="button"
                onClick={handleTriggerRepair}
                className="btn btn-primary px-3 py-1.5 text-xs flex items-center gap-1.5"
              >
                <Wrench className="w-3.5 h-3.5" />
                <span>Run Phase 4 Auto-Repair</span>
              </button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}
