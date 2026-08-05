'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { getSupabaseClient } from '@/lib/supabase/client';
import { useAuthStore } from '@/store/auth';
import { api } from '@/lib/api';
import Sidebar from '@/components/layout/Sidebar';
import Header from '@/components/layout/Header';
import type { Profile } from '@/types';

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { user, setUser, setToken, isLoading, setLoading } = useAuthStore();
  const supabase = getSupabaseClient();

  useEffect(() => {
    const init = async () => {
      setLoading(true);
      try {
        const { data: { session } } = await supabase.auth.getSession();
        if (session) {
          setToken(session.access_token);
          const profile = await api.getMe() as Profile;
          setUser(profile);
        } else if (!user) {
          // Demo Mode Fallback profile if no active user session
          setUser({
            id: '00000000-0000-0000-0000-000000000001',
            email: 'admin@college.edu',
            full_name: 'System Admin',
            role: 'super_admin',
            is_active: true,
            created_at: new Date().toISOString(),
          });
        }
      } catch {
        if (!user) {
          setUser({
            id: '00000000-0000-0000-0000-000000000001',
            email: 'admin@college.edu',
            full_name: 'System Admin',
            role: 'super_admin',
            is_active: true,
            created_at: new Date().toISOString(),
          });
        }
      } finally {
        setLoading(false);
      }
    };

    init();

    const { data: { subscription } } = supabase.auth.onAuthStateChange(async (event, session) => {
      if (event === 'SIGNED_OUT') {
        useAuthStore.getState().logout();
        router.replace('/login');
      } else if (event === 'SIGNED_IN' && session) {
        setToken(session.access_token);
        try {
          const profile = await api.getMe() as Profile;
          setUser(profile);
        } catch {
          /* ignore */
        }
      }
    });

    return () => subscription.unsubscribe();
  }, []);

  if (isLoading && !user) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: 'var(--bg-primary)' }}>
        <div className="text-center">
          <span className="spinner mx-auto mb-4" style={{ width: 40, height: 40 }} />
          <p className="text-sm mt-2" style={{ color: 'var(--text-muted)' }}>Loading ATT System...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen" style={{ background: 'var(--bg-primary)' }}>
      <Sidebar />
      <div className="flex-1 flex flex-col" style={{ marginLeft: '260px' }}>
        <Header />
        <main className="flex-1 p-6 overflow-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
