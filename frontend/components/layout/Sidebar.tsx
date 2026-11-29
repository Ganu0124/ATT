'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useAuthStore } from '@/store/auth';
import { logoutUserFromSupabase } from '@/lib/supabase-services';
import type { UserRole } from '@/types';
import {
  LayoutDashboard, Calendar, Users, BookOpen, Building2, GraduationCap,
  Search, BarChart2, Settings, LogOut, ChevronRight, Beaker, Clock, Shield,
  Sliders, AlertTriangle, CheckSquare, CalendarDays, Bell, UserCheck, Layers, Eye
} from 'lucide-react';

const NAV_ITEMS = [
  { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard, roles: ['super_admin', 'admin', 'hod', 'faculty', 'student'] },
  { href: '/dashboard/timetable', label: 'Timetable Views', icon: Calendar, roles: ['super_admin', 'admin', 'hod', 'faculty', 'student'] },
  { href: '/dashboard/editor', label: 'Interactive Editor', icon: Sliders, roles: ['super_admin', 'admin', 'hod'] },
  { href: '/dashboard/conflicts', label: 'Conflict Center', icon: AlertTriangle, roles: ['super_admin', 'admin', 'hod'] },
  { href: '/dashboard/approvals', label: 'Approval Workflow', icon: CheckSquare, roles: ['super_admin', 'admin', 'hod'] },
  
  { divider: true, label: 'Role Workspaces' },
  { href: '/dashboard/super-admin', label: 'Super Admin Overview', icon: Shield, roles: ['super_admin'] },
  { href: '/dashboard/hod', label: 'HOD Department View', icon: Building2, roles: ['super_admin', 'admin', 'hod'] },
  { href: '/dashboard/faculty', label: 'Faculty My Schedule', icon: UserCheck, roles: ['super_admin', 'admin', 'hod', 'faculty'] },
  { href: '/dashboard/student', label: 'Student Class View', icon: GraduationCap, roles: ['super_admin', 'admin', 'student'] },

  { divider: true, label: 'Academic Management' },
  { href: '/dashboard/admin/departments', label: 'Departments', icon: Building2, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/admin/programs', label: 'Programs', icon: Layers, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/admin/sections', label: 'Sections & Students', icon: GraduationCap, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/admin/subjects', label: 'Subjects & Labs', icon: BookOpen, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/admin/rooms', label: 'Campus Rooms & Labs', icon: Beaker, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/admin/faculty', label: 'Faculty Directory', icon: Users, roles: ['super_admin', 'admin', 'hod'] },
  { href: '/dashboard/admin/assignments', label: 'Course Allocations', icon: Clock, roles: ['super_admin', 'admin', 'hod'] },

  { divider: true, label: 'Operations & Reports' },
  { href: '/dashboard/calendar', label: 'Academic Calendar', icon: CalendarDays, roles: ['super_admin', 'admin', 'hod', 'faculty', 'student'] },
  { href: '/dashboard/leaves', label: 'Leave Requests', icon: Calendar, roles: ['super_admin', 'admin', 'hod', 'faculty'] },
  { href: '/dashboard/analytics', label: 'Reports & Analytics', icon: BarChart2, roles: ['super_admin', 'admin', 'hod'] },
  { href: '/dashboard/notifications', label: 'Notification Center', icon: Bell, roles: ['super_admin', 'admin', 'hod', 'faculty', 'student'] },
  { href: '/dashboard/admin/audit', label: 'Audit Logs', icon: Settings, roles: ['super_admin', 'admin'] },
  { href: '/dashboard/profile', label: 'My Profile & Settings', icon: UserCheck, roles: ['super_admin', 'admin', 'hod', 'faculty', 'student'] },
];

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const user = useAuthStore((s) => s.user);
  const setRole = useAuthStore((s) => s.setRole);
  const logout = useAuthStore((s) => s.logout);

  const handleLogout = async () => {
    await logoutUserFromSupabase(user ? {
      userId: (user as unknown as { userId?: string; id?: string }).userId || (user as unknown as { userId?: string; id?: string }).id || '',
      name: (user as { name?: string; full_name?: string }).name || (user as { full_name?: string }).full_name || 'Admin',
      email: user.email || '',
      role: ((user.role as string) === 'admin' || (user.role as string) === 'super_admin') ? 'admin' : 'user',
      createdAt: null,
      lastLogin: null,
      loginCount: 1,
      accountStatus: 'active'
    } : null);

    logout();
    router.replace('/login');
  };

  const currentRole: UserRole = (user?.role as UserRole) || 'admin';

  // Filter items based on user role
  const visibleItems = NAV_ITEMS.filter((item, idx, array) => {
    if ('divider' in item && item.divider) {
      const nextItems = array.slice(idx + 1);
      return nextItems.some((next) => {
        if ('divider' in next && next.divider) return false;
        return 'roles' in next && next.roles && (next.roles as string[]).includes(currentRole);
      });
    }
    if (!('roles' in item) || !item.roles) return true;
    return (item.roles as string[]).includes(currentRole);
  });

  const userName = (user as { name?: string; full_name?: string })?.name || (user as { full_name?: string })?.full_name || user?.email || 'Administrator';
  const userInitial = userName.charAt(0).toUpperCase();

  return (
    <aside className="sidebar flex flex-col w-64 border-r" style={{ background: 'var(--bg-secondary)', borderColor: 'var(--border-color)' }}>
      {/* Brand Header */}
      <div className="p-5 border-b" style={{ borderColor: 'var(--border-color)' }}>
        <Link href="/dashboard" className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl flex items-center justify-center shadow-lg shadow-indigo-500/20" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
            <GraduationCap className="w-6 h-6 text-white" />
          </div>
          <div>
            <div className="font-bold text-sm tracking-wide text-white" style={{ fontFamily: 'var(--font-display)' }}>Amrita ATT 2.0</div>
            <div className="text-[11px] font-medium" style={{ color: 'var(--text-muted)' }}>Mysuru Campus</div>
          </div>
        </Link>
      </div>

      {/* User Info & Role Switcher */}
      <div className="p-3 mx-3 mt-3 rounded-xl border flex flex-col gap-2" style={{ background: 'var(--bg-card)', borderColor: 'var(--border-color)' }}>
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white shadow-sm flex-shrink-0" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
            {userInitial}
          </div>
          <div className="min-w-0 flex-1">
            <p className="text-xs font-semibold truncate text-white">{userName}</p>
            <p className="text-[10px] truncate" style={{ color: 'var(--text-muted)' }}>{user?.email || 'admin@amrita.edu'}</p>
          </div>
        </div>

        {/* Live Role Switcher for Testing & Verification */}
        <div className="pt-2 border-t flex items-center justify-between gap-1" style={{ borderColor: 'var(--border-color)' }}>
          <div className="flex items-center gap-1 text-[10px] font-semibold text-slate-400">
            <Eye className="w-3 h-3 text-indigo-400" />
            <span>Role:</span>
          </div>
          <select
            value={currentRole}
            onChange={(e) => setRole(e.target.value as UserRole)}
            className="text-[10px] font-bold rounded px-1.5 py-0.5 outline-none border cursor-pointer"
            style={{
              background: 'var(--bg-glass)',
              borderColor: 'var(--border-color)',
              color: 'var(--text-primary)',
            }}
            title="Switch active role preview"
          >
            <option value="super_admin" className="bg-slate-900 text-white">Super Admin</option>
            <option value="admin" className="bg-slate-900 text-white">Administrator</option>
            <option value="hod" className="bg-slate-900 text-white">HOD</option>
            <option value="faculty" className="bg-slate-900 text-white">Faculty</option>
            <option value="student" className="bg-slate-900 text-white">Student</option>
          </select>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-3 px-2 overflow-y-auto space-y-0.5">
        {visibleItems.map((item, index) => {
          if ('divider' in item && item.divider) {
            return (
              <div key={`divider-${index}`} className="px-3 pt-4 pb-1">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">{item.label}</p>
              </div>
            );
          }

          if (!('href' in item) || !item.href) return null;
          const Icon = item.icon!;
          const isActive = pathname === item.href || (item.href !== '/dashboard' && pathname.startsWith(item.href));

          return (
            <Link
              key={item.href}
              href={item.href!}
              className={`flex items-center gap-3 px-3 py-2 rounded-xl text-xs font-medium transition-all ${
                isActive
                  ? 'bg-indigo-600/20 text-indigo-300 font-semibold border border-indigo-500/30'
                  : 'text-slate-400 hover:text-white hover:bg-white/5'
              }`}
            >
              <Icon className={`w-4 h-4 flex-shrink-0 ${isActive ? 'text-indigo-400' : 'text-slate-400'}`} />
              <span className="truncate">{item.label}</span>
              {isActive && <ChevronRight className="w-3.5 h-3.5 ml-auto text-indigo-400" />}
            </Link>
          );
        })}
      </nav>

      {/* Logout Footer */}
      <div className="p-3 border-t" style={{ borderColor: 'var(--border-color)' }}>
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 w-full px-3 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 transition-colors"
        >
          <LogOut className="w-4 h-4 text-slate-400" />
          <span>Sign Out</span>
        </button>
      </div>
    </aside>
  );
}
