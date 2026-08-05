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
  const { setUser, setToken, setLoading } = useAuthStore();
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
        } else {
          // Demo Mode Fallback profile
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
        // Fallback for dev mode
        setUser({
          id: '00000000-0000-0000-0000-000000000001',
          email: 'admin@college.edu',
          full_name: 'System Admin',
          role: 'super_admin',
          is_active: true,
          created_at: new Date().toISOString(),
        });
      } finally {
        setLoading(false);
      }
    };

    init();

    const { data: { subscription } } = supabase.auth.onAuthStateChange(async (event, session) => {
      if (event === 'SIGNED_OUT' || !session) {
        router.replace('/login');
      }
    });

    return () => subscription.unsubscribe();
  }, []);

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
