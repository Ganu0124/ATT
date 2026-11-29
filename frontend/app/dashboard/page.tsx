'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import { motion } from 'framer-motion';
import {
  Users, GraduationCap, AlertTriangle, Activity,
  Building2, TrendingUp, Calendar, CheckCircle2, Shield,
  UserCheck, Sparkles, Sliders, ArrowRight
} from 'lucide-react';
import type { DashboardStats, FacultyWorkload, RoomUtilization, Department, UserRole } from '@/types';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell
} from 'recharts';
import Link from 'next/link';
import SuperAdminDashboard from './super-admin/page';
import HODDashboard from './hod/page';
import FacultyDashboard from './faculty/page';
import StudentDashboard from './student/page';

const COLORS = ['#6366f1', '#06b6d4', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

function StatCard({
  title, value, subtitle, icon: Icon, colorClass, index
}: {
  title: string; value: string | number; subtitle?: string;
  icon: React.ElementType; colorClass: string; index: number;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.05 }}
      className={`stat-card ${colorClass}`}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider mb-2" style={{ color: 'var(--text-muted)' }}>{title}</p>
          <p className="text-3xl font-bold text-white" style={{ fontFamily: 'var(--font-display)' }}>{value}</p>
          {subtitle && <p className="text-xs mt-2" style={{ color: 'var(--text-secondary)' }}>{subtitle}</p>}
        </div>
        <div className="w-12 h-12 rounded-xl flex items-center justify-center" style={{ background: 'var(--bg-glass)' }}>
          <Icon className="w-6 h-6" style={{ color: 'var(--color-primary-light)' }} />
        </div>
      </div>
    </motion.div>
  );
}

function AdminView() {
  const user = useAuthStore((s) => s.user);

  const { data: stats, isLoading: statsLoading } = useQuery<DashboardStats>({
    queryKey: ['dashboard-stats'],
    queryFn: () => api.getDashboardStats() as Promise<DashboardStats>,
  });

  const { data: workload } = useQuery<FacultyWorkload[]>({
    queryKey: ['faculty-workload'],
    queryFn: () => api.getFacultyWorkload() as Promise<FacultyWorkload[]>,
  });

  const { data: roomUtil } = useQuery<RoomUtilization[]>({
    queryKey: ['room-utilization'],
    queryFn: () => api.getRoomUtilization() as Promise<RoomUtilization[]>,
  });

  const { data: departments } = useQuery<Department[]>({
    queryKey: ['departments'],
    queryFn: () => api.getDepartments() as Promise<Department[]>,
  });

  if (statsLoading) {
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[...Array(8)].map((_, i) => <div key={i} className="skeleton h-32" />)}
      </div>
    );
  }

  const statCards = [
    { title: 'Total Faculty', value: stats?.faculty_count ?? 0, icon: Users, colorClass: 'stat-card-primary', subtitle: 'Active faculty members' },
    { title: 'Total Students', value: stats?.student_count ?? 0, icon: GraduationCap, colorClass: 'stat-card-success', subtitle: 'Enrolled students' },
    { title: 'Sections', value: stats?.section_count ?? 0, icon: Calendar, colorClass: 'stat-card-warning', subtitle: 'Active sections' },
    {
      title: 'Conflicts', value: stats?.conflict_count ?? 0, icon: AlertTriangle,
      colorClass: stats?.conflict_count ? 'stat-card-danger' : 'stat-card-success',
      subtitle: stats?.conflict_count ? 'Needs resolution' : 'No conflicts!'
    },
    {
      title: 'Timetable Status', value: stats?.timetable_status?.toUpperCase() ?? 'NONE',
      icon: stats?.timetable_status === 'published' ? CheckCircle2 : Activity,
      colorClass: stats?.timetable_status === 'published' ? 'stat-card-success' : 'stat-card-warning',
      subtitle: stats?.timetable_version ?? 'No active version'
    },
    { title: 'Room Utilization', value: `${stats?.room_utilization_percent ?? 0}%`, icon: Building2, colorClass: 'stat-card-primary', subtitle: `${stats?.utilized_rooms ?? 0} of ${stats?.total_rooms ?? 0} rooms` },
    { title: 'Assigned Subjects', value: stats?.assigned_subjects ?? 0, icon: TrendingUp, colorClass: 'stat-card-success', subtitle: 'Curriculum allocations' },
    { title: 'Total Departments', value: stats?.department_count ?? 5, icon: Building2, colorClass: 'stat-card-primary', subtitle: 'Academic units' },
  ];

  const pieData = (departments || []).map((d) => ({
    name: d.name,
    code: d.code,
    value: Math.floor(Math.random() * 20) + 10,
  }));

  return (
    <div className="space-y-6">
      {/* Action Header Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(6, 182, 212, 0.1))', borderColor: 'rgba(99, 102, 241, 0.25)' }}>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-bold text-white tracking-wide">Administrator Operations Hub</h1>
            <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
              Campus Admin
            </span>
          </div>
          <p className="text-xs text-slate-300 mt-1">
            Amrita Vishwa Vidyapeetham, Mysuru Campus • Timetable scheduling, room allocations, and curriculum governance.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <Link
            href="/dashboard/timetable"
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white shadow-lg shadow-indigo-600/30 transition-all"
          >
            <Calendar className="w-3.5 h-3.5" />
            <span>Generate & Manage Timetables</span>
          </Link>
          <Link
            href="/dashboard/editor"
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold bg-white/10 hover:bg-white/15 text-white border border-white/10 transition-all"
          >
            <Sliders className="w-3.5 h-3.5" />
            <span>Interactive Editor</span>
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((c, i) => (
          <StatCard key={c.title} {...c} index={i} />
        ))}
      </div>

      {/* Analytics Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Workload Bar Chart */}
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-white">Faculty Workload Distribution (Weekly Hours)</h2>
            <Link href="/dashboard/analytics" className="text-xs text-indigo-400 hover:text-indigo-300 flex items-center gap-1">
              <span>Full Analytics</span>
              <ArrowRight className="w-3 h-3" />
            </Link>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={(workload || []).slice(0, 8)} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="faculty_name" stroke="#64748b" fontSize={10} tickFormatter={(v) => v.split(' ').pop()} angle={-25} textAnchor="end" />
                <YAxis stroke="#64748b" fontSize={11} domain={[0, 20]} />
                <Tooltip contentStyle={{ background: '#1a1a2e', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 10, fontSize: 12, color: '#fff' }} />
                <Bar dataKey="weekly_hours" fill="#6366f1" radius={[4, 4, 0, 0]} name="Hours/Week" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Room Utilization Chart */}
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-white">Campus Room Occupancy Rate</h2>
            <Link href="/dashboard/admin/rooms" className="text-xs text-cyan-400 hover:text-cyan-300 flex items-center gap-1">
              <span>View 77 Spaces</span>
              <ArrowRight className="w-3 h-3" />
            </Link>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={(roomUtil || []).slice(0, 8)} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="room_name" stroke="#64748b" fontSize={10} angle={-25} textAnchor="end" />
                <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} unit="%" />
                <Tooltip contentStyle={{ background: '#1a1a2e', borderColor: 'rgba(255,255,255,0.1)', borderRadius: 10, fontSize: 12, color: '#fff' }} />
                <Bar dataKey="utilization_percent" fill="#06b6d4" radius={[4, 4, 0, 0]} name="Occupancy %" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const user = useAuthStore((s) => s.user);
  const setRole = useAuthStore((s) => s.setRole);
  const currentRole = (user?.role as UserRole) || 'admin';

  return (
    <div className="space-y-4">
      {/* Role Navigation Bar */}
      <div className="flex items-center justify-between p-3 rounded-xl border bg-white/5 border-white/10 flex-wrap gap-2">
        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-slate-300">Active Dashboard View:</span>
          <div className="flex items-center gap-1 bg-black/40 p-1 rounded-lg border border-white/10">
            {(['super_admin', 'admin', 'hod', 'faculty', 'student'] as UserRole[]).map((r) => (
              <button
                key={r}
                onClick={() => setRole(r)}
                className={`text-[11px] font-bold px-2.5 py-1 rounded transition-all ${
                  currentRole === r
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'text-slate-400 hover:text-white hover:bg-white/5'
                }`}
              >
                {r === 'super_admin' ? 'Super Admin' : r === 'admin' ? 'Admin' : r.toUpperCase()}
              </button>
            ))}
          </div>
        </div>

        <span className="text-[11px] text-slate-400">
          Showing personalized interface for <strong className="text-indigo-300 uppercase">{currentRole}</strong>
        </span>
      </div>

      {/* Render matching Role Dashboard */}
      {currentRole === 'super_admin' && <SuperAdminDashboard />}
      {currentRole === 'admin' && <AdminView />}
      {currentRole === 'hod' && <HODDashboard />}
      {currentRole === 'faculty' && <FacultyDashboard />}
      {currentRole === 'student' && <StudentDashboard />}
    </div>
  );
}
