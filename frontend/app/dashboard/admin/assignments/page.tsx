'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Plus, Clock, Trash2 } from 'lucide-react';
import type { SubjectAssignment, Section, Department } from '@/types';

export default function AssignmentsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ subject_id: '', faculty_id: '', section_id: '', academic_year: '2026-27', semester: 1 });

  const { data: assignments, isLoading } = useQuery<SubjectAssignment[]>({
    queryKey: ['assignments'],
    queryFn: () => api.getAssignments() as Promise<SubjectAssignment[]>,
  });

  const { data: sections } = useQuery<Section[]>({
    queryKey: ['sections'],
    queryFn: () => api.getSections() as Promise<Section[]>,
  });

  const createMutation = useMutation({
    mutationFn: (data: object) => api.createAssignment(data),
    onSuccess: () => { toast.success('Assignment created'); qc.invalidateQueries({ queryKey: ['assignments'] }); setShowForm(false); },
    onError: (e: Error) => toast.error(e.message),
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <Clock className="w-6 h-6" style={{ color: 'var(--color-warning)' }} />
            Subject Assignments
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>Assign faculty to subjects and sections</p>
        </div>
        <button id="add-assign-btn" onClick={() => setShowForm(true)} className="btn btn-primary">
          <Plus className="w-4 h-4" /> New Assignment
        </button>
      </div>

      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal-content p-8" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold mb-6">New Assignment</h2>
            <div className="space-y-4">
              <div><label className="label">Subject ID</label><input className="input" placeholder="Paste subject UUID" value={form.subject_id} onChange={(e) => setForm({ ...form, subject_id: e.target.value })} /></div>
              <div><label className="label">Faculty ID</label><input className="input" placeholder="Paste faculty UUID" value={form.faculty_id} onChange={(e) => setForm({ ...form, faculty_id: e.target.value })} /></div>
              <div><label className="label">Section</label>
                <select className="input" value={form.section_id} onChange={(e) => setForm({ ...form, section_id: e.target.value })} style={{ cursor: 'pointer' }}>
                  <option value="" style={{ background: 'var(--bg-card)' }}>-- Select Section --</option>
                  {sections?.map((s) => <option key={s.id} value={s.id} style={{ background: 'var(--bg-card)' }}>{s.name}</option>)}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div><label className="label">Academic Year</label><input className="input" value={form.academic_year} onChange={(e) => setForm({ ...form, academic_year: e.target.value })} /></div>
                <div><label className="label">Semester</label><input type="number" className="input" value={form.semester} onChange={(e) => setForm({ ...form, semester: Number(e.target.value) })} /></div>
              </div>
              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary flex-1">Cancel</button>
                <button onClick={() => createMutation.mutate(form)} className="btn btn-primary flex-1" disabled={createMutation.isPending}>
                  {createMutation.isPending ? 'Saving...' : 'Assign'}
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
              <tr><th>Subject</th><th>Faculty</th><th>Section</th><th>Semester</th><th>Year</th></tr>
            </thead>
            <tbody>
              {assignments?.map((a, i) => (
                <motion.tr key={a.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.02 }}>
                  <td className="font-medium">{a.subject_name || '—'}</td>
                  <td>{a.faculty_name || '—'}</td>
                  <td><span className="badge badge-info">{a.section_name || '—'}</span></td>
                  <td>Sem {a.semester}</td>
                  <td>{a.academic_year}</td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
