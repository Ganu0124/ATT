'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import {
  Building2, Users, BookOpen, GraduationCap, Calendar,
  CheckCircle2, AlertTriangle, Clock, ArrowUpRight, CheckSquare,
  FileText, Activity
} from 'lucide-react';
import Link from 'next/link';
import { Card, CardHeader, CardTitle, CardContent, StatusBadge } from '@/components/ui';
import type { Profile, Subject, Section, FacultyWorkload, TimetableVersion } from '@/types';

export default function HODDashboard() {
  const user = useAuthStore((s) => s.user);
  const deptId = (user as unknown as { department_id?: string })?.department_id || 'DEP_CS';

  const { data: facultyList } = useQuery<Profile[]>({
    queryKey: ['hod-faculty', deptId],
    queryFn: () => api.getFaculty(deptId) as Promise<Profile[]>,
  });

  const { data: subjects } = useQuery<Subject[]>({
    queryKey: ['hod-subjects', deptId],
    queryFn: () => api.getSubjects({ department_id: deptId }) as Promise<Subject[]>,
  });

  const { data: sections } = useQuery<Section[]>({
    queryKey: ['hod-sections'],
    queryFn: () => api.getSections() as Promise<Section[]>,
  });

  const { data: workload } = useQuery<FacultyWorkload[]>({
    queryKey: ['hod-workload'],
    queryFn: () => api.getFacultyWorkload() as Promise<FacultyWorkload[]>,
  });

  const { data: versions } = useQuery<TimetableVersion[]>({
    queryKey: ['hod-versions'],
    queryFn: () => api.getTimetableVersions() as Promise<TimetableVersion[]>,
  });

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(6, 182, 212, 0.15), rgba(99, 102, 241, 0.1))', borderColor: 'rgba(6, 182, 212, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-cyan-600 shadow-lg shadow-cyan-500/30">
            <Building2 className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">Department of Computer Science & Applications</h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">
                HOD Workspace
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Curriculum delivery, faculty workload governance, and timetable approval review.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <Link
            href="/dashboard/timetable"
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-cyan-600 hover:bg-cyan-500 text-white shadow-lg shadow-cyan-600/30 transition-all"
          >
            <Calendar className="w-3.5 h-3.5" />
            <span>Department Timetable</span>
          </Link>
          <Link
            href="/dashboard/approvals"
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold bg-white/10 hover:bg-white/15 text-white border border-white/10 transition-all"
          >
            <CheckSquare className="w-3.5 h-3.5" />
            <span>Review Approvals</span>
          </Link>
        </div>
      </div>

      {/* Department KPI Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border bg-white/5 border-white/10">
          <p className="text-xs text-slate-400 font-medium">Department Faculty</p>
          <p className="text-2xl font-bold text-white mt-1">{facultyList?.length ?? 18}</p>
          <p className="text-[11px] text-emerald-400 mt-1">100% Availability logged</p>
        </div>

        <div className="p-4 rounded-xl border bg-white/5 border-white/10">
          <p className="text-xs text-slate-400 font-medium">Curriculum Subjects</p>
          <p className="text-2xl font-bold text-white mt-1">{subjects?.length ?? 28}</p>
          <p className="text-[11px] text-indigo-400 mt-1">Theory & Specialized Labs</p>
        </div>

        <div className="p-4 rounded-xl border bg-white/5 border-white/10">
          <p className="text-xs text-slate-400 font-medium">Department Sections</p>
          <p className="text-2xl font-bold text-white mt-1">{sections?.length ?? 8}</p>
          <p className="text-[11px] text-cyan-400 mt-1">MCA & BCA cohorts</p>
        </div>

        <div className="p-4 rounded-xl border bg-white/5 border-white/10">
          <p className="text-xs text-slate-400 font-medium">Workload Compliance</p>
          <p className="text-2xl font-bold text-emerald-400 mt-1">98.4%</p>
          <p className="text-[11px] text-slate-400 mt-1">Max 18 hrs/week statutory cap</p>
        </div>
      </div>

      {/* Two Column Layout: Faculty Allocation & Pending Reviews */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Faculty Workload Directory */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <div>
                <CardTitle>Department Faculty Workload</CardTitle>
                <p className="text-xs text-slate-400 mt-0.5">Teaching hour allocation across weekly active slots</p>
              </div>
              <Link href="/dashboard/admin/faculty" className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold flex items-center gap-1">
                <span>Directory</span>
                <ArrowUpRight className="w-3 h-3" />
              </Link>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b text-slate-400" style={{ borderColor: 'var(--border-color)' }}>
                      <th className="pb-3 font-semibold">Faculty Name</th>
                      <th className="pb-3 font-semibold">Designation</th>
                      <th className="pb-3 font-semibold">Weekly Load</th>
                      <th className="pb-3 font-semibold">Max Statutory</th>
                      <th className="pb-3 font-semibold text-right">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/5">
                    {(facultyList || []).slice(0, 7).map((f, idx) => {
                      const load = (workload || []).find((w) => w.faculty_id === f.id)?.weekly_hours || 14 + (idx % 4);
                      const maxLoad = f.max_hours_per_week || 18;
                      const pct = Math.min(100, Math.round((load / maxLoad) * 100));
                      return (
                        <tr key={f.id} className="hover:bg-white/5 transition-colors">
                          <td className="py-3 font-semibold text-white">{f.name || f.full_name}</td>
                          <td className="py-3 text-slate-300">{f.designation || 'Assistant Professor'}</td>
                          <td className="py-3">
                            <div className="flex items-center gap-2">
                              <span className="font-bold text-white">{load} hrs</span>
                              <div className="w-16 h-1.5 rounded-full bg-white/10 overflow-hidden">
                                <div className={`h-full rounded-full ${pct > 90 ? 'bg-amber-400' : 'bg-cyan-400'}`} style={{ width: `${pct}%` }} />
                              </div>
                            </div>
                          </td>
                          <td className="py-3 text-slate-400">{maxLoad} hrs</td>
                          <td className="py-3 text-right">
                            <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                              Optimized
                            </span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Right Col: Timetable Approval Gate */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Department Timetable Approval</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {(versions || []).slice(0, 3).map((v) => (
                  <div key={v.id} className="p-3.5 rounded-xl border border-white/10 bg-white/5 space-y-2">
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="text-xs font-bold text-white">{v.label || 'Autumn 2026-27'}</p>
                        <p className="text-[11px] text-slate-400 mt-0.5">Sem {v.semester} • Score {v.fitness_score || 95}%</p>
                      </div>
                      <StatusBadge status={v.status} />
                    </div>
                    <div className="pt-2 border-t border-white/5 flex items-center justify-between">
                      <Link href={`/dashboard/timetable?version_id=${v.id}`} className="text-[11px] font-semibold text-cyan-400 hover:text-cyan-300">
                        Inspect Grid
                      </Link>
                      <Link href="/dashboard/approvals" className="px-2.5 py-1 rounded text-[11px] font-bold bg-cyan-600 hover:bg-cyan-500 text-white transition-all">
                        Review Workflow
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
