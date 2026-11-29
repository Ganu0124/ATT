'use client';

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import {
  GraduationCap, Calendar, Clock, Beaker, BookOpen,
  Download, MapPin, CheckCircle2, User, Sparkles
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui';
import type { TimetableEntry, Section } from '@/types';
import toast from 'react-hot-toast';

export default function StudentDashboard() {
  const user = useAuthStore((s) => s.user);
  const [selectedSectionId, setSelectedSectionId] = useState<string>('sec_mca_1');

  const { data: sections } = useQuery<Section[]>({
    queryKey: ['student-sections'],
    queryFn: () => api.getSections() as Promise<Section[]>,
  });

  const { data: entries, isLoading } = useQuery<TimetableEntry[]>({
    queryKey: ['student-timetable', selectedSectionId],
    queryFn: () => api.getTimetableEntries('', { section_id: selectedSectionId }),
  });

  const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
  const dayNames = { monday: 'Monday', tuesday: 'Tuesday', wednesday: 'Wednesday', thursday: 'Thursday', friday: 'Friday', saturday: 'Saturday' };

  const handleDownload = () => {
    toast.success('Downloading student timetable (PDF)...');
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(6, 182, 212, 0.1))', borderColor: 'rgba(16, 185, 129, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-emerald-600 shadow-lg shadow-emerald-500/30">
            <GraduationCap className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">
                Student Academic Schedule
              </h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                Student Workspace
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Amrita Vishwa Vidyapeetham, Mysuru Campus • MCA Semester 1 (Batch 2026-27)
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={handleDownload}
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-600 hover:bg-emerald-500 text-white shadow-lg shadow-emerald-600/30 transition-all"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download Timetable</span>
          </button>
        </div>
      </div>

      {/* Cohort & Section Selector */}
      <div className="flex items-center justify-between p-4 rounded-xl border bg-white/5 border-white/10">
        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-slate-300">Viewing Class Section:</span>
          <select
            value={selectedSectionId}
            onChange={(e) => setSelectedSectionId(e.target.value)}
            className="text-xs font-bold rounded-lg px-3 py-1.5 outline-none border bg-slate-900 border-white/15 text-white cursor-pointer"
          >
            {(sections || []).map((s) => (
              <option key={s.id} value={s.id}>{s.name} (Sem {s.semester})</option>
            ))}
          </select>
        </div>

        <div className="flex items-center gap-4 text-xs text-slate-400">
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-indigo-500" />
            <span>Theory Lecture</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-emerald-500" />
            <span>Practical Lab</span>
          </div>
        </div>
      </div>

      {/* Daily Class Grid */}
      <div className="space-y-4">
        {days.map((d) => {
          const dayClasses = (entries || []).filter((e) => (e.day || '').toLowerCase() === d);
          return (
            <Card key={d}>
              <CardHeader className="py-3">
                <div className="flex items-center justify-between w-full">
                  <span className="text-xs font-bold uppercase tracking-wider text-emerald-400">
                    {dayNames[d as keyof typeof dayNames]}
                  </span>
                  <span className="text-xs text-slate-400 font-medium">
                    {dayClasses.length} Scheduled Periods
                  </span>
                </div>
              </CardHeader>
              <CardContent className="pt-3">
                {dayClasses.length === 0 ? (
                  <p className="text-xs text-slate-500 italic py-2">No scheduled lectures on this day.</p>
                ) : (
                  <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
                    {dayClasses.map((c, i) => (
                      <div
                        key={c.id || i}
                        className={`p-3 rounded-xl border flex flex-col justify-between ${
                          c.is_lab_session
                            ? 'bg-emerald-500/10 border-emerald-500/25'
                            : 'bg-white/5 border-white/10'
                        }`}
                      >
                        <div>
                          <div className="flex items-start justify-between gap-1">
                            <span className="text-xs font-bold text-white">{c.subject_code || c.subject_name}</span>
                            {c.is_lab_session && (
                              <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-emerald-500/30 text-emerald-300">
                                2h LAB
                              </span>
                            )}
                          </div>
                          <p className="text-[11px] text-slate-300 mt-1 font-medium">{c.subject_name}</p>
                          <p className="text-[11px] text-slate-400 mt-0.5 flex items-center gap-1">
                            <User className="w-3 h-3 text-slate-400" />
                            <span>{c.faculty_name}</span>
                          </p>
                        </div>

                        <div className="pt-2.5 mt-2.5 border-t border-white/10 flex items-center justify-between text-[11px]">
                          <span className="font-semibold text-emerald-300 flex items-center gap-1">
                            <MapPin className="w-3 h-3" />
                            {c.room_code || c.room_name || 'CR-101'}
                          </span>
                          <span className="text-slate-400">{c.start_time} - {c.end_time}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
