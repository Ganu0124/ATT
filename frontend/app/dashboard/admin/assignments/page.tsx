'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Plus, Clock, Globe, Trash2, BookOpen, Users, Building2, CheckCircle2 } from 'lucide-react';
import type { SubjectAssignment, Section, Subject, Department, Profile } from '@/types';

export default function AssignmentsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    subject_id: '',
    faculty_id: '',
    section_id: '',
    academic_year: '2025-2026',
    semester: 1,
  });

  // Queries
  const { data: assignments, isLoading } = useQuery<SubjectAssignment[]>({
    queryKey: ['assignments'],
    queryFn: () => api.getAssignments() as unknown as Promise<SubjectAssignment[]>,
  });

  const { data: subjects } = useQuery<Subject[]>({
    queryKey: ['subjects'],
    queryFn: () => api.getSubjects() as Promise<Subject[]>,
  });

  const { data: facultyList } = useQuery<Profile[]>({
    queryKey: ['faculty'],
    queryFn: () => api.getFaculty() as unknown as Promise<Profile[]>,
  });

  const { data: sections } = useQuery<Section[]>({
    queryKey: ['sections'],
    queryFn: () => api.getSections() as Promise<Section[]>,
  });

  const { data: departments } = useQuery<Department[]>({
    queryKey: ['departments'],
    queryFn: () => api.getDepartments() as Promise<Department[]>,
  });

  // Mutations
  const createMutation = useMutation({
    mutationFn: (data: object) => api.createAssignment(data),
    onSuccess: () => {
      toast.success('Subject assignment created successfully!');
      qc.invalidateQueries({ queryKey: ['assignments'] });
      setShowForm(false);
      setForm({ subject_id: '', faculty_id: '', section_id: '', academic_year: '2025-2026', semester: 1 });
    },
    onError: (e: Error) => toast.error(e.message || 'Failed to create assignment'),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteAssignment(id),
    onSuccess: () => {
      toast.success('Assignment deleted successfully!');
      qc.invalidateQueries({ queryKey: ['assignments'] });
    },
    onError: (e: Error) => toast.error(e.message || 'Failed to delete assignment'),
  });

  const getDeptCode = (deptId?: string) => {
    return departments?.find((d) => d.id === deptId)?.code || 'DEPT';
  };

  // Cross-dept detection for selected form values
  const selectedFaculty = facultyList?.find((f) => f.id === form.faculty_id);
  const selectedSubject = subjects?.find((s) => s.id === form.subject_id);
  const isSelectedCrossDept =
    selectedFaculty &&
    selectedSubject &&
    selectedFaculty.department_id &&
    selectedSubject.department_id &&
    selectedFaculty.department_id !== selectedSubject.department_id;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.subject_id || !form.faculty_id || !form.section_id) {
      toast.error('Please select a Subject, Faculty Member, and Section.');
      return;
    }
    createMutation.mutate(form);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <Clock className="w-6 h-6" style={{ color: 'var(--color-warning)' }} />
            Subject Assignments & Cross-Department Allocation
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            Assign faculty members to subjects across any department. Supports multi-department teaching.
          </p>
        </div>
        <button
          id="add-assign-btn"
          onClick={() => {
            setShowForm(true);
            setForm({
              subject_id: subjects?.[0]?.id || '',
              faculty_id: facultyList?.[0]?.id || '',
              section_id: sections?.[0]?.id || '',
              academic_year: '2025-2026',
              semester: 1,
            });
          }}
          className="btn btn-primary gap-2 text-sm"
        >
          <Plus className="w-4 h-4" /> New Subject Assignment
        </button>
      </div>

      {/* Info Banner */}
      <div className="p-4 rounded-xl flex items-start gap-3" style={{ background: 'rgba(99,102,241,0.06)', border: '1px solid rgba(99,102,241,0.2)' }}>
        <Globe className="w-5 h-5 mt-0.5 text-indigo-400 flex-shrink-0" />
        <div className="text-xs space-y-1" style={{ color: 'var(--text-secondary)' }}>
          <p className="font-semibold text-indigo-300 text-sm">Multi-Department Teacher Support</p>
          <p>
            Teachers can be assigned to subjects from <strong>any department</strong>. The AI timetable engine will automatically detect global teacher schedules across all assigned departments and prevent time-slot conflicts.
          </p>
        </div>
      </div>

      {/* Create Modal */}
      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal-content p-8 max-w-lg w-full" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold mb-2 flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
              <BookOpen className="w-5 h-5 text-indigo-400" />
              Assign Subject to Faculty
            </h2>
            <p className="text-xs mb-6" style={{ color: 'var(--text-secondary)' }}>
              Select the subject, faculty member, and section. Cross-department teaching is automatically allowed.
            </p>

            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Select Subject */}
              <div>
                <label className="label flex items-center justify-between">
                  <span>Subject</span>
                  <span className="text-[11px] text-slate-400">Target course</span>
                </label>
                <select
                  value={form.subject_id}
                  onChange={(e) => setForm({ ...form, subject_id: e.target.value })}
                  className="input text-sm"
                  style={{ cursor: 'pointer' }}
                  required
                >
                  <option value="" style={{ background: 'var(--bg-card)' }}>-- Select Subject --</option>
                  {subjects?.map((s) => (
                    <option key={s.id} value={s.id} style={{ background: 'var(--bg-card)' }}>
                      [{getDeptCode(s.department_id)}] {s.code} - {s.name} ({s.subject_type})
                    </option>
                  ))}
                </select>
              </div>

              {/* Select Faculty */}
              <div>
                <label className="label flex items-center justify-between">
                  <span>Faculty / Teacher</span>
                  <span className="text-[11px] text-slate-400">All departments</span>
                </label>
                <select
                  value={form.faculty_id}
                  onChange={(e) => setForm({ ...form, faculty_id: e.target.value })}
                  className="input text-sm"
                  style={{ cursor: 'pointer' }}
                  required
                >
                  <option value="" style={{ background: 'var(--bg-card)' }}>-- Select Faculty Member --</option>
                  {facultyList?.map((f) => (
                    <option key={f.id} value={f.id} style={{ background: 'var(--bg-card)' }}>
                      {f.full_name || f.name} ({getDeptCode(f.department_id)} Dept - {f.designation || 'Faculty'})
                    </option>
                  ))}
                </select>
              </div>

              {/* Select Section */}
              <div>
                <label className="label flex items-center justify-between">
                  <span>Target Class Section</span>
                  <span className="text-[11px] text-slate-400">Student group</span>
                </label>
                <select
                  value={form.section_id}
                  onChange={(e) => setForm({ ...form, section_id: e.target.value })}
                  className="input text-sm"
                  style={{ cursor: 'pointer' }}
                  required
                >
                  <option value="" style={{ background: 'var(--bg-card)' }}>-- Select Section --</option>
                  {sections?.map((sec) => (
                    <option key={sec.id} value={sec.id} style={{ background: 'var(--bg-card)' }}>
                      {sec.name} (Sem {sec.semester} - {sec.academic_year})
                    </option>
                  ))}
                </select>
              </div>

              {/* Academic Year & Semester */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Academic Year</label>
                  <input
                    type="text"
                    value={form.academic_year}
                    onChange={(e) => setForm({ ...form, academic_year: e.target.value })}
                    className="input"
                    required
                  />
                </div>
                <div>
                  <label className="label">Semester</label>
                  <input
                    type="number"
                    value={form.semester}
                    onChange={(e) => setForm({ ...form, semester: Number(e.target.value) })}
                    className="input"
                    min={1}
                    max={10}
                    required
                  />
                </div>
              </div>

              {/* Cross-Department Indicator in Form */}
              {isSelectedCrossDept && (
                <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs flex items-start gap-2">
                  <Globe className="w-4 h-4 mt-0.5 flex-shrink-0" />
                  <div>
                    <strong className="block font-semibold">Cross-Department Teaching Detected</strong>
                    <span>
                      {selectedFaculty?.full_name || selectedFaculty?.name} ({getDeptCode(selectedFaculty?.department_id)}) is assigned to teach {selectedSubject?.name} in {getDeptCode(selectedSubject?.department_id)} Department.
                    </span>
                  </div>
                </div>
              )}

              <div className="flex gap-3 pt-4">
                <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary flex-1">
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary flex-1" disabled={createMutation.isPending}>
                  {createMutation.isPending ? 'Assigning...' : 'Confirm Assignment'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Table Card */}
      <div className="glass-card overflow-hidden">
        {isLoading ? (
          <div className="p-8 space-y-3">
            {[...Array(6)].map((_, i) => (
              <div key={i} className="skeleton h-12" />
            ))}
          </div>
        ) : assignments?.length === 0 ? (
          <div className="p-12 text-center text-sm" style={{ color: 'var(--text-muted)' }}>
            No subject assignments found. Click &quot;New Subject Assignment&quot; to assign faculty to courses.
          </div>
        ) : (
          <table className="data-table">
            <thead>
              <tr>
                <th>Subject & Course</th>
                <th>Faculty / Teacher</th>
                <th>Teacher Dept</th>
                <th>Section</th>
                <th>Semester</th>
                <th>Teaching Type</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {assignments?.map((a, i) => (
                <motion.tr key={a.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.02 }}>
                  <td className="font-medium">
                    <div className="flex items-center gap-2">
                      <BookOpen className="w-4 h-4 text-indigo-400" />
                      <div>
                        <span className="font-semibold text-sm" style={{ color: 'var(--text-primary)' }}>
                          {a.subject_name || 'Subject'}
                        </span>
                        <span className="text-xs block" style={{ color: 'var(--text-muted)' }}>
                          Code: {a.subject_code || '—'}
                        </span>
                      </div>
                    </div>
                  </td>

                  <td>
                    <div className="flex items-center gap-2">
                      <Users className="w-4 h-4 text-emerald-400" />
                      <div>
                        <span className="font-medium text-sm" style={{ color: 'var(--text-primary)' }}>
                          {a.faculty_name || 'Faculty Member'}
                        </span>
                        <span className="text-xs block" style={{ color: 'var(--text-muted)' }}>
                          {a.faculty_email || ''}
                        </span>
                      </div>
                    </div>
                  </td>

                  <td>
                    <span className="badge badge-primary flex items-center gap-1 w-fit">
                      <Building2 className="w-3 h-3" />
                      {getDeptCode(a.faculty_department_id)}
                    </span>
                  </td>

                  <td>
                    <span className="badge badge-info">{a.section_name || 'Section'}</span>
                  </td>

                  <td>Sem {a.semester}</td>

                  <td>
                    {a.is_cross_department ? (
                      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30">
                        <Globe className="w-3.5 h-3.5" /> Cross-Department
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                        <CheckCircle2 className="w-3 h-3" /> Department Native
                      </span>
                    )}
                  </td>

                  <td>
                    <button
                      onClick={() => deleteMutation.mutate(a.id)}
                      className="p-1.5 rounded-lg hover:bg-red-500/10 text-red-400 transition-colors"
                      title="Remove Assignment"
                      disabled={deleteMutation.isPending}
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
