'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Plus, BookOpen, Trash2, Calendar, Award, Info } from 'lucide-react';
import type { Subject, Department } from '@/types';

const SUBJECT_TYPES = ['theory', 'laboratory', 'elective', 'tutorial'];

export default function SubjectsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [deptFilter, setDeptFilter] = useState('');
  const [form, setForm] = useState({
    name: '',
    code: '',
    credits: 3,
    hours_per_week: 3,
    subject_type: 'theory',
    department_id: '',
    semester: 1,
    description: '',
  });

  const { data: subjects, isLoading } = useQuery<Subject[]>({
    queryKey: ['subjects', deptFilter],
    queryFn: () => api.getSubjects(deptFilter ? { department_id: deptFilter } : {}) as Promise<Subject[]>,
    staleTime: 5 * 60 * 1000,
  });

  const { data: departments } = useQuery<Department[]>({
    queryKey: ['departments'],
    queryFn: () => api.getDepartments() as Promise<Department[]>,
    staleTime: 30 * 60 * 1000,
  });

  const createMutation = useMutation({
    mutationFn: (data: object) => api.createSubject(data),
    onSuccess: () => {
      toast.success('Subject created with credit-based scheduling');
      qc.invalidateQueries({ queryKey: ['subjects'] });
      setShowForm(false);
    },
    onError: (e: Error) => toast.error(e.message),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteSubject(id),
    onSuccess: () => {
      toast.success('Subject deleted');
      qc.invalidateQueries({ queryKey: ['subjects'] });
    },
    onError: (e: Error) => toast.error(e.message),
  });

  const handleCreditsChange = (newCredits: number) => {
    const validCredits = Math.max(1, Math.min(6, newCredits || 1));
    setForm((prev) => ({
      ...prev,
      credits: validCredits,
      // Auto-sync weekly hours: 1 credit = 1 class/week, 3 credits = 3 classes/week
      hours_per_week: prev.subject_type === 'laboratory' ? Math.max(2, validCredits) : validCredits,
    }));
  };

  const handleTypeChange = (newType: string) => {
    setForm((prev) => ({
      ...prev,
      subject_type: newType,
      hours_per_week: newType === 'laboratory' ? Math.max(2, prev.credits) : prev.credits,
    }));
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <BookOpen className="w-6 h-6" style={{ color: 'var(--color-accent)' }} />
            Subjects & Curriculum Credits
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            {subjects?.length ?? 0} subjects configured • Credit-based weekly class scheduling (1 Credit = 1 class/week across distinct days)
          </p>
        </div>
        <div className="flex items-center gap-3">
          <select
            value={deptFilter}
            onChange={(e) => setDeptFilter(e.target.value)}
            className="input text-sm"
            style={{ width: 200, cursor: 'pointer' }}
          >
            <option value="" style={{ background: 'var(--bg-card)' }}>All Departments</option>
            {departments?.map((d) => (
              <option key={d.id} value={d.id} style={{ background: 'var(--bg-card)' }}>{d.name}</option>
            ))}
          </select>
          <button
            id="add-subject-btn"
            onClick={() => {
              setForm({ ...form, department_id: departments?.[0]?.id || '' });
              setShowForm(true);
            }}
            className="btn btn-primary gap-1.5"
          >
            <Plus className="w-4 h-4" /> Add Subject
          </button>
        </div>
      </div>

      {/* Credit Rule Info Banner */}
      <div
        className="glass-card p-4 rounded-xl flex items-start gap-3 border"
        style={{ borderColor: 'var(--color-primary-dark)', background: 'rgba(87, 89, 166, 0.08)' }}
      >
        <Info className="w-5 h-5 mt-0.5 flex-shrink-0" style={{ color: 'var(--color-primary-light)' }} />
        <div className="text-xs space-y-1">
          <p className="font-semibold text-sm" style={{ color: 'var(--text-primary)' }}>
            Academic Credit Scheduling Policy
          </p>
          <p style={{ color: 'var(--text-secondary)' }}>
            • <strong className="text-amber-400">1 Credit</strong> = 1 lecture/week (scheduled on 1 day) &nbsp;|&nbsp;
            • <strong className="text-amber-400">2 Credits</strong> = 2 lectures/week (scheduled across 2 distinct days) &nbsp;|&nbsp;
            • <strong className="text-amber-400">3 Credits</strong> = 3 lectures/week (scheduled across 3 distinct days, e.g., Mon, Wed, Fri) &nbsp;|&nbsp;
            • <strong className="text-amber-400">4 Credits</strong> = 4 lectures/week (scheduled across 4 distinct days)
          </p>
        </div>
      </div>

      {/* Add Subject Modal */}
      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal-content p-8 max-w-lg" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
              <Award className="w-5 h-5 text-indigo-400" />
              Add Subject with Credit Hours
            </h2>

            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Subject Name</label>
                  <input
                    id="sub-name"
                    className="input"
                    value={form.name}
                    onChange={(e) => setForm({ ...form, name: e.target.value })}
                    placeholder="e.g., Deep Learning"
                  />
                </div>
                <div>
                  <label className="label">Subject Code</label>
                  <input
                    id="sub-code"
                    className="input"
                    value={form.code}
                    onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })}
                    placeholder="e.g., 26MCA201"
                  />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div>
                  <label className="label flex items-center justify-between">
                    <span>Credits</span>
                    <span className="text-xs text-indigo-400 font-bold">{form.credits} cr</span>
                  </label>
                  <input
                    type="number"
                    min={1}
                    max={6}
                    className="input font-bold"
                    value={form.credits}
                    onChange={(e) => handleCreditsChange(Number(e.target.value))}
                  />
                </div>
                <div>
                  <label className="label flex items-center justify-between">
                    <span>Weekly Classes</span>
                    <span className="text-xs text-emerald-400 font-bold">{form.hours_per_week} days</span>
                  </label>
                  <input
                    type="number"
                    min={1}
                    max={8}
                    className="input font-bold"
                    value={form.hours_per_week}
                    onChange={(e) => setForm({ ...form, hours_per_week: Number(e.target.value) })}
                  />
                </div>
                <div>
                  <label className="label">Semester</label>
                  <input
                    type="number"
                    min={1}
                    max={8}
                    className="input"
                    value={form.semester}
                    onChange={(e) => setForm({ ...form, semester: Number(e.target.value) })}
                  />
                </div>
              </div>

              {/* Dynamic Schedule Preview */}
              <div className="p-3 rounded-lg bg-indigo-950/40 border border-indigo-800/40 text-xs flex items-center gap-2">
                <Calendar className="w-4 h-4 text-indigo-400 flex-shrink-0" />
                <span>
                  <strong>Schedule Plan:</strong> {form.credits} credit(s) → <strong>{form.hours_per_week} class session(s) per week</strong> scheduled across <strong>{form.hours_per_week} different days</strong>.
                </span>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Type</label>
                  <select
                    className="input"
                    value={form.subject_type}
                    onChange={(e) => handleTypeChange(e.target.value)}
                    style={{ cursor: 'pointer' }}
                  >
                    {SUBJECT_TYPES.map((t) => (
                      <option key={t} value={t} style={{ background: 'var(--bg-card)' }}>
                        {t.charAt(0).toUpperCase() + t.slice(1)}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="label">Department</label>
                  <select
                    className="input"
                    value={form.department_id}
                    onChange={(e) => setForm({ ...form, department_id: e.target.value })}
                    style={{ cursor: 'pointer' }}
                  >
                    {departments?.map((d) => (
                      <option key={d.id} value={d.id} style={{ background: 'var(--bg-card)' }}>
                        {d.name}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div>
                <label className="label">Description</label>
                <textarea
                  className="input"
                  value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                  rows={2}
                  placeholder="Course objectives, prerequisites..."
                />
              </div>

              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary flex-1">
                  Cancel
                </button>
                <button
                  id="subject-submit"
                  onClick={() => createMutation.mutate(form)}
                  className="btn btn-primary flex-1"
                  disabled={createMutation.isPending}
                >
                  {createMutation.isPending ? 'Saving...' : 'Add Subject'}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Subjects Table */}
      <div className="glass-card overflow-hidden">
        {isLoading ? (
          <div className="p-8 space-y-3">
            {[...Array(6)].map((_, i) => <div key={i} className="skeleton h-12" />)}
          </div>
        ) : (
          <table className="data-table">
            <thead>
              <tr>
                <th>Subject Name</th>
                <th>Code</th>
                <th>Type</th>
                <th>Credits</th>
                <th>Weekly Schedule</th>
                <th>Semester</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {subjects?.map((s, i) => (
                <motion.tr
                  key={s.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.02 }}
                >
                  <td className="font-medium">
                    <div>{s.name}</div>
                    {s.description && (
                      <div className="text-xs text-muted truncate max-w-xs" style={{ color: 'var(--text-muted)' }}>
                        {s.description}
                      </div>
                    )}
                  </td>
                  <td><span className="badge badge-primary">{s.code}</span></td>
                  <td>
                    <span className={`badge ${
                      s.subject_type === 'laboratory'
                        ? 'badge-success'
                        : s.subject_type === 'elective'
                        ? 'badge-warning'
                        : 'badge-info'
                    }`}>
                      {s.subject_type}
                    </span>
                  </td>
                  <td>
                    <span className="font-bold text-sm px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                      {s.credits ?? 3} CR
                    </span>
                  </td>
                  <td>
                    <div className="flex items-center gap-1.5 text-xs font-semibold text-emerald-400">
                      <Calendar className="w-3.5 h-3.5" />
                      <span>{s.hours_per_week ?? s.credits ?? 3} classes / week</span>
                      <span className="text-muted text-xs font-normal" style={{ color: 'var(--text-muted)' }}>
                        ({s.hours_per_week ?? s.credits ?? 3} days)
                      </span>
                    </div>
                  </td>
                  <td>{s.semester ? `Sem ${s.semester}` : '—'}</td>
                  <td>
                    <button
                      onClick={() => {
                        if (confirm(`Delete subject "${s.name}"?`)) {
                          deleteMutation.mutate(s.id);
                        }
                      }}
                      className="p-1 rounded hover:bg-rose-500/20 transition-colors"
                      style={{ color: 'var(--color-danger)' }}
                      title="Delete Subject"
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

