'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import { motion } from 'framer-motion';
import {
  Users, GraduationCap, AlertTriangle, Activity,
  Building2, TrendingUp, Calendar, CheckCircle2
} from 'lucide-react';
import type { DashboardStats, FacultyWorkload, RoomUtilization } from '@/types';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend, LineChart, Line
} from 'recharts';

const COLORS = ['#6366f1', '#06b6d4', '#10b981', '#f59e0b', '#f43f5e', '#8b5cf6'];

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
          <p className="text-3xl font-bold" style={{ fontFamily: 'var(--font-display)' }}>{value}</p>
          {subtitle && <p className="text-xs mt-2" style={{ color: 'var(--text-secondary)' }}>{subtitle}</p>}
        </div>
        <div className="w-12 h-12 rounded-xl flex items-center justify-center" style={{ background: 'var(--bg-glass)' }}>
          <Icon className="w-6 h-6" style={{ color: 'var(--color-primary-light)' }} />
        </div>
      </div>
    </motion.div>
  );
}

export default function AdminDashboard() {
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

  const greetingHour = new Date().getHours();
  const greeting = greetingHour < 12 ? 'Good Morning' : greetingHour < 17 ? 'Good Afternoon' : 'Good Evening';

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
    { title: 'Departments', value: '-', icon: Building2, colorClass: 'stat-card-warning', subtitle: 'Academic departments' },
    { title: 'System Health', value: 'Operational', icon: TrendingUp, colorClass: 'stat-card-success', subtitle: 'All services running' },
  ];

  return (
    <div className="space-y-6">
      {/* Greeting */}
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        <h1 className="text-2xl font-bold" style={{ fontFamily: 'var(--font-display)' }}>
          {greeting}, <span className="gradient-text">{user?.full_name?.split(' ')[0]}</span> 👋
        </h1>
        <p className="mt-1 text-sm" style={{ color: 'var(--text-secondary)' }}>
          Here&apos;s an overview of your timetable system.
        </p>
      </motion.div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((card, i) => (
          <StatCard key={card.title} {...card} index={i} />
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Faculty Workload Chart */}
        {workload && workload.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="glass-card p-6"
          >
            <h3 className="font-semibold mb-4 flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
              <Users className="w-4 h-4" style={{ color: 'var(--color-primary-light)' }} />
              Faculty Workload (hrs/week)
            </h3>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={workload.slice(0, 8)}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
                <XAxis dataKey="faculty_name" tick={{ fontSize: 11, fill: 'var(--text-muted)' }} tickFormatter={(v: string) => v.split(' ').pop() || v} />
                <YAxis tick={{ fontSize: 11, fill: 'var(--text-muted)' }} />
                <Tooltip
                  contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10, color: 'var(--text-primary)' }}
                />
                <Bar dataKey="weekly_hours" fill="var(--color-primary)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </motion.div>
        )}

        {/* Room Utilization */}
        {roomUtil && roomUtil.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="glass-card p-6"
          >
            <h3 className="font-semibold mb-4 flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
              <Building2 className="w-4 h-4" style={{ color: 'var(--color-secondary)' }} />
              Room Utilization
            </h3>
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie
                  data={roomUtil.slice(0, 6)}
                  dataKey="utilization_percent"
                  nameKey="room_name"
                  cx="50%" cy="50%"
                  outerRadius={80}
                  label={(props: { name?: string; percent?: number }) => `${props.name || ''}: ${((props.percent || 0) * 100).toFixed(0)}%`}
                >
                  {roomUtil.slice(0, 6).map((_, index) => (
                    <Cell key={index} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10 }} />
              </PieChart>
            </ResponsiveContainer>
          </motion.div>
        )}
      </div>
    </div>
  );
}
