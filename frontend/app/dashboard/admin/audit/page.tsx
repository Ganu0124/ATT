'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { motion } from 'framer-motion';
import { Settings, User, Clock } from 'lucide-react';

export default function AuditPage() {
  const { data: logs, isLoading } = useQuery<unknown[]>({
    queryKey: ['audit-logs'],
    queryFn: () => api.getAuditLogs({ limit: 100 }) as Promise<unknown[]>,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
          <Settings className="w-6 h-6" style={{ color: 'var(--text-muted)' }} />
          Audit Logs
        </h1>
        <p className="text-sm mt-1" style={{ color: 'var(--text-secondary)' }}>Full system activity trail</p>
      </div>

      <div className="glass-card overflow-hidden">
        {isLoading ? (
          <div className="p-8 space-y-3">{[...Array(8)].map((_, i) => <div key={i} className="skeleton h-12" />)}</div>
        ) : (
          <table className="data-table">
            <thead>
              <tr><th>Action</th><th>Entity</th><th>Entity ID</th><th>User</th><th>Time</th></tr>
            </thead>
            <tbody>
              {(logs as Array<{ id: string; action: string; entity_type: string; entity_id: string; user_id: string; created_at: string }>)?.map((log, i) => (
                <motion.tr key={log.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.01 }}>
                  <td><span className={`badge ${log.action === 'delete' ? 'badge-danger' : log.action === 'create' ? 'badge-success' : 'badge-info'}`}>{log.action}</span></td>
                  <td>{log.entity_type}</td>
                  <td className="text-xs" style={{ color: 'var(--text-muted)', fontFamily: 'monospace' }}>{log.entity_id?.slice(0, 8)}...</td>
                  <td className="text-xs" style={{ color: 'var(--text-muted)' }}>{log.user_id?.slice(0, 8)}...</td>
                  <td className="text-xs" style={{ color: 'var(--text-muted)' }}>{new Date(log.created_at).toLocaleString()}</td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
