'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useAuthStore } from '@/store/auth';
import { getSupabaseClient } from '@/lib/supabase/client';
import {
  LayoutDashboard, Calendar, Users, BookOpen, Building2, GraduationCap,
  Search, BarChart2, Settings, LogOut, ChevronRight, Beaker, Clock
} from 'lucide-react';
import { motion } from 'framer-motion';

const NAV_ITEMS = [
  { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard, roles: ['super_admin', 'admin', 'hod', 'faculty', 'student'] },
  { href: '/dashboard/timetable', label: 'Timetable', icon: Calendar, roles: ['super_admin', 'admin', 'hod', 'faculty', 'student'] },
  { href: '/dashboard/search', label: 'Smart Search', icon: Search, roles: ['super_admin', 'admin', 'hod', 'faculty', 'student'] },
  { divider: true, label: 'Administration' },
  { href: '/dashboard/admin/departments', label: 'Departments', icon: Building2, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/admin/faculty', label: 'Faculty', icon: Users, roles: ['super_admin', 'admin', 'hod'] },
  { href: '/dashboard/admin/rooms', label: 'Rooms & Labs', icon: Beaker, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/admin/subjects', label: 'Subjects', icon: BookOpen, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/admin/sections', label: 'Sections', icon: GraduationCap, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/admin/assignments', label: 'Assignments', icon: Clock, roles: ['super_admin', 'admin'] },
  { divider: true, label: 'Reports' },
  { href: '/dashboard/analytics', label: 'Analytics', icon: BarChart2, roles: ['super_admin', 'admin', 'hod'] },
  { href: '/dashboard/admin/audit', label: 'Audit Logs', icon: Settings, roles: ['super_admin', 'admin'] },
];

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const user = useAuthStore((s) => s.user);
  const supabase = getSupabaseClient();

  const handleLogout = async () => {
    await supabase.auth.signOut();
    router.replace('/login');
  };

  const visibleItems = NAV_ITEMS.filter((item) => {
    if ('divider' in item && item.divider) return true;
    if (!('roles' in item) || !item.roles) return true;
    return user && item.roles.includes(user.role);
  });

  return (
    <aside className="sidebar">
      {/* Logo */}
      <div className="p-6 border-b" style={{ borderColor: 'var(--border-color)' }}>
        <Link href="/dashboard" className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
            <GraduationCap className="w-6 h-6 text-white" />
          </div>
          <div>
            <div className="font-bold text-sm gradient-text" style={{ fontFamily: 'var(--font-display)' }}>ATT System</div>
            <div className="text-xs" style={{ color: 'var(--text-muted)' }}>Timetable AI</div>
          </div>
        </Link>
      </div>

      {/* User info */}
      {user && (
        <div className="p-4 mx-4 mt-4 rounded-xl" style={{ background: 'var(--bg-glass)', border: '1px solid var(--border-color)' }}>
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
              {user.full_name.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-semibold truncate" style={{ color: 'var(--text-primary)' }}>{user.full_name}</p>
              <p className="text-xs" style={{ color: 'var(--text-muted)' }}>{user.role.replace('_', ' ').toUpperCase()}</p>
            </div>
          </div>
        </div>
      )}

      {/* Navigation */}
      <nav className="flex-1 py-4 overflow-y-auto">
        {visibleItems.map((item, index) => {
          if ('divider' in item && item.divider) {
            return (
              <div key={index} className="px-4 pt-5 pb-2">
                <p className="text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-muted)' }}>{item.label}</p>
              </div>
            );
          }

          if (!('href' in item) || !item.href) return null;
          const Icon = item.icon!;
          const isActive = pathname === item.href || (item.href !== '/dashboard' && pathname.startsWith(item.href));

          return (
            <Link key={item.href} href={item.href!} className={`sidebar-item ${isActive ? 'active' : ''}`}>
              <Icon className="w-4 h-4 flex-shrink-0" />
              <span>{item.label}</span>
              {isActive && <ChevronRight className="w-3 h-3 ml-auto" />}
            </Link>
          );
        })}
      </nav>

      {/* Logout */}
      <div className="p-4 border-t" style={{ borderColor: 'var(--border-color)' }}>
        <button onClick={handleLogout} className="sidebar-item w-full hover:text-red-400" style={{ color: 'var(--text-muted)' }}>
          <LogOut className="w-4 h-4" />
          <span>Sign Out</span>
        </button>
      </div>
    </aside>
  );
}
