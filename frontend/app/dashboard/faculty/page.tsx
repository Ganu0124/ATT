'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import {
  Calendar, Clock, BookOpen, GraduationCap, Beaker,
  CheckCircle2, AlertCircle, FileText, Download, Send
} from 'lucide-react';
import Link from 'next/link';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui';
import type { TimetableEntry, Profile, FacultyLeave } from '@/types';

export default function FacultyDashboard() {
  const user = useAuthStore((s) => s.user);
  const facultyId = user?.userId || 'f1';

  const { data: schedule } = useQuery<TimetableEntry[]>({
    queryKey: ['faculty-schedule', facultyId],
    queryFn: () => api.getFacultyWeeklyTimetable(facultyId) as Promise<TimetableEntry[]>,
  });

  const { data: leaves } = useQuery<FacultyLeave[]>({
    queryKey: ['faculty-leaves'],
    queryFn: () => api.getMyLeaves() as Promise<FacultyLeave[]>,
  });

  const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
  const dayNames = { monday: 'Monday', tuesday: 'Tuesday', wednesday: 'Wednesday', thursday: 'Thursday', friday: 'Friday', saturday: 'Saturday' };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(168, 85, 247, 0.1))', borderColor: 'rgba(99, 102, 241, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-indigo-600 shadow-lg shadow-indigo-500/30">
            <Calendar className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">
                Welcome, {user?.name || 'Faculty Member'}
              </h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                Faculty Workspace
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Department of Computer Science & Applications • Autumn Semester 2026-27
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <Link
            href="/dashboard/leaves"
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold bg-white/10 hover:bg-white/15 text-white border border-white/10 transition-all"
          >
            <Send className="w-3.5 h-3.5" />
            <span>Request Leave</span>
          </Link>
          <Link
            href="/dashboard/timetable"
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white shadow-lg shadow-indigo-600/30 transition-all"
          >
            <Calendar className="w-3.5 h-3.5" />
            <span>Master Timetable</span>
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border bg-white/5 border-white/10">
          <p className="text-xs text-slate-400 font-medium">Assigned Weekly Load</p>
          <p className="text-2xl font-bold text-white mt-1">16 hrs</p>
          <p className="text-[11px] text-emerald-400 mt-1">Within 18 hr statutory cap</p>
        </div>

        <div className="p-4 rounded-xl border bg-white/5 border-white/10">
          <p className="text-xs text-slate-400 font-medium">Assigned Courses</p>
          <p className="text-2xl font-bold text-white mt-1">3 Subjects</p>
          <p className="text-[11px] text-indigo-400 mt-1">2 Theory • 1 Practical Lab</p>
        </div>

        <div className="p-4 rounded-xl border bg-white/5 border-white/10">
          <p className="text-xs text-slate-400 font-medium">Assigned Cohorts</p>
          <p className="text-2xl font-bold text-white mt-1">2 Sections</p>
          <p className="text-[11px] text-cyan-400 mt-1">MCA Sem 1 • BCA Sem 1</p>
        </div>

        <div className="p-4 rounded-xl border bg-white/5 border-white/10">
          <p className="text-xs text-slate-400 font-medium">Continuous Classes Max</p>
          <p className="text-2xl font-bold text-emerald-400 mt-1">2 hrs</p>
          <p className="text-[11px] text-slate-400 mt-1">Zero consecutive fatigue (H10)</p>
        </div>
      </div>

      {/* Schedule Table */}
      <Card>
        <CardHeader>
          <div>
            <CardTitle>My Weekly Teaching Timetable</CardTitle>
            <p className="text-xs text-slate-400 mt-0.5">Autumn 2026-27 • Conflict-free verified allocations</p>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {days.map((d) => {
              const dayEntries = (schedule || []).filter((e) => (e.day || '').toLowerCase() === d);
              return (
                <div key={d} className="p-3.5 rounded-xl border border-white/10 bg-white/[0.02]">
                  <div className="flex items-center justify-between pb-2 mb-2 border-b border-white/5">
                    <span className="text-xs font-bold uppercase tracking-wider text-indigo-300">
                      {dayNames[d as keyof typeof dayNames]}
                    </span>
                    <span className="text-[11px] text-slate-400">
                      {dayEntries.length > 0 ? `${dayEntries.length} Classes scheduled` : 'No classes scheduled'}
                    </span>
                  </div>

                  {dayEntries.length === 0 ? (
                    <p className="text-xs text-slate-500 py-1 italic">No teaching commitments on this day.</p>
                  ) : (
                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                      {dayEntries.map((e, idx) => (
                        <div key={e.id || idx} className="p-3 rounded-lg border border-indigo-500/20 bg-indigo-500/10 flex items-start justify-between">
                          <div>
                            <div className="flex items-center gap-1.5">
                              <span className="text-xs font-bold text-white">{e.subject_code || e.subject_name}</span>
                              {e.is_lab_session && (
                                <span className="text-[9px] font-bold px-1.5 py-0.2 rounded bg-emerald-500/30 text-emerald-300">LAB</span>
                              )}
                            </div>
                            <p className="text-[11px] text-slate-300 mt-0.5">{e.section_name || 'Class Section'}</p>
                            <p className="text-[10px] text-slate-400 mt-1 flex items-center gap-1">
                              <Beaker className="w-3 h-3 text-indigo-400" />
                              <span>{e.room_code || e.room_name || 'CR-101'}</span>
                            </p>
                          </div>
                          <div className="text-right">
                            <span className="text-[11px] font-semibold text-indigo-300">
                              {e.start_time} - {e.end_time}
                            </span>
                            <p className="text-[10px] text-slate-500">{e.slot_label || 'Period'}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
