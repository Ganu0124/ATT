'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Plus, Edit2, Trash2, Building2 } from 'lucide-react';
import type { Department } from '@/types';

export default function DepartmentsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState<Department | null>(null);
  const [form, setForm] = useState({ name: '', code: '', description: '' });

  const { data: departments, isLoading } = useQuery<Department[]>({
    queryKey: ['departments'],
    queryFn: () => api.getDepartments() as Promise<Department[]>,
  });

  const createMutation = useMutation({
    mutationFn: (data: object) => api.createDepartment(data),
    onSuccess: () => { toast.success('Department created'); qc.invalidateQueries({ queryKey: ['departments'] }); setShowForm(false); setForm({ name: '', code: '', description: '' }); },
    onError: (e: Error) => toast.error(e.message),
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: object }) => api.updateDepartment(id, data),
    onSuccess: () => { toast.success('Department updated'); qc.invalidateQueries({ queryKey: ['departments'] }); setEditing(null); },
    onError: (e: Error) => toast.error(e.message),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteDepartment(id),
    onSuccess: () => { toast.success('Department deleted'); qc.invalidateQueries({ queryKey: ['departments'] }); },
    onError: (e: Error) => toast.error(e.message),
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (editing) {
      updateMutation.mutate({ id: editing.id, data: form });
    } else {
      createMutation.mutate(form);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <Building2 className="w-6 h-6" style={{ color: 'var(--color-primary-light)' }} />
            Departments
          </h1>
          <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>{departments?.length ?? 0} departments</p>
        </div>
        <button id="add-dept-btn" onClick={() => { setEditing(null); setForm({ name: '', code: '', description: '' }); setShowForm(true); }} className="btn btn-primary">
          <Plus className="w-4 h-4" /> Add Department
        </button>
      </div>

      {/* Form Modal */}
      {showForm && (
        <div className="modal-overlay" onClick={() => setShowForm(false)}>
          <div className="modal-content p-8" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold mb-6">{editing ? 'Edit' : 'Add'} Department</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div><label className="label">Department Name</label><input id="dept-name" className="input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required placeholder="Computer Science & Engineering" /></div>
              <div><label className="label">Code</label><input id="dept-code" className="input" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })} required placeholder="CSE" /></div>
              <div><label className="label">Description</label><textarea className="input" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} rows={3} placeholder="Optional description..." /></div>
              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowForm(false)} className="btn btn-secondary flex-1">Cancel</button>
                <button id="dept-submit" type="submit" className="btn btn-primary flex-1" disabled={createMutation.isPending || updateMutation.isPending}>
                  {createMutation.isPending || updateMutation.isPending ? 'Saving...' : 'Save'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Table */}
      <div className="glass-card overflow-hidden">
        {isLoading ? (
          <div className="p-8 space-y-3">{[...Array(5)].map((_, i) => <div key={i} className="skeleton h-12" />)}</div>
        ) : (
          <table className="data-table">
            <thead>
              <tr>
                <th>Name</th><th>Code</th><th>Description</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {departments?.map((dept, i) => (
                <motion.tr key={dept.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.03 }}>
                  <td className="font-medium">{dept.name}</td>
                  <td><span className="badge badge-primary">{dept.code}</span></td>
                  <td style={{ color: 'var(--text-muted)', maxWidth: 300 }}>{dept.description || '—'}</td>
                  <td>
                    <div className="flex items-center gap-2">
                      <button onClick={() => { setEditing(dept); setForm({ name: dept.name, code: dept.code, description: dept.description || '' }); setShowForm(true); }} className="p-2 rounded-lg hover:bg-opacity-20 transition-colors" style={{ color: 'var(--color-primary-light)' }}>
                        <Edit2 className="w-4 h-4" />
                      </button>
                      <button onClick={() => { if (confirm('Delete this department?')) deleteMutation.mutate(dept.id); }} className="p-2 rounded-lg hover:bg-opacity-20 transition-colors" style={{ color: 'var(--color-danger)' }}>
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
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
