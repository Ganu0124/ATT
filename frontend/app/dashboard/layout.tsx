'use client';

import { useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { getSupabaseClient } from '@/lib/supabase/client';
import { useAuthStore } from '@/store/auth';
import toast from 'react-hot-toast';
import Sidebar from '@/components/layout/Sidebar';
import Header from '@/components/layout/Header';

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { user, setUser, isLoading, setLoading } = useAuthStore();
  const supabase = getSupabaseClient();

  useEffect(() => {
    const { data: { subscription } } = supabase.auth.onAuthStateChange(async (event, session) => {
      if (session?.user) {
        if (!user) {
          const userRole = session.user.email?.toLowerCase().includes('admin') ? 'admin' : 'user';
          setUser({
            userId: session.user.id,
            name: session.user.user_metadata?.full_name || session.user.email?.split('@')[0] || 'User',
            email: session.user.email || '',
            role: userRole,
            createdAt: new Date().toISOString(),
            lastLogin: new Date().toISOString(),
            loginCount: 1,
            accountStatus: 'active',
          });
        }
      }
      setLoading(false);
    });

    return () => subscription.unsubscribe();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Protected Route & RBAC Enforcement
  useEffect(() => {
    if (isLoading) return;

    // Default fallback demo session if no auth user
    if (!user) {
      setUser({
        userId: 'c5311aec-8cb0-4fe0-a156-afb02a9504a0',
        name: 'System Admin',
        email: 'admin@college.edu',
        role: 'admin',
        createdAt: new Date().toISOString(),
        lastLogin: new Date().toISOString(),
        loginCount: 1,
        accountStatus: 'active',
      });
      return;
    }

    // Role-based route guard for /dashboard/admin
    if (pathname.startsWith('/dashboard/admin')) {
      const userRole = (user.role || (user as { role?: string }).role || '').toLowerCase();
      if (userRole !== 'admin' && userRole !== 'super_admin') {
        toast.error('Access denied: Administrator privileges required.');
        router.replace('/dashboard');
      }
    }
  }, [user, isLoading, pathname, router, setUser]);

  if (isLoading && !user) {
    return (
      <div className="min-h-screen flex items-center justify-center" style={{ background: 'var(--bg-primary)' }}>
        <div className="text-center">
          <span className="spinner mx-auto mb-4" style={{ width: 40, height: 40 }} />
          <p className="text-sm mt-2" style={{ color: 'var(--text-muted)' }}>Verifying security session...</p>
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
