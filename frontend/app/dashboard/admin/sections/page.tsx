'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Plus, GraduationCap, Trash2 } from 'lucide-react';
import type { Section, Program } from '@/types';

export default function SectionsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: '', program_id: '', semester: 1, academic_year: '2026-27', strength: 60 });

  const { data: sections, isLoading } = useQuery<Section[]>({
    queryKey: ['sections'],
    queryFn: () => api.getSections() as Promise<Section[]>,
    staleTime: 5 * 60 * 1000,
  });

  const { data: programs } = useQuery<Program[]>({
    queryKey: ['programs'],
    queryFn: () => api.getPrograms() as Promise<Program[]>,
    staleTime: 30 * 60 * 1000,
  });

  const createMutation = useMutation({
    mutationFn: (data: object) => api.createSection(data),
    onSuccess: () => {
      toast.success('Section created');
      qc.invalidateQueries({ queryKey: ['sections'] });
      setShowForm(false);
      setForm({ name: '', program_id: programs?.[0]?.id || '', semester: 1, academic_year: '2026-27', strength: 60 });
    },
    onError: (e: Error) => toast.error(e.message),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteSection(id),
    onSuccess: () => {
      toast.success('Section deleted');
      qc.invalidateQueries({ queryKey: ['sections'] });
    },
    onError: (e: Error) => toast.error(e.message),
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <GraduationCap className="w-6 h-6" style={{ color: 'var(--color-success)' }} />
            Sections
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>{sections?.length ?? 0} sections configured</p>
        </div>
        <button id="add-section-btn" onClick={() => { setForm({ ...form, program_id: programs?.[0]?.id || '' }); setShowForm(true); }} className="btn btn-primary">
          <Plus className="w-4 h-4" /> Add Section
        </button>
      </div>

      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal-content p-8" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold mb-6">Add Section</h2>
            <div className="space-y-4">
              <div><label className="label">Section Name</label><input id="sec-name" className="input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="MCA AI DS A" /></div>
              <div><label className="label">Program</label>
                <select className="input" value={form.program_id} onChange={(e) => setForm({ ...form, program_id: e.target.value })} style={{ cursor: 'pointer' }}>
                  {programs?.map((p) => <option key={p.id} value={p.id} style={{ background: 'var(--bg-card)' }}>{p.name}</option>)}
                </select>
              </div>
              <div className="grid grid-cols-3 gap-4">
                <div><label className="label">Semester</label><input type="number" min={1} max={8} className="input" value={form.semester} onChange={(e) => setForm({ ...form, semester: Number(e.target.value) })} /></div>
                <div><label className="label">Academic Year</label><input className="input" value={form.academic_year} onChange={(e) => setForm({ ...form, academic_year: e.target.value })} placeholder="2026-27" /></div>
                <div><label className="label">Strength</label><input type="number" className="input" value={form.strength} onChange={(e) => setForm({ ...form, strength: Number(e.target.value) })} /></div>
              </div>
              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary flex-1">Cancel</button>
                <button id="section-submit" onClick={() => createMutation.mutate(form)} className="btn btn-primary flex-1" disabled={createMutation.isPending}>
                  {createMutation.isPending ? 'Saving...' : 'Add Section'}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="glass-card overflow-hidden">
        {isLoading ? (
          <div className="p-8 space-y-3">{[...Array(6)].map((_, i) => <div key={i} className="skeleton h-12" />)}</div>
        ) : (
          <table className="data-table">
            <thead>
              <tr><th>Name</th><th>Semester</th><th>Academic Year</th><th>Strength</th><th>Actions</th></tr>
            </thead>
            <tbody>
              {sections?.map((s, i) => (
                <motion.tr key={s.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.02 }}>
                  <td className="font-semibold">{s.name}</td>
                  <td><span className="badge badge-primary">Sem {s.semester}</span></td>
                  <td>{s.academic_year}</td>
                  <td>{s.strength} students</td>
                  <td>
                    <button
                      onClick={() => { if (confirm(`Delete section "${s.name}"?`)) deleteMutation.mutate(s.id); }}
                      style={{ color: 'var(--color-danger)' }}
                      title="Delete Section"
                      className="p-1 rounded hover:bg-rose-500/20 transition-colors"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

