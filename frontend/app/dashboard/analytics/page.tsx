'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, RadarChart, Radar, PolarGrid, PolarAngleAxis, Legend
} from 'recharts';
import { BarChart2, TrendingUp, Building2, Users } from 'lucide-react';
import type { FacultyWorkload, RoomUtilization } from '@/types';

const COLORS = ['#6366f1', '#06b6d4', '#10b981', '#f59e0b', '#f43f5e', '#8b5cf6'];

export default function AnalyticsPage() {
  const { data: workload } = useQuery<FacultyWorkload[]>({
    queryKey: ['faculty-workload'],
    queryFn: () => api.getFacultyWorkload() as Promise<FacultyWorkload[]>,
  });

  const { data: rooms } = useQuery<RoomUtilization[]>({
    queryKey: ['room-utilization'],
    queryFn: () => api.getRoomUtilization() as Promise<RoomUtilization[]>,
  });

  const avgWorkload = workload?.length ? Math.round(workload.reduce((s, w) => s + w.weekly_hours, 0) / workload.length) : 0;
  const maxWorkload = workload?.length ? Math.max(...workload.map((w) => w.weekly_hours)) : 0;
  const avgRoomUtil = rooms?.length ? Math.round(rooms.reduce((s, r) => s + r.utilization_percent, 0) / rooms.length) : 0;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
          <BarChart2 className="w-6 h-6" style={{ color: 'var(--color-primary-light)' }} />
          Analytics
        </h1>
        <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>Workload distribution & resource utilization</p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {[
          { label: 'Avg. Faculty Workload', value: `${avgWorkload} hrs/wk`, icon: Users, color: 'var(--color-primary-light)' },
          { label: 'Max Faculty Workload', value: `${maxWorkload} hrs/wk`, icon: TrendingUp, color: 'var(--color-warning)' },
          { label: 'Avg. Room Utilization', value: `${avgRoomUtil}%`, icon: Building2, color: 'var(--color-success)' },
        ].map((card, i) => (
          <motion.div key={card.label} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }} className="glass-card p-6">
            <div className="flex items-center gap-3 mb-3">
              <card.icon className="w-5 h-5" style={{ color: card.color }} />
              <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>{card.label}</p>
            </div>
            <p className="text-2xl font-bold gradient-text">{card.value}</p>
          </motion.div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Faculty Workload Bar */}
        {workload && workload.length > 0 && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.2 }} className="glass-card p-6">
            <h3 className="font-semibold mb-4" style={{ fontFamily: 'var(--font-display)' }}>Faculty Workload Distribution</h3>
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={workload} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 11, fill: 'var(--text-muted)' }} />
                <YAxis type="category" dataKey="faculty_name" tick={{ fontSize: 11, fill: 'var(--text-muted)' }} tickFormatter={(v: string) => v.split(' ').slice(-1)[0]} width={80} />
                <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10 }} />
                <Bar dataKey="weekly_hours" fill="url(#colorGrad)" radius={[0, 4, 4, 0]} name="Hours/Week">
                  {workload.map((_, index) => <Cell key={index} fill={COLORS[index % COLORS.length]} />)}
                </Bar>
                <defs>
                  <linearGradient id="colorGrad" x1="0" y1="0" x2="1" y2="0">
                    <stop offset="0%" stopColor="#6366f1" />
                    <stop offset="100%" stopColor="#06b6d4" />
                  </linearGradient>
                </defs>
              </BarChart>
            </ResponsiveContainer>
          </motion.div>
        )}

        {/* Room Utilization Pie */}
        {rooms && rooms.length > 0 && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }} className="glass-card p-6">
            <h3 className="font-semibold mb-4" style={{ fontFamily: 'var(--font-display)' }}>Room Utilization by Type</h3>
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie data={rooms.slice(0, 8)} dataKey="utilization_percent" nameKey="room_name" cx="50%" cy="50%" outerRadius={90} innerRadius={40} paddingAngle={3}>
                  {rooms.slice(0, 8).map((_, index) => <Cell key={index} fill={COLORS[index % COLORS.length]} />)}
                </Pie>
                <Tooltip contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border-color)', borderRadius: 10 }} formatter={(v: unknown) => [`${v}%`, 'Utilization']} />
                <Legend formatter={(value: string) => <span style={{ color: 'var(--text-secondary)', fontSize: '0.75rem' }}>{value}</span>} />
              </PieChart>
            </ResponsiveContainer>
          </motion.div>
        )}
      </div>

      {/* Room Utilization Table */}
      {rooms && rooms.length > 0 && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.4 }} className="glass-card overflow-hidden">
          <div className="p-4 border-b" style={{ borderColor: 'var(--border-color)' }}>
            <h3 className="font-semibold" style={{ fontFamily: 'var(--font-display)' }}>Room Utilization Details</h3>
          </div>
          <table className="data-table">
            <thead>
              <tr><th>Room</th><th>Type</th><th>Capacity</th><th>Sessions/Week</th><th>Utilization</th></tr>
            </thead>
            <tbody>
              {rooms.map((room, i) => (
                <tr key={room.room_id}>
                  <td className="font-medium">{room.room_name}</td>
                  <td><span className={`badge ${room.room_type === 'laboratory' ? 'badge-success' : 'badge-primary'}`}>{room.room_type.replace('_', ' ')}</span></td>
                  <td>{room.capacity}</td>
                  <td>{room.sessions_per_week}</td>
                  <td>
                    <div className="flex items-center gap-2">
                      <div className="flex-1 h-2 rounded-full" style={{ background: 'var(--bg-glass)' }}>
                        <div className="h-2 rounded-full" style={{ width: `${room.utilization_percent}%`, background: `linear-gradient(90deg, ${COLORS[i % COLORS.length]}, ${COLORS[(i + 1) % COLORS.length]})` }} />
                      </div>
                      <span className="text-xs font-medium" style={{ color: 'var(--text-secondary)', width: 35 }}>{room.utilization_percent}%</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </motion.div>
      )}
    </div>
  );
}
