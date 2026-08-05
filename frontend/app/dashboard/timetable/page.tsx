'use client';

import { useState, useCallback } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion, AnimatePresence } from 'framer-motion';
import { DndContext, DragEndEvent, DragOverlay, useDraggable, useDroppable, DragStartEvent } from '@dnd-kit/core';
import toast from 'react-hot-toast';
import {
  Calendar, Zap, Download, RefreshCw, AlertTriangle, CheckCircle2,
  FileSpreadsheet, FileText, Printer, Eye, Settings2, Grid3X3
} from 'lucide-react';
import type { TimetableVersion, TimetableEntry, Section, DayOfWeek } from '@/types';
import { useAuthStore } from '@/store/auth';
import { useRealtime } from '@/hooks/useRealtime';

const DAYS: DayOfWeek[] = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
const DAY_LABELS = { monday: 'Mon', tuesday: 'Tue', wednesday: 'Wed', thursday: 'Thu', friday: 'Fri', saturday: 'Sat' };
const SUBJECT_COLORS: Record<string, string> = {
  theory: 'slot-theory',
  laboratory: 'slot-laboratory',
  elective: 'slot-elective',
  tutorial: 'slot-elective',
};

// ─── Draggable Entry ─────────────────────────────────────────
function DraggableEntry({ entry, onView }: { entry: TimetableEntry; onView: (e: TimetableEntry) => void }) {
  const { attributes, listeners, setNodeRef, isDragging } = useDraggable({ id: entry.id, data: entry });
  const colorClass = SUBJECT_COLORS[entry.is_lab_session ? 'laboratory' : 'theory'];

  return (
    <div
      ref={setNodeRef}
      {...listeners}
      {...attributes}
      className={`timetable-slot ${colorClass} ${isDragging ? 'dragging' : ''}`}
      onClick={(e) => { e.stopPropagation(); onView(entry); }}
    >
      <div className="font-semibold truncate">{entry.subject_code || entry.subject_name?.slice(0, 15)}</div>
      <div className="text-xs mt-1 opacity-70 truncate">{entry.faculty_name?.split(' ').pop()}</div>
      <div className="text-xs opacity-60 truncate">{entry.room_code || entry.room_name}</div>
      {entry.is_lab_session && (
        <span className="absolute top-1 right-1 text-xs bg-green-400 text-green-900 rounded px-1" style={{ fontSize: '0.6rem' }}>LAB</span>
      )}
    </div>
  );
}

// ─── Droppable Cell ──────────────────────────────────────────
function DroppableCell({
  day, slotId, children, isEmpty
}: {
  day: DayOfWeek; slotId: string; children: React.ReactNode; isEmpty: boolean;
}) {
  const { isOver, setNodeRef } = useDroppable({ id: `${day}::${slotId}` });

  return (
    <div
      ref={setNodeRef}
      className={`timetable-cell ${isOver && isEmpty ? 'drag-over' : ''}`}
      style={{ minHeight: 90 }}
    >
      {children}
    </div>
  );
}

// ─── Generate Dialog ─────────────────────────────────────────
function GenerateDialog({ onClose, onGenerated }: { onClose: () => void; onGenerated: () => void }) {
  const [params, setParams] = useState({
    academic_year: '2026-27',
    semester: 1,
    population_size: 50,
    generations: 200,
    label: 'Auto-Generated',
  });
  const [generating, setGenerating] = useState(false);

  const generate = async () => {
    setGenerating(true);
    try {
      const result = await api.generateTimetable(params) as { success: boolean; version_id: string; fitness_score: number };
      toast.success(`Timetable generated! Fitness: ${result.fitness_score?.toFixed(1)}`);
      onGenerated();
      onClose();
    } catch (err: unknown) {
      toast.error((err as Error).message || 'Generation failed');
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content p-8" onClick={(e) => e.stopPropagation()}>
        <h2 className="text-xl font-bold mb-2 flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
          <Zap className="w-5 h-5" style={{ color: 'var(--color-primary-light)' }} />
          Generate AI Timetable
        </h2>
        <p className="text-sm mb-6" style={{ color: 'var(--text-secondary)' }}>
          Uses Genetic Algorithm + CSP to generate a conflict-free, optimized timetable.
        </p>

        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Academic Year</label>
              <input className="input" value={params.academic_year} onChange={(e) => setParams({ ...params, academic_year: e.target.value })} />
            </div>
            <div>
              <label className="label">Semester</label>
              <select className="input" value={params.semester} onChange={(e) => setParams({ ...params, semester: Number(e.target.value) })} style={{ cursor: 'pointer' }}>
                {[1, 2, 3, 4, 5, 6, 7, 8].map((s) => <option key={s} value={s} style={{ background: 'var(--bg-card)' }}>Semester {s}</option>)}
              </select>
            </div>
          </div>
          <div>
            <label className="label">Label</label>
            <input className="input" value={params.label} onChange={(e) => setParams({ ...params, label: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Population Size ({params.population_size})</label>
              <input type="range" min={20} max={200} step={10} value={params.population_size} onChange={(e) => setParams({ ...params, population_size: Number(e.target.value) })} className="w-full" />
            </div>
            <div>
              <label className="label">Generations ({params.generations})</label>
              <input type="range" min={50} max={1000} step={50} value={params.generations} onChange={(e) => setParams({ ...params, generations: Number(e.target.value) })} className="w-full" />
            </div>
          </div>

          <div className="rounded-xl p-4 text-sm" style={{ background: 'rgba(99,102,241,0.08)', border: '1px solid rgba(99,102,241,0.2)', color: 'var(--text-secondary)' }}>
            ⏱ Estimated time: ~{Math.round((params.population_size * params.generations) / 5000)} minutes for large datasets
          </div>
        </div>

        <div className="flex gap-3 mt-6">
          <button onClick={onClose} className="btn btn-secondary flex-1">Cancel</button>
          <button onClick={generate} disabled={generating} className="btn btn-primary flex-1">
            {generating ? (
              <span className="flex items-center gap-2">
                <span className="spinner" style={{ width: 16, height: 16 }} />
                Generating...
              </span>
            ) : (
              <span className="flex items-center gap-2"><Zap className="w-4 h-4" /> Generate</span>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

// ─── Entry Detail Modal ───────────────────────────────────────
function EntryDetailModal({ entry, onClose }: { entry: TimetableEntry; onClose: () => void }) {
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content p-6 max-w-sm" onClick={(e) => e.stopPropagation()}>
        <h3 className="text-lg font-bold mb-4">{entry.subject_name}</h3>
        <div className="space-y-3 text-sm">
          {[
            ['Code', entry.subject_code],
            ['Faculty', entry.faculty_name],
            ['Section', entry.section_name],
            ['Room', entry.room_name],
            ['Day', entry.day.charAt(0).toUpperCase() + entry.day.slice(1)],
            ['Time', `${entry.start_time} – ${entry.end_time}`],
            ['Type', entry.is_lab_session ? 'Laboratory' : 'Theory'],
          ].map(([label, value]) => (
            <div key={label} className="flex justify-between py-2 border-b" style={{ borderColor: 'var(--border-color)' }}>
              <span style={{ color: 'var(--text-muted)' }}>{label}</span>
              <span className="font-medium" style={{ color: 'var(--text-primary)' }}>{value || '—'}</span>
            </div>
          ))}
        </div>
        <button onClick={onClose} className="btn btn-secondary w-full mt-4">Close</button>
      </div>
    </div>
  );
}

// ─── Main Timetable Page ──────────────────────────────────────
export default function TimetablePage() {
  const user = useAuthStore((s) => s.user);
  const qc = useQueryClient();
  const [showGenerate, setShowGenerate] = useState(false);
  const [selectedVersion, setSelectedVersion] = useState<string | null>(null);
  const [selectedSection, setSelectedSection] = useState<string>('');
  const [viewEntry, setViewEntry] = useState<TimetableEntry | null>(null);
  const [activeEntry, setActiveEntry] = useState<TimetableEntry | null>(null);

  const isAdmin = user?.role === 'super_admin' || user?.role === 'admin';

  // Real-time updates
  useRealtime('timetable_entries', () => {
    qc.invalidateQueries({ queryKey: ['timetable-entries'] });
  });

  const { data: versions } = useQuery<TimetableVersion[]>({
    queryKey: ['timetable-versions'],
    queryFn: () => api.getTimetableVersions() as Promise<TimetableVersion[]>,
  });

  const { data: sections } = useQuery<Section[]>({
    queryKey: ['sections'],
    queryFn: () => api.getSections() as Promise<Section[]>,
  });

  const activeVersionId = selectedVersion || versions?.find((v) => v.status === 'published')?.id || versions?.[0]?.id;

  const { data: entries, isLoading: entriesLoading } = useQuery<TimetableEntry[]>({
    queryKey: ['timetable-entries', activeVersionId, selectedSection],
    queryFn: () => api.getTimetableEntries(activeVersionId!, selectedSection ? { section_id: selectedSection } : {}) as Promise<TimetableEntry[]>,
    enabled: !!activeVersionId,
  });

  const { data: timeSlots } = useQuery({
    queryKey: ['time-slots-from-entries'],
    queryFn: async () => {
      const slots: Array<{ id: string; label: string; slot_number: number; start_time: string; end_time: string }> = [];
      const seen = new Set<string>();
      if (entries) {
        for (const e of entries) {
          if (!seen.has(e.time_slot_id)) {
            seen.add(e.time_slot_id);
            slots.push({ id: e.time_slot_id, label: e.slot_label || '', slot_number: e.slot_number || 0, start_time: e.start_time || '', end_time: e.end_time || '' });
          }
        }
      }
      return slots.sort((a, b) => a.slot_number - b.slot_number);
    },
    enabled: !!entries,
  });

  const moveMutation = useMutation({
    mutationFn: ({ entryId, day, slotId, roomId }: { entryId: string; day: string; slotId: string; roomId: string }) =>
      api.moveEntry(entryId, { day, time_slot_id: slotId, room_id: roomId }),
    onSuccess: () => {
      toast.success('Entry moved successfully');
      qc.invalidateQueries({ queryKey: ['timetable-entries'] });
    },
    onError: (e: Error) => toast.error(e.message || 'Could not move entry'),
  });

  const publishMutation = useMutation({
    mutationFn: (versionId: string) => api.publishVersion(versionId),
    onSuccess: () => {
      toast.success('Timetable published!');
      qc.invalidateQueries({ queryKey: ['timetable-versions'] });
    },
  });

  // Build grid: day -> slotId -> entry
  const grid = useCallback(() => {
    const g: Record<string, Record<string, TimetableEntry>> = {};
    for (const day of DAYS) g[day] = {};
    if (entries) {
      for (const entry of entries) {
        if (entry.day && entry.time_slot_id) {
          g[entry.day][entry.time_slot_id] = entry;
        }
      }
    }
    return g;
  }, [entries])();

  const handleDragStart = (event: DragStartEvent) => {
    const entry = entries?.find((e) => e.id === event.active.id);
    setActiveEntry(entry || null);
  };

  const handleDragEnd = (event: DragEndEvent) => {
    setActiveEntry(null);
    if (!event.over) return;
    const [day, slotId] = (event.over.id as string).split('::');
    const entry = entries?.find((e) => e.id === event.active.id);
    if (!entry || !day || !slotId) return;
    if (entry.day === day && entry.time_slot_id === slotId) return;

    moveMutation.mutate({
      entryId: entry.id,
      day,
      slotId,
      roomId: entry.room_id,
    });
  };

  const handleExportCSV = async () => {
    const response = await api.exportCSV({ version_id: activeVersionId });
    const blob = await (response as Response).blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'timetable.csv'; a.click();
  };

  const handleExportExcel = async () => {
    const token = (await import('@/lib/supabase/client')).getSupabaseClient();
    const session = await token.auth.getSession();
    const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'}/export/timetable/excel?version_id=${activeVersionId}`, {
      headers: { Authorization: `Bearer ${session.data.session?.access_token}` },
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'timetable.xlsx'; a.click();
  };

  const handlePrint = () => window.print();

  const slots = timeSlots || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <Calendar className="w-6 h-6" style={{ color: 'var(--color-primary-light)' }} />
            Timetable
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            {entries?.length ?? 0} slots scheduled
          </p>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          {/* Version Selector */}
          <select
            id="version-select"
            value={selectedVersion || activeVersionId || ''}
            onChange={(e) => setSelectedVersion(e.target.value)}
            className="input text-sm"
            style={{ width: 200, cursor: 'pointer' }}
          >
            {versions?.map((v) => (
              <option key={v.id} value={v.id} style={{ background: 'var(--bg-card)' }}>
                {v.label} ({v.status})
              </option>
            ))}
          </select>

          {/* Section Filter */}
          <select
            id="section-filter"
            value={selectedSection}
            onChange={(e) => setSelectedSection(e.target.value)}
            className="input text-sm"
            style={{ width: 160, cursor: 'pointer' }}
          >
            <option value="" style={{ background: 'var(--bg-card)' }}>All Sections</option>
            {sections?.map((s) => (
              <option key={s.id} value={s.id} style={{ background: 'var(--bg-card)' }}>{s.name}</option>
            ))}
          </select>

          {/* Action Buttons */}
          <button onClick={handleExportCSV} id="export-csv" className="btn btn-secondary text-xs py-2 px-3 gap-1">
            <FileText className="w-3 h-3" /> CSV
          </button>
          <button onClick={handleExportExcel} id="export-excel" className="btn btn-secondary text-xs py-2 px-3 gap-1">
            <FileSpreadsheet className="w-3 h-3" /> Excel
          </button>
          <button onClick={handlePrint} id="print-btn" className="btn btn-secondary text-xs py-2 px-3 gap-1">
            <Printer className="w-3 h-3" /> Print
          </button>

          {isAdmin && activeVersionId && (
            <button
              id="publish-btn"
              onClick={() => publishMutation.mutate(activeVersionId)}
              disabled={publishMutation.isPending}
              className="btn btn-success text-xs py-2 px-3 gap-1"
            >
              <CheckCircle2 className="w-3 h-3" /> Publish
            </button>
          )}

          {isAdmin && (
            <button id="generate-btn" onClick={() => setShowGenerate(true)} className="btn btn-primary gap-2">
              <Zap className="w-4 h-4" />
              Generate AI
            </button>
          )}
        </div>
      </div>

      {/* Timetable Grid */}
      {entriesLoading ? (
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <span className="spinner mx-auto mb-4" style={{ width: 40, height: 40 }} />
            <p style={{ color: 'var(--text-muted)' }}>Loading timetable...</p>
          </div>
        </div>
      ) : !activeVersionId ? (
        <div className="glass-card p-12 text-center">
          <Grid3X3 className="w-12 h-12 mx-auto mb-4" style={{ color: 'var(--text-muted)' }} />
          <h3 className="text-lg font-semibold mb-2">No Timetable Yet</h3>
          <p className="text-sm mb-4" style={{ color: 'var(--text-secondary)' }}>Generate an AI-powered timetable to get started.</p>
          {isAdmin && (
            <button onClick={() => setShowGenerate(true)} className="btn btn-primary">
              <Zap className="w-4 h-4" /> Generate Timetable
            </button>
          )}
        </div>
      ) : (
        <DndContext onDragStart={handleDragStart} onDragEnd={handleDragEnd}>
          <div className="timetable-scroll-container">
            <table style={{ width: '100%', borderCollapse: 'separate', borderSpacing: 1, background: 'var(--border-color)' }}>
              <thead>
                <tr>
                  <th style={{ background: 'var(--bg-secondary)', padding: '12px 16px', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textAlign: 'left', minWidth: 100 }}>
                    Day / Period
                  </th>
                  {slots.map((slot) => (
                    <th key={slot.id} style={{ background: 'var(--bg-secondary)', padding: '10px 8px', fontSize: '0.75rem', textAlign: 'center', minWidth: 120 }}>
                      <div className="font-semibold" style={{ color: 'var(--text-primary)' }}>{slot.label}</div>
                      <div style={{ color: 'var(--text-muted)', fontSize: '0.65rem' }}>{slot.start_time}–{slot.end_time}</div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {DAYS.map((day) => (
                  <tr key={day}>
                    <td className={`day-${day}`} style={{ padding: '10px 16px', fontSize: '0.8rem', fontWeight: 700, color: 'white', verticalAlign: 'middle', minWidth: 100 }}>
                      {DAY_LABELS[day]}
                    </td>
                    {slots.map((slot) => {
                      const entry = grid[day]?.[slot.id];
                      return (
                        <td key={slot.id} style={{ background: 'var(--bg-card)', padding: 4, verticalAlign: 'top' }}>
                          <DroppableCell day={day} slotId={slot.id} isEmpty={!entry}>
                            {entry && (
                              <DraggableEntry
                                entry={entry}
                                onView={(e) => setViewEntry(e)}
                              />
                            )}
                          </DroppableCell>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <DragOverlay>
            {activeEntry && (
              <div className={`timetable-slot ${SUBJECT_COLORS[activeEntry.is_lab_session ? 'laboratory' : 'theory']} opacity-90 shadow-2xl`}>
                <div className="font-semibold">{activeEntry.subject_name}</div>
                <div className="text-xs">{activeEntry.faculty_name}</div>
              </div>
            )}
          </DragOverlay>
        </DndContext>
      )}

      {/* Modals */}
      {showGenerate && (
        <GenerateDialog
          onClose={() => setShowGenerate(false)}
          onGenerated={() => qc.invalidateQueries({ queryKey: ['timetable-versions'] })}
        />
      )}
      {viewEntry && <EntryDetailModal entry={viewEntry} onClose={() => setViewEntry(null)} />}
    </div>
  );
}
