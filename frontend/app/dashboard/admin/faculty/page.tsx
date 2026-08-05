'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Plus, Users, Mail, Clock } from 'lucide-react';
import type { Profile, Department } from '@/types';

export default function FacultyPage() {
  const qc = useQueryClient();
  const [deptFilter, setDeptFilter] = useState('');
  const [showLeaves, setShowLeaves] = useState(false);

  const { data: faculty, isLoading } = useQuery<Profile[]>({
    queryKey: ['faculty', deptFilter],
    queryFn: () => api.getFaculty(deptFilter || undefined) as Promise<Profile[]>,
  });

  const { data: departments } = useQuery<Department[]>({
    queryKey: ['departments'],
    queryFn: () => api.getDepartments() as Promise<Department[]>,
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <Users className="w-6 h-6" style={{ color: 'var(--color-primary-light)' }} />
            Faculty Management
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>{faculty?.length ?? 0} faculty members</p>
        </div>
        <div className="flex gap-3">
          <select value={deptFilter} onChange={(e) => setDeptFilter(e.target.value)} className="input text-sm" style={{ width: 200, cursor: 'pointer' }}>
            <option value="" style={{ background: 'var(--bg-card)' }}>All Departments</option>
            {departments?.map((d) => <option key={d.id} value={d.id} style={{ background: 'var(--bg-card)' }}>{d.name}</option>)}
          </select>
          <button onClick={() => setShowLeaves(!showLeaves)} className="btn btn-secondary gap-2">
            <Clock className="w-4 h-4" /> Leaves
          </button>
        </div>
      </div>

      {/* Faculty Grid */}
      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{[...Array(6)].map((_, i) => <div key={i} className="skeleton h-36" />)}</div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {faculty?.map((f, i) => (
            <motion.div key={f.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.03 }} className="glass-card p-5">
              <div className="flex items-start gap-3 mb-4">
                <div className="w-12 h-12 rounded-xl flex items-center justify-center text-lg font-bold text-white flex-shrink-0" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
                  {f.full_name?.charAt(0).toUpperCase()}
                </div>
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold truncate">{f.full_name}</h3>
                  <p className="text-xs truncate" style={{ color: 'var(--text-muted)' }}>{f.email}</p>
                  {f.employee_id && <span className="badge badge-primary mt-1">{f.employee_id}</span>}
                </div>
              </div>
              <div className="flex items-center gap-2 text-xs" style={{ color: 'var(--text-secondary)' }}>
                <Mail className="w-3 h-3" />
                <span className="truncate">{f.email}</span>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}
