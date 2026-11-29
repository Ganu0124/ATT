'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Users, Mail, Plus, Search, UserCheck, BookOpen, Award, Trash2 } from 'lucide-react';
import type { Profile, Department } from '@/types';

export default function FacultyPage() {
  const qc = useQueryClient();
  const [searchQuery, setSearchQuery] = useState('');
  const [deptFilter, setDeptFilter] = useState('');
  const [showAddModal, setShowAddModal] = useState(false);
  const [deleteConfirm, setDeleteConfirm] = useState<Profile | null>(null);
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    employee_id: '',
    department_id: '',
    designation: 'Assistant Professor',
    qualification: '',
    specialization: '',
    max_hours_per_week: 18,
  });

  const { data: faculty, isLoading } = useQuery<Profile[]>({
    queryKey: ['faculty', deptFilter],
    queryFn: () => api.getFaculty(deptFilter || undefined) as unknown as Promise<Profile[]>,
  });

  const { data: departments } = useQuery<Department[]>({
    queryKey: ['departments'],
    queryFn: () => api.getDepartments() as Promise<Department[]>,
  });

  const addMutation = useMutation({
    mutationFn: (data: typeof form) => api.createFaculty(data),
    onSuccess: () => {
      toast.success('Faculty member added successfully!');
      qc.invalidateQueries({ queryKey: ['faculty'] });
      setShowAddModal(false);
      setForm({
        full_name: '',
        email: '',
        employee_id: '',
        department_id: '',
        designation: 'Assistant Professor',
        qualification: '',
        specialization: '',
        max_hours_per_week: 18,
      });
    },
    onError: (e: Error) => toast.error(e.message || 'Failed to add faculty member'),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteFaculty(id),
    onSuccess: () => {
      toast.success('Faculty member removed successfully!');
      qc.invalidateQueries({ queryKey: ['faculty'] });
    },
    onError: (e: Error) => toast.error(e.message || 'Failed to remove faculty member'),
  });

  const handleAddSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.full_name || !form.email) {
      toast.error('Name and email are required');
      return;
    }
    addMutation.mutate(form);
  };

  const filteredFaculty = faculty?.filter((f) => {
    const q = searchQuery.toLowerCase();
    const matchesSearch =
      !q ||
      f.full_name?.toLowerCase().includes(q) ||
      f.email?.toLowerCase().includes(q) ||
      f.employee_id?.toLowerCase().includes(q) ||
      f.specialization?.toLowerCase().includes(q);
    return matchesSearch;
  });

  const getDeptName = (deptId?: string) => {
    return departments?.find((d) => d.id === deptId)?.name || 'General Faculty';
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <Users className="w-6 h-6" style={{ color: 'var(--color-primary-light)' }} />
            Faculty Management
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>
            {filteredFaculty?.length ?? 0} faculty members registered
          </p>
        </div>

        <div className="flex items-center gap-3 flex-wrap">
          <button onClick={() => setShowAddModal(true)} className="btn btn-primary gap-2 text-sm">
            <Plus className="w-4 h-4" /> Add Faculty Member
          </button>
        </div>
      </div>

      {/* Filters & Search */}
      <div className="flex flex-col sm:flex-row items-center gap-4">
        <div className="search-bar flex-1 flex items-center px-4 py-2 gap-3 w-full">
          <Search className="w-4 h-4 flex-shrink-0" style={{ color: 'var(--text-muted)' }} />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by name, email, employee ID, specialization..."
            className="flex-1 bg-transparent outline-none text-sm"
            style={{ color: 'var(--text-primary)' }}
          />
        </div>

        <select
          value={deptFilter}
          onChange={(e) => setDeptFilter(e.target.value)}
          className="input text-sm"
          style={{ width: 220, cursor: 'pointer' }}
        >
          <option value="" style={{ background: 'var(--bg-card)' }}>All Departments</option>
          {departments?.map((d) => (
            <option key={d.id} value={d.id} style={{ background: 'var(--bg-card)' }}>
              {d.name}
            </option>
          ))}
        </select>
      </div>

      {/* Faculty Grid */}
      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="skeleton h-44 rounded-2xl" />
          ))}
        </div>
      ) : filteredFaculty?.length === 0 ? (
        <div className="glass-card p-12 text-center text-sm" style={{ color: 'var(--text-muted)' }}>
          No faculty members found. Click &quot;Add Faculty Member&quot; to register new faculty.
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredFaculty?.map((f, i) => (
            <motion.div
              key={f.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.03 }}
              className="glass-card p-5 space-y-4 hover:border-indigo-500/50 transition-all relative group"
            >
              <div className="flex items-start gap-3">
                <div
                  className="w-12 h-12 rounded-xl flex items-center justify-center text-lg font-bold text-white flex-shrink-0"
                  style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}
                >
                  {f.full_name?.charAt(0).toUpperCase() || 'F'}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-1">
                    <h3 className="font-semibold truncate text-sm" style={{ color: 'var(--text-primary)' }}>
                      {f.full_name}
                    </h3>
                    <button
                      onClick={() => setDeleteConfirm(f)}
                      className="p-1 rounded-lg hover:bg-red-500/10 text-red-400 transition-colors"
                      title="Remove Faculty Member"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                  <p className="text-xs truncate font-medium mt-0.5" style={{ color: 'var(--color-primary-light)' }}>
                    {f.designation || 'Faculty Member'}
                  </p>
                  <p className="text-xs truncate mt-0.5" style={{ color: 'var(--text-muted)' }}>
                    {getDeptName(f.department_id)}
                  </p>
                </div>
              </div>

              <div className="space-y-2 text-xs border-t pt-3" style={{ borderColor: 'var(--border-color)', color: 'var(--text-secondary)' }}>
                <div className="flex items-center justify-between">
                  <span className="flex items-center gap-1.5" style={{ color: 'var(--text-muted)' }}>
                    <Mail className="w-3.5 h-3.5" /> Email
                  </span>
                  <span className="truncate max-w-[180px] font-medium" style={{ color: 'var(--text-primary)' }}>
                    {f.email}
                  </span>
                </div>

                {f.employee_id && (
                  <div className="flex items-center justify-between">
                    <span className="flex items-center gap-1.5" style={{ color: 'var(--text-muted)' }}>
                      <UserCheck className="w-3.5 h-3.5" /> ID
                    </span>
                    <span className="badge badge-primary">{f.employee_id}</span>
                  </div>
                )}

                {f.specialization && (
                  <div className="flex items-center justify-between">
                    <span className="flex items-center gap-1.5" style={{ color: 'var(--text-muted)' }}>
                      <BookOpen className="w-3.5 h-3.5" /> Expertise
                    </span>
                    <span className="truncate max-w-[170px]" style={{ color: 'var(--text-primary)' }}>
                      {f.specialization}
                    </span>
                  </div>
                )}

                {f.max_hours_per_week && (
                  <div className="flex items-center justify-between">
                    <span className="flex items-center gap-1.5" style={{ color: 'var(--text-muted)' }}>
                      <Award className="w-3.5 h-3.5" /> Max Hours
                    </span>
                    <span className="badge badge-success">{f.max_hours_per_week} hrs/wk</span>
                  </div>
                )}
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Add Faculty Modal */}
      {showAddModal && (
        <div className="modal-overlay" onClick={() => setShowAddModal(false)}>
          <div className="modal-content p-6 max-w-lg w-full" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold mb-1 flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
              <Users className="w-5 h-5" style={{ color: 'var(--color-primary-light)' }} />
              Add Faculty Member
            </h2>
            <p className="text-xs mb-6" style={{ color: 'var(--text-secondary)' }}>
              Enter the faculty member&apos;s name, email, credentials, and teaching capacity.
            </p>

            <form onSubmit={handleAddSubmit} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="label">Full Name *</label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. Dr. Alan Turing"
                    value={form.full_name}
                    onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                    className="input text-sm"
                  />
                </div>

                <div>
                  <label className="label">Email Address *</label>
                  <input
                    type="email"
                    required
                    placeholder="turing@college.edu"
                    value={form.email}
                    onChange={(e) => setForm({ ...form, email: e.target.value })}
                    className="input text-sm"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="label">Employee ID</label>
                  <input
                    type="text"
                    placeholder="EMP-105"
                    value={form.employee_id}
                    onChange={(e) => setForm({ ...form, employee_id: e.target.value })}
                    className="input text-sm"
                  />
                </div>

                <div>
                  <label className="label">Department</label>
                  <select
                    value={form.department_id}
                    onChange={(e) => setForm({ ...form, department_id: e.target.value })}
                    className="input text-sm"
                    style={{ cursor: 'pointer' }}
                  >
                    <option value="" style={{ background: 'var(--bg-card)' }}>Select Department</option>
                    {departments?.map((d) => (
                      <option key={d.id} value={d.id} style={{ background: 'var(--bg-card)' }}>
                        {d.name}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="label">Designation</label>
                  <select
                    value={form.designation}
                    onChange={(e) => setForm({ ...form, designation: e.target.value })}
                    className="input text-sm"
                    style={{ cursor: 'pointer' }}
                  >
                    <option value="Professor & HOD" style={{ background: 'var(--bg-card)' }}>Professor & HOD</option>
                    <option value="Professor" style={{ background: 'var(--bg-card)' }}>Professor</option>
                    <option value="Associate Professor" style={{ background: 'var(--bg-card)' }}>Associate Professor</option>
                    <option value="Assistant Professor" style={{ background: 'var(--bg-card)' }}>Assistant Professor</option>
                    <option value="Lecturer" style={{ background: 'var(--bg-card)' }}>Lecturer</option>
                  </select>
                </div>

                <div>
                  <label className="label">Max Weekly Hours</label>
                  <input
                    type="number"
                    min={4}
                    max={36}
                    value={form.max_hours_per_week}
                    onChange={(e) => setForm({ ...form, max_hours_per_week: Number(e.target.value) })}
                    className="input text-sm"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="label">Qualification</label>
                  <input
                    type="text"
                    placeholder="e.g. Ph.D. in Computer Science"
                    value={form.qualification}
                    onChange={(e) => setForm({ ...form, qualification: e.target.value })}
                    className="input text-sm"
                  />
                </div>

                <div>
                  <label className="label">Specialization</label>
                  <input
                    type="text"
                    placeholder="e.g. AI, Algorithms, Cyber Security"
                    value={form.specialization}
                    onChange={(e) => setForm({ ...form, specialization: e.target.value })}
                    className="input text-sm"
                  />
                </div>
              </div>

              <div className="flex gap-3 pt-4 border-t" style={{ borderColor: 'var(--border-color)' }}>
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="btn btn-secondary flex-1 text-sm"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={addMutation.isPending}
                  className="btn btn-primary flex-1 text-sm"
                >
                  {addMutation.isPending ? 'Saving...' : 'Add Faculty'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {deleteConfirm && (
        <div className="modal-overlay" onClick={() => setDeleteConfirm(null)}>
          <div className="modal-content p-6 max-w-sm w-full text-center" onClick={(e) => e.stopPropagation()}>
            <div className="w-12 h-12 rounded-full bg-red-500/10 text-red-400 flex items-center justify-center mx-auto mb-4">
              <Trash2 className="w-6 h-6" />
            </div>
            <h3 className="font-bold text-lg mb-1" style={{ color: 'var(--text-primary)' }}>
              Remove Faculty Member?
            </h3>
            <p className="text-xs mb-6" style={{ color: 'var(--text-secondary)' }}>
              Are you sure you want to remove <strong>{deleteConfirm.full_name}</strong> ({deleteConfirm.email})? This action cannot be undone.
            </p>
            <div className="flex gap-3">
              <button
                type="button"
                onClick={() => setDeleteConfirm(null)}
                className="btn btn-secondary flex-1 text-sm"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => {
                  deleteMutation.mutate(deleteConfirm.id);
                  setDeleteConfirm(null);
                }}
                disabled={deleteMutation.isPending}
                className="btn text-sm text-white flex-1"
                style={{ background: 'var(--color-danger)' }}
              >
                {deleteMutation.isPending ? 'Removing...' : 'Remove'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
