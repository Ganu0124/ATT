'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { useAuthStore } from '@/store/auth';
import {
  CheckSquare, CheckCircle2, XCircle, Send, Globe, Archive,
  Calendar, Clock, Shield, Eye, ArrowUpRight, MessageSquare, ChevronRight
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, StatusBadge, Modal } from '@/components/ui';
import type { TimetableVersion } from '@/types';
import toast from 'react-hot-toast';
import Link from 'next/link';

export default function ApprovalWorkflowPage() {
  const queryClient = useQueryClient();
  const user = useAuthStore((s) => s.user);
  const [selectedVersion, setSelectedVersion] = useState<TimetableVersion | null>(null);
  const [rejectModalOpen, setRejectModalOpen] = useState(false);
  const [rejectReason, setRejectReason] = useState('');

  const { data: versions, isLoading, refetch } = useQuery<TimetableVersion[]>({
    queryKey: ['approval-versions'],
    queryFn: () => api.getTimetableVersions(),
  });

  const handleSubmitForReview = async (v: TimetableVersion) => {
    toast.loading('Submitting timetable for HOD & Admin review...', { id: 'workflow' });
    try {
      await api.submitForApproval(v.id);
      queryClient.invalidateQueries({ queryKey: ['approval-versions'] });
      toast.success('Timetable submitted for approval!', { id: 'workflow' });
    } catch {
      toast.error('Could not submit version', { id: 'workflow' });
    }
  };

  const handleApprove = async (v: TimetableVersion) => {
    toast.loading('Approving timetable version...', { id: 'workflow' });
    try {
      await api.approveVersion(v.id);
      queryClient.invalidateQueries({ queryKey: ['approval-versions'] });
      toast.success('Timetable version approved! Ready for publication.', { id: 'workflow' });
    } catch {
      toast.error('Approval failed', { id: 'workflow' });
    }
  };

  const handleReject = async () => {
    if (!selectedVersion) return;
    toast.loading('Registering rejection...', { id: 'workflow' });
    try {
      await api.rejectVersion(selectedVersion.id, rejectReason);
      queryClient.invalidateQueries({ queryKey: ['approval-versions'] });
      setRejectModalOpen(false);
      setRejectReason('');
      toast.success('Timetable returned for revision.', { id: 'workflow' });
    } catch {
      toast.error('Rejection failed', { id: 'workflow' });
    }
  };

  const handlePublish = async (v: TimetableVersion) => {
    toast.loading('Publishing institutional timetable across campus...', { id: 'workflow' });
    try {
      await api.publishVersion(v.id);
      queryClient.invalidateQueries({ queryKey: ['approval-versions'] });
      toast.success('Timetable published live for students and faculty!', { id: 'workflow' });
    } catch {
      toast.error('Publication failed', { id: 'workflow' });
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(99, 102, 241, 0.1))', borderColor: 'rgba(16, 185, 129, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-emerald-600 shadow-lg shadow-emerald-500/30">
            <CheckSquare className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">Timetable Approval & Publication</h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                Governance Gate
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Multi-tier approval lifecycle: Draft ➔ Submitted ➔ Approved ➔ Published Campus-wide.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <Link
            href="/dashboard/timetable"
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-600 hover:bg-emerald-500 text-white shadow-lg shadow-emerald-600/30 transition-all"
          >
            <Calendar className="w-3.5 h-3.5" />
            <span>View All Schedules</span>
          </Link>
        </div>
      </div>

      {/* Lifecycle Flowchart Indicator */}
      <div className="p-4 rounded-xl border bg-white/5 border-white/10 flex items-center justify-between flex-wrap gap-4 text-xs">
        <div className="flex items-center gap-2">
          <span className="w-6 h-6 rounded-full bg-slate-700 text-slate-300 flex items-center justify-center font-bold text-[10px]">1</span>
          <span className="font-semibold text-slate-300">Draft Generation</span>
        </div>
        <ChevronRight className="w-4 h-4 text-slate-600 hidden sm:block" />
        <div className="flex items-center gap-2">
          <span className="w-6 h-6 rounded-full bg-amber-500/30 text-amber-300 flex items-center justify-center font-bold text-[10px]">2</span>
          <span className="font-semibold text-amber-300">Submitted for Review</span>
        </div>
        <ChevronRight className="w-4 h-4 text-slate-600 hidden sm:block" />
        <div className="flex items-center gap-2">
          <span className="w-6 h-6 rounded-full bg-indigo-500/30 text-indigo-300 flex items-center justify-center font-bold text-[10px]">3</span>
          <span className="font-semibold text-indigo-300">HOD / Admin Approved</span>
        </div>
        <ChevronRight className="w-4 h-4 text-slate-600 hidden sm:block" />
        <div className="flex items-center gap-2">
          <span className="w-6 h-6 rounded-full bg-emerald-500/30 text-emerald-300 flex items-center justify-center font-bold text-[10px]">4</span>
          <span className="font-semibold text-emerald-300">Published Live</span>
        </div>
      </div>

      {/* Version Table */}
      <Card>
        <CardHeader>
          <CardTitle>Timetable Version Registry</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b text-slate-400" style={{ borderColor: 'var(--border-color)' }}>
                  <th className="pb-3 font-semibold">Label / Version</th>
                  <th className="pb-3 font-semibold">Semester</th>
                  <th className="pb-3 font-semibold">Fitness</th>
                  <th className="pb-3 font-semibold">Status</th>
                  <th className="pb-3 font-semibold">Created</th>
                  <th className="pb-3 font-semibold text-right">Workflow Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {(versions || []).map((v) => (
                  <tr key={v.id} className="hover:bg-white/5 transition-colors">
                    <td className="py-3 font-medium text-white">
                      <div className="font-bold">{v.label || 'Autumn Schedule'}</div>
                      <div className="text-[10px] text-slate-400">{v.academic_year}</div>
                    </td>
                    <td className="py-3 text-slate-300">Sem {v.semester}</td>
                    <td className="py-3 font-bold text-emerald-400">{v.fitness_score || 95}%</td>
                    <td className="py-3">
                      <StatusBadge status={v.status} />
                    </td>
                    <td className="py-3 text-slate-400">
                      {v.created_at ? new Date(v.created_at).toLocaleDateString() : 'Recent'}
                    </td>
                    <td className="py-3 text-right">
                      <div className="flex items-center justify-end gap-1.5">
                        <Link
                          href={`/dashboard/timetable?version_id=${v.id}`}
                          className="px-2.5 py-1 rounded bg-white/10 hover:bg-white/20 text-slate-200 transition-all font-semibold text-[11px]"
                        >
                          View
                        </Link>

                        {v.status === 'draft' && (
                          <button
                            onClick={() => handleSubmitForReview(v)}
                            className="px-2.5 py-1 rounded bg-amber-600 hover:bg-amber-500 text-white font-semibold text-[11px] flex items-center gap-1"
                          >
                            <Send className="w-3 h-3" />
                            <span>Submit</span>
                          </button>
                        )}

                        {v.status === 'submitted' && (
                          <>
                            <button
                              onClick={() => handleApprove(v)}
                              className="px-2.5 py-1 rounded bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-[11px] flex items-center gap-1"
                            >
                              <CheckCircle2 className="w-3 h-3" />
                              <span>Approve</span>
                            </button>
                            <button
                              onClick={() => {
                                setSelectedVersion(v);
                                setRejectModalOpen(true);
                              }}
                              className="px-2.5 py-1 rounded bg-rose-600 hover:bg-rose-500 text-white font-semibold text-[11px] flex items-center gap-1"
                            >
                              <XCircle className="w-3 h-3" />
                              <span>Reject</span>
                            </button>
                          </>
                        )}

                        {v.status === 'approved' && (
                          <button
                            onClick={() => handlePublish(v)}
                            className="px-2.5 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-[11px] flex items-center gap-1 shadow-md shadow-emerald-600/20"
                          >
                            <Globe className="w-3 h-3" />
                            <span>Publish Live</span>
                          </button>
                        )}

                        {v.status === 'published' && (
                          <span className="text-[11px] text-emerald-400 font-semibold px-2 py-0.5 rounded bg-emerald-500/10 border border-emerald-500/20">
                            Active Campus-wide
                          </span>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Rejection Reason Modal */}
      {rejectModalOpen && (
        <Modal
          isOpen={rejectModalOpen}
          onClose={() => setRejectModalOpen(false)}
          title="Reject Timetable Version"
          description="Provide feedback to the timetable coordinator explaining what needs revision"
        >
          <div className="space-y-4 text-xs">
            <div>
              <label className="block text-slate-400 font-semibold mb-1">Reason for Rejection</label>
              <textarea
                value={rejectReason}
                onChange={(e) => setRejectReason(e.target.value)}
                placeholder="e.g. Excessive Friday afternoon classes for BCA section; shift lab to Thursday."
                rows={4}
                className="w-full bg-slate-900 border border-white/15 rounded-lg p-2.5 text-white"
              />
            </div>

            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setRejectModalOpen(false)}
                className="btn btn-secondary px-3 py-1.5 text-xs"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleReject}
                className="btn btn-primary px-3 py-1.5 text-xs bg-rose-600 hover:bg-rose-500 text-white"
              >
                Confirm Rejection
              </button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}
