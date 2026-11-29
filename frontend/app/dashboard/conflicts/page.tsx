'use client';

import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import {
  AlertTriangle, CheckCircle2, ShieldAlert, Wrench, RefreshCw,
  Filter, Building2, Users, Beaker, Calendar, ChevronRight
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, StatusBadge } from '@/components/ui';
import type { TimetableVersion, Conflict } from '@/types';
import toast from 'react-hot-toast';

export default function ConflictCenterPage() {
  const queryClient = useQueryClient();
  const [selectedVersionId, setSelectedVersionId] = useState<string>('');
  const [selectedSeverity, setSelectedSeverity] = useState<string>('all');
  const [isRepairing, setIsRepairing] = useState(false);

  const { data: versions } = useQuery<TimetableVersion[]>({
    queryKey: ['conflicts-versions'],
    queryFn: () => api.getTimetableVersions(),
  });

  const activeVersionId = selectedVersionId || (versions && versions[0]?.id) || '';

  const { data: conflicts, isLoading, refetch } = useQuery<Conflict[]>({
    queryKey: ['conflicts-list', activeVersionId],
    queryFn: () => api.getConflicts(activeVersionId),
  });

  const filteredConflicts = (conflicts || []).filter((c) => {
    if (selectedSeverity !== 'all' && c.severity !== selectedSeverity) return false;
    return true;
  });

  const handleAutoRepair = async () => {
    setIsRepairing(true);
    toast.loading('Invoking Phase 4 Intelligent Repair Engine...', { id: 'repair' });
    try {
      const res = await api.repairTimetable({
        version_id: activeVersionId,
        enable_local_search: true,
      });
      queryClient.invalidateQueries({ queryKey: ['conflicts-list'] });
      toast.success(res.message || 'Collisions resolved cleanly with minimal perturbation!', { id: 'repair' });
    } catch {
      toast.error('Repair failed', { id: 'repair' });
    } finally {
      setIsRepairing(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(239, 68, 68, 0.15), rgba(245, 158, 11, 0.1))', borderColor: 'rgba(239, 68, 68, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-rose-600 shadow-lg shadow-rose-500/30">
            <ShieldAlert className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">Live Conflict Detection Center</h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/30">
                Constraint Guard
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Active surveillance of H1–H20 hard collisions and S1–S14 soft preference discrepancies.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={() => refetch()}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold bg-white/10 hover:bg-white/15 text-white border border-white/10 transition-all"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Audit Now</span>
          </button>
          <button
            onClick={handleAutoRepair}
            disabled={isRepairing || filteredConflicts.length === 0}
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-rose-600 hover:bg-rose-500 text-white shadow-lg shadow-rose-600/30 transition-all disabled:opacity-50"
          >
            <Wrench className="w-3.5 h-3.5" />
            <span>Auto-Repair All Collisions</span>
          </button>
        </div>
      </div>

      {/* Filters Toolbar */}
      <div className="p-4 rounded-xl border bg-white/5 border-white/10 flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-1.5 text-xs text-slate-300">
            <span className="font-semibold">Timetable Version:</span>
            <select
              value={activeVersionId}
              onChange={(e) => setSelectedVersionId(e.target.value)}
              className="text-xs font-bold rounded-lg px-2.5 py-1.5 outline-none border bg-slate-900 border-white/15 text-white cursor-pointer"
            >
              {(versions || []).map((v) => (
                <option key={v.id} value={v.id}>{v.label || 'Timetable'} (Sem {v.semester})</option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-1.5 text-xs text-slate-300">
            <span className="font-semibold">Severity:</span>
            <select
              value={selectedSeverity}
              onChange={(e) => setSelectedSeverity(e.target.value)}
              className="text-xs font-bold rounded-lg px-2.5 py-1.5 outline-none border bg-slate-900 border-white/15 text-white cursor-pointer"
            >
              <option value="all">All Severities</option>
              <option value="critical">Critical / Hard Violations</option>
              <option value="warning">Warnings / Soft Preferences</option>
            </select>
          </div>
        </div>

        <div className="flex items-center gap-2 text-xs">
          <span className="px-2.5 py-1 rounded bg-rose-500/20 text-rose-300 border border-rose-500/30 font-bold">
            {filteredConflicts.length} Active Conflicts Detected
          </span>
        </div>
      </div>

      {/* Conflict List */}
      <Card>
        <CardHeader>
          <CardTitle>Identified Collisions & Recommendations</CardTitle>
        </CardHeader>
        <CardContent>
          {filteredConflicts.length === 0 ? (
            <div className="p-8 text-center flex flex-col items-center">
              <CheckCircle2 className="w-12 h-12 text-emerald-400 mb-2" />
              <p className="text-sm font-bold text-white">Zero Hard Violations Detected</p>
              <p className="text-xs text-slate-400 mt-1 max-w-sm">
                The current timetable strictly satisfies all 20 hard constraints (H1 to H20). Faculty, sections, and classrooms are 100% collision-free.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {filteredConflicts.map((c, i) => (
                <div
                  key={c.id || i}
                  className="p-4 rounded-xl border border-rose-500/20 bg-rose-500/5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                >
                  <div className="flex items-start gap-3">
                    <div className="w-8 h-8 rounded-lg bg-rose-500/20 text-rose-400 flex items-center justify-center flex-shrink-0 mt-0.5">
                      <AlertTriangle className="w-4 h-4" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-bold text-white">{c.conflict_type}</span>
                        <span className="text-[10px] uppercase font-bold px-1.5 py-0.2 rounded bg-rose-500/30 text-rose-300">
                          {c.severity || 'CRITICAL'}
                        </span>
                      </div>
                      <p className="text-xs text-slate-300 mt-1">{c.description || 'Simultaneous double booking detected'}</p>
                      <p className="text-[11px] text-slate-400 mt-1">
                        Recommended: {c.recommended_action || 'Reassign session to vacant room or run auto-repair.'}
                      </p>
                    </div>
                  </div>

                  <button
                    onClick={handleAutoRepair}
                    className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-rose-600 hover:bg-rose-500 text-white self-end sm:self-center transition-all flex items-center gap-1.5"
                  >
                    <Wrench className="w-3.5 h-3.5" />
                    <span>Repair Conflict</span>
                  </button>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
