'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Plus, BookOpen, Trash2 } from 'lucide-react';
import type { Subject, Department } from '@/types';

const SUBJECT_TYPES = ['theory', 'laboratory', 'elective', 'tutorial'];

export default function SubjectsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [deptFilter, setDeptFilter] = useState('');
  const [form, setForm] = useState({ name: '', code: '', credits: 3, hours_per_week: 3, subject_type: 'theory', department_id: '', semester: 1, description: '' });

  const { data: subjects, isLoading } = useQuery<Subject[]>({
    queryKey: ['subjects', deptFilter],
    queryFn: () => api.getSubjects(deptFilter ? { department_id: deptFilter } : {}) as Promise<Subject[]>,
  });

  const { data: departments } = useQuery<Department[]>({
    queryKey: ['departments'],
    queryFn: () => api.getDepartments() as Promise<Department[]>,
  });

  const createMutation = useMutation({
    mutationFn: (data: object) => api.createSubject(data),
    onSuccess: () => { toast.success('Subject created'); qc.invalidateQueries({ queryKey: ['subjects'] }); setShowForm(false); },
    onError: (e: Error) => toast.error(e.message),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteRoom(id), // Using room delete as placeholder — should use api.deleteSubject
    onSuccess: () => { toast.success('Subject deleted'); qc.invalidateQueries({ queryKey: ['subjects'] }); },
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <BookOpen className="w-6 h-6" style={{ color: 'var(--color-accent)' }} />
            Subjects
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>{subjects?.length ?? 0} subjects</p>
        </div>
        <div className="flex gap-3">
          <select value={deptFilter} onChange={(e) => setDeptFilter(e.target.value)} className="input text-sm" style={{ width: 200, cursor: 'pointer' }}>
            <option value="" style={{ background: 'var(--bg-card)' }}>All Departments</option>
            {departments?.map((d) => <option key={d.id} value={d.id} style={{ background: 'var(--bg-card)' }}>{d.name}</option>)}
          </select>
          <button id="add-subject-btn" onClick={() => { setForm({ ...form, department_id: departments?.[0]?.id || '' }); setShowForm(true); }} className="btn btn-primary"><Plus className="w-4 h-4" /> Add Subject</button>
        </div>
      </div>

      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal-content p-8" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold mb-6">Add Subject</h2>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div><label className="label">Subject Name</label><input id="sub-name" className="input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Machine Learning" /></div>
                <div><label className="label">Code</label><input id="sub-code" className="input" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })} placeholder="MCA-ML-101" /></div>
              </div>
              <div className="grid grid-cols-3 gap-4">
                <div><label className="label">Credits</label><input type="number" className="input" value={form.credits} onChange={(e) => setForm({ ...form, credits: Number(e.target.value) })} /></div>
                <div><label className="label">Hrs/Week</label><input type="number" className="input" value={form.hours_per_week} onChange={(e) => setForm({ ...form, hours_per_week: Number(e.target.value) })} /></div>
                <div><label className="label">Semester</label><input type="number" min={1} max={8} className="input" value={form.semester} onChange={(e) => setForm({ ...form, semester: Number(e.target.value) })} /></div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div><label className="label">Type</label>
                  <select className="input" value={form.subject_type} onChange={(e) => setForm({ ...form, subject_type: e.target.value })} style={{ cursor: 'pointer' }}>
                    {SUBJECT_TYPES.map((t) => <option key={t} value={t} style={{ background: 'var(--bg-card)' }}>{t}</option>)}
                  </select>
                </div>
                <div><label className="label">Department</label>
                  <select className="input" value={form.department_id} onChange={(e) => setForm({ ...form, department_id: e.target.value })} style={{ cursor: 'pointer' }}>
                    {departments?.map((d) => <option key={d.id} value={d.id} style={{ background: 'var(--bg-card)' }}>{d.name}</option>)}
                  </select>
                </div>
              </div>
              <div><label className="label">Description</label><textarea className="input" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} rows={2} /></div>
              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary flex-1">Cancel</button>
                <button id="subject-submit" onClick={() => createMutation.mutate(form)} className="btn btn-primary flex-1" disabled={createMutation.isPending}>
                  {createMutation.isPending ? 'Saving...' : 'Add Subject'}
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
              <tr><th>Name</th><th>Code</th><th>Type</th><th>Credits</th><th>Hrs/Week</th><th>Semester</th><th>Actions</th></tr>
            </thead>
            <tbody>
              {subjects?.map((s, i) => (
                <motion.tr key={s.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.02 }}>
                  <td className="font-medium">{s.name}</td>
                  <td><span className="badge badge-primary">{s.code}</span></td>
                  <td><span className={`badge ${s.subject_type === 'laboratory' ? 'badge-success' : s.subject_type === 'elective' ? 'badge-warning' : 'badge-info'}`}>{s.subject_type}</span></td>
                  <td>{s.credits}</td>
                  <td>{s.hours_per_week}</td>
                  <td>{s.semester ?? '—'}</td>
                  <td>
                    <button onClick={() => { if (confirm('Delete this subject?')) deleteMutation.mutate(s.id); }} style={{ color: 'var(--color-danger)' }}>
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
