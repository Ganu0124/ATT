'use client';

import { useState, useEffect } from 'react';
import { getSupabaseClient } from '@/lib/supabase/client';
import { Database, ShieldCheck, UserCheck, RefreshCw, CheckCircle2, AlertCircle, Sparkles } from 'lucide-react';
import Link from 'next/link';

export default function SupabaseTestPage() {
  const [status, setStatus] = useState<'loading' | 'connected' | 'error'>('loading');
  const [sessionInfo, setSessionInfo] = useState<string | null>(null);
  const [tableCount, setTableCount] = useState<number | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const testConnection = async () => {
    setStatus('loading');
    setErrorMessage(null);
    try {
      const supabase = getSupabaseClient();

      // 1. Fetch current auth session
      const { data: { session }, error: authError } = await supabase.auth.getSession();
      if (authError) throw authError;

      setSessionInfo(session ? `Active Session: ${session.user.email}` : 'No active user session (Anonymous Client Connected)');

      // 2. Query profiles or departments table
      const { count, error: dbError } = await supabase
        .from('profiles')
        .select('*', { count: 'exact', head: true });

      if (dbError && dbError.code !== 'PGRST116') {
        // Fallback test query on departments
        const { count: deptCount } = await supabase
          .from('departments')
          .select('*', { count: 'exact', head: true });
        setTableCount(deptCount ?? 0);
      } else {
        setTableCount(count ?? 0);
      }

      setStatus('connected');
    } catch (err: unknown) {
      setStatus('error');
      setErrorMessage((err as Error).message || 'Failed to connect to Supabase');
    }
  };

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    testConnection();
  }, []);

  return (
    <div className="min-h-screen flex items-center justify-center p-6 relative overflow-hidden" style={{ background: 'var(--bg-primary)' }}>
      <div className="absolute top-1/4 left-1/4 w-96 h-96 rounded-full opacity-10" style={{ background: 'radial-gradient(circle, #3ecf8e, transparent)', filter: 'blur(80px)' }} />

      <div className="glass-card max-w-lg w-full p-8 space-y-6">
        <div className="flex items-center justify-between border-b pb-4" style={{ borderColor: 'var(--border-color)' }}>
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-xl flex items-center justify-center bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              <Database className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-xl font-bold" style={{ fontFamily: 'var(--font-display)' }}>Supabase Connection Test</h1>
              <p className="text-xs text-slate-400">Live Project Connection Diagnostic</p>
            </div>
          </div>
          <span className="badge badge-success text-xs flex items-center gap-1">
            <Sparkles className="w-3 h-3" /> Supabase
          </span>
        </div>

        {/* Status Indicator */}
        <div className="p-4 rounded-xl border flex items-center gap-4" style={{ background: status === 'connected' ? 'rgba(16, 185, 129, 0.08)' : status === 'error' ? 'rgba(244, 63, 94, 0.08)' : 'rgba(99, 102, 241, 0.08)', borderColor: status === 'connected' ? 'rgba(16, 185, 129, 0.3)' : status === 'error' ? 'rgba(244, 63, 94, 0.3)' : 'rgba(99, 102, 241, 0.3)' }}>
          {status === 'loading' && <span className="spinner" style={{ width: 24, height: 24 }} />}
          {status === 'connected' && <CheckCircle2 className="w-6 h-6 text-emerald-400 flex-shrink-0" />}
          {status === 'error' && <AlertCircle className="w-6 h-6 text-rose-400 flex-shrink-0" />}

          <div>
            <p className="text-sm font-semibold">
              {status === 'loading' && 'Testing Supabase connection...'}
              {status === 'connected' && 'Supabase Connection Successful!'}
              {status === 'error' && 'Connection Failed'}
            </p>
            <p className="text-xs text-slate-400 mt-0.5">
              URL: <code className="text-emerald-400">https://azoiygfwfipcyceyxgkq.supabase.co</code>
            </p>
          </div>
        </div>

        {/* Connection Details */}
        {status === 'connected' && (
          <div className="space-y-3 text-xs">
            <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-700/50 flex items-center justify-between">
              <span className="text-slate-400 flex items-center gap-2"><UserCheck className="w-4 h-4 text-emerald-400" /> Auth Session Status</span>
              <span className="font-semibold text-slate-200">{sessionInfo}</span>
            </div>

            <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-700/50 flex items-center justify-between">
              <span className="text-slate-400 flex items-center gap-2"><ShieldCheck className="w-4 h-4 text-emerald-400" /> Database Table Query</span>
              <span className="font-semibold text-slate-200">{tableCount !== null ? `${tableCount} Rows Queried` : 'Query Responded'}</span>
            </div>
          </div>
        )}

        {status === 'error' && errorMessage && (
          <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs">
            {errorMessage}
          </div>
        )}

        <div className="flex gap-3 pt-2">
          <button onClick={testConnection} disabled={status === 'loading'} className="btn btn-secondary flex-1 flex items-center justify-center gap-2 text-xs">
            <RefreshCw className={`w-3.5 h-3.5 ${status === 'loading' ? 'animate-spin' : ''}`} /> Re-test Connection
          </button>
          <Link href="/login" className="btn btn-primary flex-1 text-center text-xs">
            Go to Login Page →
          </Link>
        </div>
      </div>
    </div>
  );
}
