'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import {
  Layers, Plus, Building2, Clock, Trash2, Edit3,
  Search, CheckCircle2
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, Badge, Modal } from '@/components/ui';
import type { Program, Department } from '@/types';
import toast from 'react-hot-toast';

export default function ProgramsPage() {
  const queryClient = useQueryClient();
  const [modalOpen, setModalOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [newProgram, setNewProgram] = useState({
    name: '',
    code: '',
    department_id: '',
    duration_years: 2,
    total_semesters: 4,
  });

  const { data: programs, isLoading } = useQuery<Program[]>({
    queryKey: ['programs-list'],
    queryFn: () => api.getPrograms(),
  });

  const { data: departments } = useQuery<Department[]>({
    queryKey: ['departments-list'],
    queryFn: () => api.getDepartments(),
  });

  const filteredPrograms = (programs || []).filter((p) =>
    p.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    p.code.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleCreate = async () => {
    if (!newProgram.name || !newProgram.code || !newProgram.department_id) {
      toast.error('All fields are required');
      return;
    }
    toast.loading('Creating academic program...', { id: 'prog' });
    try {
      await api.createProgram(newProgram);
      queryClient.invalidateQueries({ queryKey: ['programs-list'] });
      setModalOpen(false);
      setNewProgram({ name: '', code: '', department_id: '', duration_years: 2, total_semesters: 4 });
      toast.success('Academic program added cleanly!', { id: 'prog' });
    } catch {
      toast.error('Creation failed', { id: 'prog' });
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(168, 85, 247, 0.1))', borderColor: 'rgba(99, 102, 241, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-indigo-600 shadow-lg shadow-indigo-500/30">
            <Layers className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">Academic Degree Programs</h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                Curriculum Hierarchy
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Undergraduate and Postgraduate degree structures, semester durations, and section alignments.
            </p>
          </div>
        </div>

        <button
          onClick={() => setModalOpen(true)}
          className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white shadow-lg shadow-indigo-600/30 transition-all self-start sm:self-auto"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Add Program</span>
        </button>
      </div>

      {/* Program Table */}
      <Card>
        <CardHeader>
          <CardTitle>Program Directory</CardTitle>
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search programs..."
            className="text-xs bg-slate-900 border border-white/10 rounded-lg px-3 py-1.5 text-white outline-none"
          />
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b text-slate-400" style={{ borderColor: 'var(--border-color)' }}>
                  <th className="pb-3 font-semibold">Program Code</th>
                  <th className="pb-3 font-semibold">Degree Program Name</th>
                  <th className="pb-3 font-semibold">Duration</th>
                  <th className="pb-3 font-semibold">Semesters</th>
                  <th className="pb-3 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {filteredPrograms.map((p) => (
                  <tr key={p.id} className="hover:bg-white/5 transition-colors">
                    <td className="py-3 font-bold text-indigo-400">{p.code}</td>
                    <td className="py-3 font-semibold text-white">{p.name}</td>
                    <td className="py-3 text-slate-300">{p.duration_years} Years</td>
                    <td className="py-3 text-slate-300">{p.total_semesters} Semesters</td>
                    <td className="py-3">
                      <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                        ACTIVE
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Add Program Modal */}
      {modalOpen && (
        <Modal
          isOpen={modalOpen}
          onClose={() => setModalOpen(false)}
          title="Add New Degree Program"
          description="Create a curriculum degree program and associate it with a campus department."
        >
          <div className="space-y-4 text-xs">
            <div>
              <label className="block text-slate-400 font-semibold mb-1">Program Name</label>
              <input
                value={newProgram.name}
                onChange={(e) => setNewProgram({ ...newProgram, name: e.target.value })}
                placeholder="e.g. Master of Computer Applications (MCA)"
                className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-slate-400 font-semibold mb-1">Program Code</label>
                <input
                  value={newProgram.code}
                  onChange={(e) => setNewProgram({ ...newProgram, code: e.target.value })}
                  placeholder="e.g. MCA"
                  className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
                />
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Department</label>
                <select
                  value={newProgram.department_id}
                  onChange={(e) => setNewProgram({ ...newProgram, department_id: e.target.value })}
                  className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
                >
                  <option value="">Select Department</option>
                  {(departments || []).map((d) => (
                    <option key={d.id} value={d.id}>{d.name} ({d.code})</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-slate-400 font-semibold mb-1">Duration (Years)</label>
                <input
                  type="number"
                  value={newProgram.duration_years}
                  onChange={(e) => setNewProgram({ ...newProgram, duration_years: Number(e.target.value) })}
                  className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
                />
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Total Semesters</label>
                <input
                  type="number"
                  value={newProgram.total_semesters}
                  onChange={(e) => setNewProgram({ ...newProgram, total_semesters: Number(e.target.value) })}
                  className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
                />
              </div>
            </div>

            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setModalOpen(false)}
                className="btn btn-secondary px-3 py-1.5 text-xs"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleCreate}
                className="btn btn-primary px-3 py-1.5 text-xs"
              >
                Create Program
              </button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}
