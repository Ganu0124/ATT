'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import {
  Shield, Building2, Users, GraduationCap, BookOpen, Beaker,
  Calendar, CheckCircle2, AlertTriangle, Activity, ArrowUpRight,
  Clock, RefreshCw, FileText
} from 'lucide-react';
import Link from 'next/link';
import { Card, CardHeader, CardTitle, CardContent, StatusBadge } from '@/components/ui';
import type { DashboardStats, AuditLog, TimetableVersion, Department } from '@/types';

export default function SuperAdminDashboard() {
  const user = useAuthStore((s) => s.user);

  const { data: stats, isLoading: statsLoading, refetch: refetchStats } = useQuery<DashboardStats>({
    queryKey: ['superadmin-stats'],
    queryFn: () => api.getDashboardStats() as Promise<DashboardStats>,
  });

  const { data: auditLogs, isLoading: logsLoading } = useQuery<AuditLog[]>({
    queryKey: ['superadmin-audit'],
    queryFn: () => api.getAuditLogs({ limit: 8 }) as Promise<AuditLog[]>,
  });

  const { data: versions } = useQuery<TimetableVersion[]>({
    queryKey: ['superadmin-versions'],
    queryFn: () => api.getTimetableVersions() as Promise<TimetableVersion[]>,
  });

  const { data: departments } = useQuery<Department[]>({
    queryKey: ['superadmin-departments'],
    queryFn: () => api.getDepartments() as Promise<Department[]>,
  });

  const systemKpis = [
    { title: 'Departments', value: departments?.length ?? 5, icon: Building2, color: 'text-indigo-400', bg: 'bg-indigo-500/10 border-indigo-500/20', link: '/dashboard/admin/departments' },
    { title: 'Total Faculty', value: stats?.faculty_count ?? 64, icon: Users, color: 'text-cyan-400', bg: 'bg-cyan-500/10 border-cyan-500/20', link: '/dashboard/admin/faculty' },
    { title: 'Enrolled Students', value: stats?.student_count ?? 1280, icon: GraduationCap, color: 'text-emerald-400', bg: 'bg-emerald-500/10 border-emerald-500/20', link: '/dashboard/admin/sections' },
    { title: 'Active Sections', value: stats?.section_count ?? 24, icon: Calendar, color: 'text-amber-400', bg: 'bg-amber-500/10 border-amber-500/20', link: '/dashboard/admin/sections' },
    { title: 'Campus Rooms', value: stats?.total_rooms ?? 77, icon: Beaker, color: 'text-purple-400', bg: 'bg-purple-500/10 border-purple-500/20', link: '/dashboard/admin/rooms' },
    { title: 'System Conflicts', value: stats?.conflict_count ?? 0, icon: AlertTriangle, color: stats?.conflict_count ? 'text-rose-400' : 'text-emerald-400', bg: stats?.conflict_count ? 'bg-rose-500/10 border-rose-500/20' : 'bg-emerald-500/10 border-emerald-500/20', link: '/dashboard/conflicts' },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(6, 182, 212, 0.1))', borderColor: 'rgba(99, 102, 241, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-indigo-600 shadow-lg shadow-indigo-500/30">
            <Shield className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">Super Admin Command Center</h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/30">
                Institutional Scope
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Amrita Vishwa Vidyapeetham, Mysuru Campus — System-wide oversight, timetable approvals, and governance.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={() => refetchStats()}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold bg-white/10 hover:bg-white/15 text-white border border-white/10 transition-all"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Refresh Telemetry</span>
          </button>
          <Link
            href="/dashboard/timetable"
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white shadow-lg shadow-indigo-600/30 transition-all"
          >
            <Calendar className="w-3.5 h-3.5" />
            <span>Manage Timetables</span>
          </Link>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3.5">
        {systemKpis.map((kpi, idx) => {
          const Icon = kpi.icon;
          return (
            <Link key={idx} href={kpi.link} className={`p-4 rounded-xl border transition-all hover:scale-[1.02] flex flex-col justify-between ${kpi.bg}`}>
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-semibold text-slate-400">{kpi.title}</span>
                <Icon className={`w-4 h-4 ${kpi.color}`} />
              </div>
              <div className="mt-3 flex items-baseline justify-between">
                <span className="text-2xl font-bold text-white tracking-tight">{kpi.value}</span>
                <ArrowUpRight className="w-3.5 h-3.5 text-slate-500" />
              </div>
            </Link>
          );
        })}
      </div>

      {/* Main Two-Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Timetable Versions & Governance */}
        <div className="lg:col-span-2 space-y-6">
          {/* Institutional Timetables */}
          <Card>
            <CardHeader>
              <div>
                <CardTitle>Campus Timetable Lifecycle</CardTitle>
                <p className="text-xs text-slate-400 mt-0.5">Audit and approve academic schedules across all departments</p>
              </div>
              <Link href="/dashboard/approvals" className="text-xs font-semibold text-indigo-400 hover:text-indigo-300 flex items-center gap-1">
                <span>Approval Center</span>
                <ArrowUpRight className="w-3 h-3" />
              </Link>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b text-slate-400" style={{ borderColor: 'var(--border-color)' }}>
                      <th className="pb-3 font-semibold">Timetable Label</th>
                      <th className="pb-3 font-semibold">Academic Year</th>
                      <th className="pb-3 font-semibold">Semester</th>
                      <th className="pb-3 font-semibold">Fitness Score</th>
                      <th className="pb-3 font-semibold">Status</th>
                      <th className="pb-3 font-semibold text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/5">
                    {(versions || []).slice(0, 5).map((v) => (
                      <tr key={v.id} className="hover:bg-white/5 transition-colors">
                        <td className="py-3 font-medium text-white">{v.label || 'Autumn Timetable'}</td>
                        <td className="py-3 text-slate-300">{v.academic_year}</td>
                        <td className="py-3 text-slate-300">Sem {v.semester}</td>
                        <td className="py-3">
                          <span className="font-bold text-emerald-400">{v.fitness_score ? `${v.fitness_score}%` : 'N/A'}</span>
                        </td>
                        <td className="py-3">
                          <StatusBadge status={v.status} />
                        </td>
                        <td className="py-3 text-right">
                          <Link
                            href={`/dashboard/timetable?version_id=${v.id}`}
                            className="px-2.5 py-1 rounded bg-white/10 hover:bg-indigo-600 hover:text-white text-slate-300 transition-all font-semibold text-[11px]"
                          >
                            Inspect
                          </Link>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>

          {/* Quick Management Links */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <Link href="/dashboard/admin/departments" className="p-4 rounded-xl border bg-white/5 hover:bg-white/10 transition-all border-white/10 flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-indigo-500/20 text-indigo-400 flex items-center justify-center">
                <Building2 className="w-5 h-5" />
              </div>
              <div>
                <p className="text-xs font-bold text-white">Departments</p>
                <p className="text-[11px] text-slate-400">View & edit 5 faculties</p>
              </div>
            </Link>

            <Link href="/dashboard/admin/rooms" className="p-4 rounded-xl border bg-white/5 hover:bg-white/10 transition-all border-white/10 flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-purple-500/20 text-purple-400 flex items-center justify-center">
                <Beaker className="w-5 h-5" />
              </div>
              <div>
                <p className="text-xs font-bold text-white">Campus Infrastructure</p>
                <p className="text-[11px] text-slate-400">77 rooms & verified labs</p>
              </div>
            </Link>

            <Link href="/dashboard/analytics" className="p-4 rounded-xl border bg-white/5 hover:bg-white/10 transition-all border-white/10 flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-cyan-500/20 text-cyan-400 flex items-center justify-center">
                <FileText className="w-5 h-5" />
              </div>
              <div>
                <p className="text-xs font-bold text-white">Institutional Reports</p>
                <p className="text-[11px] text-slate-400">Workload & room metrics</p>
              </div>
            </Link>
          </div>
        </div>

        {/* Right Column: Live Audit Trail & Notifications */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <div className="flex items-center gap-2">
                <Activity className="w-4 h-4 text-indigo-400" />
                <CardTitle>System Activity Audit</CardTitle>
              </div>
              <Link href="/dashboard/admin/audit" className="text-xs font-semibold text-indigo-400 hover:text-indigo-300">
                View All
              </Link>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {logsLoading ? (
                  <p className="text-xs text-slate-400">Loading audit history...</p>
                ) : (auditLogs || []).length === 0 ? (
                  <p className="text-xs text-slate-400">No recent activity logged.</p>
                ) : (
                  (auditLogs || []).map((log, idx) => (
                    <div key={log.id || idx} className="p-2.5 rounded-lg border border-white/5 bg-white/[0.02] flex items-start gap-2.5">
                      <div className="w-2 h-2 rounded-full bg-indigo-400 mt-1.5 flex-shrink-0" />
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center justify-between gap-1">
                          <p className="text-xs font-semibold text-white truncate">{log.action}</p>
                          <span className="text-[10px] text-slate-500">
                            {log.created_at ? new Date(log.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : 'Now'}
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-400 truncate mt-0.5">
                          {log.entity_type} {log.entity_id ? `(${log.entity_id.slice(0, 8)})` : ''}
                        </p>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
