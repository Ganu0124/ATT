'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import {
  Calendar, Clock, CheckCircle2, XCircle, AlertCircle,
  Plus, Send, User, Filter, Wrench
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, StatusBadge, Modal } from '@/components/ui';
import type { FacultyLeave, Profile } from '@/types';
import toast from 'react-hot-toast';

export default function LeaveManagementPage() {
  const queryClient = useQueryClient();
  const user = useAuthStore((s) => s.user);
  const [modalOpen, setModalOpen] = useState(false);
  const [newLeave, setNewLeave] = useState({
    start_date: '',
    end_date: '',
    reason: '',
  });

  const { data: leaves, isLoading } = useQuery<FacultyLeave[]>({
    queryKey: ['leaves-list'],
    queryFn: () => api.getMyLeaves(),
  });

  const { data: facultyList } = useQuery<Profile[]>({
    queryKey: ['faculty-list'],
    queryFn: () => api.getFaculty(),
  });

  const handleApplyLeave = async () => {
    if (!newLeave.start_date || !newLeave.end_date || !newLeave.reason) {
      toast.error('All fields are required');
      return;
    }
    toast.loading('Submitting leave request...', { id: 'leave' });
    try {
      await api.createLeave({
        faculty_id: user?.userId || 'f1',
        start_date: newLeave.start_date,
        end_date: newLeave.end_date,
        reason: newLeave.reason,
      });
      queryClient.invalidateQueries({ queryKey: ['leaves-list'] });
      setModalOpen(false);
      setNewLeave({ start_date: '', end_date: '', reason: '' });
      toast.success('Leave request submitted for HOD approval!', { id: 'leave' });
    } catch {
      toast.error('Submission failed', { id: 'leave' });
    }
  };

  const handleStatusUpdate = async (id: string, status: 'approved' | 'rejected') => {
    toast.loading(`Updating leave status to ${status}...`, { id: 'leave-status' });
    try {
      await api.updateLeaveStatus(id, { status, approved_by: user?.name || 'Administrator' });
      queryClient.invalidateQueries({ queryKey: ['leaves-list'] });
      toast.success(`Leave request ${status}!`, { id: 'leave-status' });
    } catch {
      toast.error('Update failed', { id: 'leave-status' });
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(245, 158, 11, 0.15), rgba(99, 102, 241, 0.1))', borderColor: 'rgba(245, 158, 11, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-amber-600 shadow-lg shadow-amber-500/30">
            <Calendar className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">Faculty Leave Management</h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/30">
                Staff Operations
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Apply for academic/medical leave, review department requests, and auto-repair timetable impact.
            </p>
          </div>
        </div>

        <button
          onClick={() => setModalOpen(true)}
          className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-amber-600 hover:bg-amber-500 text-white shadow-lg shadow-amber-600/30 transition-all self-start sm:self-auto"
        >
          <Plus className="w-3.5 h-3.5" />
          <span>Apply for Leave</span>
        </button>
      </div>

      {/* Leaves Table */}
      <Card>
        <CardHeader>
          <CardTitle>Leave Requests & Approvals</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b text-slate-400" style={{ borderColor: 'var(--border-color)' }}>
                  <th className="pb-3 font-semibold">Faculty</th>
                  <th className="pb-3 font-semibold">Leave Window</th>
                  <th className="pb-3 font-semibold">Reason</th>
                  <th className="pb-3 font-semibold">Status</th>
                  <th className="pb-3 font-semibold text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {(leaves || []).map((l) => {
                  const facultyObj = (facultyList || []).find((f) => f.id === l.faculty_id);
                  const facultyName = facultyObj?.name || facultyObj?.full_name || 'Dr. Anand (CS)';
                  return (
                    <tr key={l.id} className="hover:bg-white/5 transition-colors">
                      <td className="py-3 font-semibold text-white">{facultyName}</td>
                      <td className="py-3 text-slate-300">
                        {l.start_date} ➔ {l.end_date}
                      </td>
                      <td className="py-3 text-slate-300 max-w-xs truncate">{l.reason}</td>
                      <td className="py-3">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                          l.status === 'approved'
                            ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
                            : l.status === 'rejected'
                            ? 'bg-rose-500/20 text-rose-300 border border-rose-500/30'
                            : 'bg-amber-500/20 text-amber-300 border border-amber-500/30'
                        }`}>
                          {l.status}
                        </span>
                      </td>
                      <td className="py-3 text-right">
                        {l.status === 'pending' ? (
                          <div className="flex items-center justify-end gap-1.5">
                            <button
                              onClick={() => handleStatusUpdate(l.id, 'approved')}
                              className="px-2 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-[11px] flex items-center gap-1"
                            >
                              <CheckCircle2 className="w-3 h-3" />
                              <span>Approve</span>
                            </button>
                            <button
                              onClick={() => handleStatusUpdate(l.id, 'rejected')}
                              className="px-2 py-1 rounded bg-rose-600 hover:bg-rose-500 text-white font-semibold text-[11px] flex items-center gap-1"
                            >
                              <XCircle className="w-3 h-3" />
                              <span>Reject</span>
                            </button>
                          </div>
                        ) : (
                          <span className="text-[11px] text-slate-500 italic">Resolved</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Apply Leave Modal */}
      {modalOpen && (
        <Modal
          isOpen={modalOpen}
          onClose={() => setModalOpen(false)}
          title="Apply for Academic / Medical Leave"
          description="Approved leaves automatically update the CSP timetable engine constraint H5."
        >
          <div className="space-y-4 text-xs">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-slate-400 font-semibold mb-1">Start Date</label>
                <input
                  type="date"
                  value={newLeave.start_date}
                  onChange={(e) => setNewLeave({ ...newLeave, start_date: e.target.value })}
                  className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
                />
              </div>
              <div>
                <label className="block text-slate-400 font-semibold mb-1">End Date</label>
                <input
                  type="date"
                  value={newLeave.end_date}
                  onChange={(e) => setNewLeave({ ...newLeave, end_date: e.target.value })}
                  className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
                />
              </div>
            </div>

            <div>
              <label className="block text-slate-400 font-semibold mb-1">Reason for Leave</label>
              <textarea
                value={newLeave.reason}
                onChange={(e) => setNewLeave({ ...newLeave, reason: e.target.value })}
                placeholder="e.g. Attending IEEE International Conference on AI"
                rows={3}
                className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
              />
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
                onClick={handleApplyLeave}
                className="btn btn-primary px-3 py-1.5 text-xs bg-amber-600 hover:bg-amber-500 text-white"
              >
                Submit Application
              </button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}
