'use client';

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';
import {
  Bell, CheckCircle2, AlertTriangle, Info, Clock,
  CheckCheck, ArrowUpRight, Shield
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, Badge } from '@/components/ui';
import type { Notification } from '@/types';
import toast from 'react-hot-toast';

export default function NotificationCenterPage() {
  const queryClient = useQueryClient();

  const { data: notifications, isLoading, refetch } = useQuery<Notification[]>({
    queryKey: ['notifications-page'],
    queryFn: () => api.getNotifications(),
  });

  const handleMarkAllRead = async () => {
    try {
      await api.markAllNotificationsRead();
      queryClient.invalidateQueries({ queryKey: ['notifications-page'] });
      toast.success('All notifications marked as read');
    } catch {
      toast.error('Could not mark all as read');
    }
  };

  const handleMarkRead = async (id: string) => {
    try {
      await api.markNotificationRead(id);
      queryClient.invalidateQueries({ queryKey: ['notifications-page'] });
    } catch {
      // ignore
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(6, 182, 212, 0.1))', borderColor: 'rgba(99, 102, 241, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl flex items-center justify-center bg-indigo-600 shadow-lg shadow-indigo-500/30">
            <Bell className="w-8 h-8 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">Notification Center</h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                Real-Time Feeds
              </span>
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Live updates on timetable publication, room reassignments, leave approvals, and schedule adjustments.
            </p>
          </div>
        </div>

        <button
          onClick={handleMarkAllRead}
          className="flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold bg-white/10 hover:bg-white/15 text-white border border-white/10 transition-all self-start sm:self-auto"
        >
          <CheckCheck className="w-3.5 h-3.5 text-indigo-400" />
          <span>Mark All as Read</span>
        </button>
      </div>

      {/* Notifications List */}
      <Card>
        <CardHeader>
          <CardTitle>System Notifications</CardTitle>
        </CardHeader>
        <CardContent>
          {(notifications || []).length === 0 ? (
            <div className="p-8 text-center text-slate-400 text-xs">
              No notifications at this time.
            </div>
          ) : (
            <div className="divide-y divide-white/5">
              {(notifications || []).map((n) => (
                <div
                  key={n.id}
                  onClick={() => handleMarkRead(n.id)}
                  className={`p-4 transition-all flex items-start justify-between gap-4 cursor-pointer hover:bg-white/[0.03] ${
                    !n.is_read ? 'bg-indigo-500/[0.04]' : ''
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <div className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 mt-0.5 ${
                      n.type === 'error'
                        ? 'bg-rose-500/20 text-rose-400'
                        : n.type === 'warning'
                        ? 'bg-amber-500/20 text-amber-400'
                        : n.type === 'success'
                        ? 'bg-emerald-500/20 text-emerald-400'
                        : 'bg-indigo-500/20 text-indigo-400'
                    }`}>
                      {n.type === 'error' ? (
                        <AlertTriangle className="w-4 h-4" />
                      ) : n.type === 'success' ? (
                        <CheckCircle2 className="w-4 h-4" />
                      ) : (
                        <Info className="w-4 h-4" />
                      )}
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <p className={`text-xs ${!n.is_read ? 'font-bold text-white' : 'font-medium text-slate-300'}`}>
                          {n.title}
                        </p>
                        {!n.is_read && (
                          <span className="w-1.5 h-1.5 rounded-full bg-indigo-400" />
                        )}
                      </div>
                      <p className="text-xs text-slate-400 mt-1">{n.message}</p>
                      <p className="text-[10px] text-slate-500 mt-1.5 flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        <span>{n.created_at ? new Date(n.created_at).toLocaleString() : 'Just now'}</span>
                      </p>
                    </div>
                  </div>

                  {n.action_url && (
                    <a
                      href={n.action_url}
                      className="text-xs text-indigo-400 hover:text-indigo-300 flex items-center gap-1 flex-shrink-0 self-center"
                    >
                      <span>View</span>
                      <ArrowUpRight className="w-3.5 h-3.5" />
                    </a>
                  )}
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
