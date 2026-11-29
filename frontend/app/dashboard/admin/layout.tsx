'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/store/auth';
import toast from 'react-hot-toast';

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { user, isLoading } = useAuthStore();

  useEffect(() => {
    if (isLoading) return;
    if (!user) {
      router.replace('/login');
      return;
    }

    const role = (user.role || (user as { role?: string }).role || '').toLowerCase();
    if (role !== 'admin' && role !== 'super_admin') {
      toast.error('Access Denied: Only administrators can access admin management pages.');
      router.replace('/dashboard');
    }
  }, [user, isLoading, router]);

  if (isLoading) {
    return (
      <div className="min-h-64 flex items-center justify-center">
        <span className="spinner" style={{ width: 32, height: 32 }} />
      </div>
    );
  }

  const role = (user?.role || (user as unknown as { role?: string })?.role || '').toLowerCase();
  if (role !== 'admin' && role !== 'super_admin') {
    return null;
  }

  return <>{children}</>;
}
