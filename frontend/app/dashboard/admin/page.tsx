'use client';

import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import toast from 'react-hot-toast';
import {
  Shield, Users, UserCheck, UserX, Activity, Search, Filter,
  Eye, UserCog, Trash2, CheckCircle2, Clock, Mail, Hash, RefreshCw, X
} from 'lucide-react';
import { useAuthStore } from '@/store/auth';
import {
  fetchUsersFromSupabase,
  fetchAdminActivitiesFromSupabase,
  updateUserRoleInSupabase,
  updateUserStatusInSupabase,
  deleteUserFromSupabase,
  formatTimestamp,
  type UserProfile,
  type AdminActivity
} from '@/lib/supabase-services';

export default function AdminDashboardPage() {
  const currentUser = useAuthStore((s) => s.user);

  // States
  const [users, setUsers] = useState<UserProfile[]>([]);
  const [activities, setActivities] = useState<AdminActivity[]>([]);
  const [loading, setLoading] = useState(true);

  // Filters & Search
  const [searchTerm, setSearchTerm] = useState('');
  const [roleFilter, setRoleFilter] = useState<'all' | 'admin' | 'user'>('all');
  const [statusFilter, setStatusFilter] = useState<'all' | 'active' | 'inactive'>('all');

  // Modals & Action Confirmation
  const [selectedUser, setSelectedUser] = useState<UserProfile | null>(null);
  const [viewUserModal, setViewUserModal] = useState(false);
  const [confirmModal, setConfirmModal] = useState<{
    isOpen: boolean;
    type: 'role' | 'status' | 'delete';
    user: UserProfile | null;
    targetRole?: 'admin' | 'user';
    targetStatus?: 'active' | 'inactive';
  }>({ isOpen: false, type: 'role', user: null });

  const [processing, setProcessing] = useState(false);

  // Load Supabase data
  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [userList, actList] = await Promise.all([
        fetchUsersFromSupabase(),
        fetchAdminActivitiesFromSupabase()
      ]);
      setUsers(userList);
      setActivities(actList);
    } catch {
      toast.error('Failed to sync Supabase database.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    loadData();
  }, [loadData]);

  // Admin Profile info formatting
  const adminName = (currentUser as { name?: string; full_name?: string })?.name || (currentUser as { full_name?: string })?.full_name || currentUser?.email?.split('@')[0] || 'Admin';
  const adminEmail = currentUser?.email || 'admin@college.edu';
  const adminStatus = 'Active';
  const adminLastLogin = (currentUser as { lastLogin?: string })?.lastLogin
    ? new Date((currentUser as { lastLogin?: string }).lastLogin!).toLocaleString()
    : new Date().toLocaleString();
  const adminLoginCount = (currentUser as { loginCount?: number })?.loginCount || 1;

  // System Stats
  const totalUsers = users.length;
  const activeUsers = users.filter((u) => u.accountStatus === 'active').length;
  const inactiveUsers = users.filter((u) => u.accountStatus === 'inactive').length;
  const totalAdmins = users.filter((u) => u.role === 'admin').length;
  const recentLogins = users.filter((u) => {
    if (!u.lastLogin) return false;
    const loginTime = new Date(formatTimestamp(u.lastLogin)).getTime();
    return !isNaN(loginTime);
  }).length;

  // Filtered Users Table
  const filteredUsers = users.filter((u) => {
    const matchesSearch =
      u.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      u.email.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesRole = roleFilter === 'all' || u.role === roleFilter;
    const matchesStatus = statusFilter === 'all' || u.accountStatus === statusFilter;
    return matchesSearch && matchesRole && matchesStatus;
  });

  // Helper for admin action call
  const getCurrentAdminProfile = () => ({
    userId: (currentUser as unknown as { userId?: string; id?: string })?.userId || (currentUser as unknown as { userId?: string; id?: string })?.id || 'admin-001',
    name: adminName,
    email: adminEmail,
    role: 'admin' as const,
    createdAt: null,
    lastLogin: null,
    loginCount: adminLoginCount,
    accountStatus: 'active' as const
  });

  // Action Handlers
  const handleConfirmAction = async () => {
    if (!confirmModal.user) return;
    setProcessing(true);
    const adminObj = getCurrentAdminProfile();

    try {
      if (confirmModal.type === 'role' && confirmModal.targetRole) {
        await updateUserRoleInSupabase(adminObj, confirmModal.user.userId, confirmModal.targetRole);
        toast.success(`Updated ${confirmModal.user.name}'s role to ${confirmModal.targetRole.toUpperCase()}`);
      } else if (confirmModal.type === 'status' && confirmModal.targetStatus) {
        await updateUserStatusInSupabase(adminObj, confirmModal.user.userId, confirmModal.targetStatus);
        toast.success(`Account status for ${confirmModal.user.name} set to ${confirmModal.targetStatus.toUpperCase()}`);
      } else if (confirmModal.type === 'delete') {
        await deleteUserFromSupabase(adminObj, confirmModal.user.userId);
        toast.success(`User account for ${confirmModal.user.name} has been deleted.`);
      }
      setConfirmModal({ isOpen: false, type: 'role', user: null });
      await loadData();
    } catch {
      toast.error('Operation failed');
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
            <Shield className="w-6 h-6 text-emerald-400" /> Admin Dashboard & Security Control
          </h1>
          <p className="mt-1 text-sm" style={{ color: 'var(--text-secondary)' }}>
            Firestore Database User Management, Role-Based Access Control, and System Activity Monitoring.
          </p>
        </div>
        <button
          onClick={loadData}
          disabled={loading}
          className="btn btn-secondary text-xs py-2 px-3 gap-2 self-start md:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /> Sync Firestore
        </button>
      </div>

      {/* ADMIN PROFILE SECTION */}
      <motion.div
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass-card p-6 border border-emerald-500/20 bg-emerald-500/5 relative overflow-hidden"
      >
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6">
          <div className="flex items-center gap-4">
            <div className="w-16 h-16 rounded-2xl flex items-center justify-center text-2xl font-bold text-white shadow-lg" style={{ background: 'linear-gradient(135deg, #10b981, #059669)' }}>
              {adminName.charAt(0).toUpperCase()}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-xl font-bold" style={{ fontFamily: 'var(--font-display)' }}>Welcome, {adminName}</h2>
                <span className="badge badge-success text-xs px-2.5 py-0.5">ADMINISTRATOR</span>
              </div>
              <p className="text-xs mt-1 flex items-center gap-3" style={{ color: 'var(--text-secondary)' }}>
                <span className="flex items-center gap-1"><Mail className="w-3.5 h-3.5" /> {adminEmail}</span>
                <span className="flex items-center gap-1"><CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Status: {adminStatus}</span>
              </p>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-2 gap-4 w-full lg:w-auto">
            <div className="p-3 rounded-xl bg-slate-900/40 border border-slate-700/50 text-xs">
              <p className="text-slate-400 flex items-center gap-1 mb-1"><Clock className="w-3 h-3 text-emerald-400" /> Last Login</p>
              <p className="font-semibold text-slate-200">{adminLastLogin}</p>
            </div>
            <div className="p-3 rounded-xl bg-slate-900/40 border border-slate-700/50 text-xs">
              <p className="text-slate-400 flex items-center gap-1 mb-1"><Hash className="w-3 h-3 text-emerald-400" /> Login Count</p>
              <p className="font-semibold text-slate-200">{adminLoginCount} Logins</p>
            </div>
          </div>
        </div>
      </motion.div>

      {/* SYSTEM STATISTICS GRID */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        <div className="stat-card stat-card-primary">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider mb-2" style={{ color: 'var(--text-muted)' }}>Total Users</p>
              <p className="text-3xl font-bold" style={{ fontFamily: 'var(--font-display)' }}>{totalUsers}</p>
              <p className="text-xs mt-2" style={{ color: 'var(--text-secondary)' }}>Registered accounts</p>
            </div>
            <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: 'var(--bg-glass)' }}>
              <Users className="w-5 h-5 text-indigo-400" />
            </div>
          </div>
        </div>

        <div className="stat-card stat-card-success">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider mb-2" style={{ color: 'var(--text-muted)' }}>Active Users</p>
              <p className="text-3xl font-bold text-emerald-400" style={{ fontFamily: 'var(--font-display)' }}>{activeUsers}</p>
              <p className="text-xs mt-2" style={{ color: 'var(--text-secondary)' }}>Authorized access</p>
            </div>
            <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: 'var(--bg-glass)' }}>
              <UserCheck className="w-5 h-5 text-emerald-400" />
            </div>
          </div>
        </div>

        <div className="stat-card stat-card-warning">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider mb-2" style={{ color: 'var(--text-muted)' }}>Inactive Users</p>
              <p className="text-3xl font-bold text-amber-400" style={{ fontFamily: 'var(--font-display)' }}>{inactiveUsers}</p>
              <p className="text-xs mt-2" style={{ color: 'var(--text-secondary)' }}>Access restricted</p>
            </div>
            <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: 'var(--bg-glass)' }}>
              <UserX className="w-5 h-5 text-amber-400" />
            </div>
          </div>
        </div>

        <div className="stat-card stat-card-primary">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider mb-2" style={{ color: 'var(--text-muted)' }}>Administrators</p>
              <p className="text-3xl font-bold text-cyan-400" style={{ fontFamily: 'var(--font-display)' }}>{totalAdmins}</p>
              <p className="text-xs mt-2" style={{ color: 'var(--text-secondary)' }}>Admin role users</p>
            </div>
            <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: 'var(--bg-glass)' }}>
              <Shield className="w-5 h-5 text-cyan-400" />
            </div>
          </div>
        </div>

        <div className="stat-card stat-card-success">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider mb-2" style={{ color: 'var(--text-muted)' }}>Recent Logins</p>
              <p className="text-3xl font-bold text-teal-400" style={{ fontFamily: 'var(--font-display)' }}>{recentLogins}</p>
              <p className="text-xs mt-2" style={{ color: 'var(--text-secondary)' }}>Past 24 hours</p>
            </div>
            <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: 'var(--bg-glass)' }}>
              <Activity className="w-5 h-5 text-teal-400" />
            </div>
          </div>
        </div>
      </div>

      {/* USER MANAGEMENT SECTION */}
      <div className="glass-card p-6 space-y-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b pb-4" style={{ borderColor: 'var(--border-color)' }}>
          <div>
            <h3 className="text-lg font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
              <UserCog className="w-5 h-5 text-indigo-400" /> User Management
            </h3>
            <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
              Search, filter, manage account roles, and activate or deactivate user profiles.
            </p>
          </div>

          {/* Filters & Controls */}
          <div className="flex flex-wrap items-center gap-3">
            {/* Search Input */}
            <div className="relative flex-1 sm:w-64">
              <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                id="user-search"
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search name or email..."
                className="input pl-9 text-xs py-2 w-full"
              />
            </div>

            {/* Role Filter */}
            <div className="flex items-center gap-1 bg-slate-900/60 p-1 rounded-xl border border-slate-700/60 text-xs">
              <Filter className="w-3.5 h-3.5 text-slate-400 ml-1.5" />
              <button
                onClick={() => setRoleFilter('all')}
                className={`px-2.5 py-1 rounded-lg transition-all ${roleFilter === 'all' ? 'bg-indigo-500 text-white font-medium' : 'text-slate-400 hover:text-white'}`}
              >
                All Roles
              </button>
              <button
                onClick={() => setRoleFilter('admin')}
                className={`px-2.5 py-1 rounded-lg transition-all ${roleFilter === 'admin' ? 'bg-indigo-500 text-white font-medium' : 'text-slate-400 hover:text-white'}`}
              >
                Admins
              </button>
              <button
                onClick={() => setRoleFilter('user')}
                className={`px-2.5 py-1 rounded-lg transition-all ${roleFilter === 'user' ? 'bg-indigo-500 text-white font-medium' : 'text-slate-400 hover:text-white'}`}
              >
                Users
              </button>
            </div>

            {/* Status Filter */}
            <div className="flex items-center gap-1 bg-slate-900/60 p-1 rounded-xl border border-slate-700/60 text-xs">
              <button
                onClick={() => setStatusFilter('all')}
                className={`px-2.5 py-1 rounded-lg transition-all ${statusFilter === 'all' ? 'bg-emerald-500 text-white font-medium' : 'text-slate-400 hover:text-white'}`}
              >
                All Status
              </button>
              <button
                onClick={() => setStatusFilter('active')}
                className={`px-2.5 py-1 rounded-lg transition-all ${statusFilter === 'active' ? 'bg-emerald-500 text-white font-medium' : 'text-slate-400 hover:text-white'}`}
              >
                Active
              </button>
              <button
                onClick={() => setStatusFilter('inactive')}
                className={`px-2.5 py-1 rounded-lg transition-all ${statusFilter === 'inactive' ? 'bg-emerald-500 text-white font-medium' : 'text-slate-400 hover:text-white'}`}
              >
                Inactive
              </button>
            </div>
          </div>
        </div>

        {/* Users Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b text-slate-400 font-semibold uppercase tracking-wider" style={{ borderColor: 'var(--border-color)' }}>
                <th className="py-3 px-4">User</th>
                <th className="py-3 px-4">Role</th>
                <th className="py-3 px-4">Account Status</th>
                <th className="py-3 px-4">Created Date</th>
                <th className="py-3 px-4">Last Login</th>
                <th className="py-3 px-4 text-center">Logins</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {loading ? (
                [...Array(4)].map((_, i) => (
                  <tr key={i}>
                    <td colSpan={7} className="py-4 px-4"><div className="skeleton h-10 w-full" /></td>
                  </tr>
                ))
              ) : filteredUsers.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-8 text-center text-slate-400">
                    No users matching search filters found.
                  </td>
                </tr>
              ) : (
                filteredUsers.map((u) => (
                  <tr key={u.userId} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-lg flex items-center justify-center font-bold text-white text-xs" style={{ background: u.role === 'admin' ? 'linear-gradient(135deg, #10b981, #059669)' : 'linear-gradient(135deg, #6366f1, #4f46e5)' }}>
                          {u.name.charAt(0).toUpperCase()}
                        </div>
                        <div>
                          <p className="font-semibold text-slate-200">{u.name}</p>
                          <p className="text-[11px] text-slate-400">{u.email}</p>
                        </div>
                      </div>
                    </td>
                    <td className="py-3 px-4">
                      <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-[11px] font-semibold ${
                        u.role === 'admin' ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30' : 'bg-slate-800 text-slate-300 border border-slate-700'
                      }`}>
                        {u.role === 'admin' ? <Shield className="w-3 h-3" /> : <Users className="w-3 h-3" />}
                        {u.role.toUpperCase()}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-[11px] font-semibold ${
                        u.accountStatus === 'active' ? 'bg-emerald-500/15 text-emerald-400' : 'bg-rose-500/15 text-rose-400'
                      }`}>
                        <span className={`w-1.5 h-1.5 rounded-full ${u.accountStatus === 'active' ? 'bg-emerald-400 animate-ping' : 'bg-rose-400'}`} />
                        {u.accountStatus.toUpperCase()}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-slate-400">
                      {u.createdAt ? new Date(u.createdAt as string).toLocaleDateString() : 'N/A'}
                    </td>
                    <td className="py-3 px-4 text-slate-400">
                      {u.lastLogin ? new Date(u.lastLogin as string).toLocaleString() : 'Never'}
                    </td>
                    <td className="py-3 px-4 text-center font-semibold text-slate-300">
                      {u.loginCount}
                    </td>
                    <td className="py-3 px-4 text-right">
                      <div className="flex items-center justify-end gap-1.5">
                        {/* View Modal Button */}
                        <button
                          onClick={() => { setSelectedUser(u); setViewUserModal(true); }}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors"
                          title="View User Details"
                        >
                          <Eye className="w-3.5 h-3.5" />
                        </button>

                        {/* Toggle Role Button */}
                        <button
                          onClick={() => setConfirmModal({
                            isOpen: true,
                            type: 'role',
                            user: u,
                            targetRole: u.role === 'admin' ? 'user' : 'admin'
                          })}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-indigo-600/30 text-indigo-400 transition-colors"
                          title="Change Role"
                        >
                          <Shield className="w-3.5 h-3.5" />
                        </button>

                        {/* Toggle Status Button */}
                        <button
                          onClick={() => setConfirmModal({
                            isOpen: true,
                            type: 'status',
                            user: u,
                            targetStatus: u.accountStatus === 'active' ? 'inactive' : 'active'
                          })}
                          className={`p-1.5 rounded-lg transition-colors ${
                            u.accountStatus === 'active'
                              ? 'bg-slate-800 hover:bg-amber-600/30 text-amber-400'
                              : 'bg-slate-800 hover:bg-emerald-600/30 text-emerald-400'
                          }`}
                          title={u.accountStatus === 'active' ? 'Deactivate User' : 'Activate User'}
                        >
                          {u.accountStatus === 'active' ? <UserX className="w-3.5 h-3.5" /> : <UserCheck className="w-3.5 h-3.5" />}
                        </button>

                        {/* Delete User Button */}
                        <button
                          onClick={() => setConfirmModal({
                            isOpen: true,
                            type: 'delete',
                            user: u
                          })}
                          className="p-1.5 rounded-lg bg-slate-800 hover:bg-rose-600/30 text-rose-400 transition-colors"
                          title="Delete User"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* RECENT ADMIN ACTIVITY LOG SECTION */}
      <div className="glass-card p-6 space-y-4">
        <div className="flex items-center justify-between border-b pb-4" style={{ borderColor: 'var(--border-color)' }}>
          <div>
            <h3 className="text-lg font-bold flex items-center gap-2" style={{ fontFamily: 'var(--font-display)' }}>
              <Activity className="w-5 h-5 text-emerald-400" /> Recent Admin Activity Logs
            </h3>
            <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
              Server-timestamped admin operation records stored in Firestore <code className="text-emerald-400">adminActivity</code> collection.
            </p>
          </div>
          <span className="badge badge-success text-xs">Live Sync</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b text-slate-400 font-semibold uppercase tracking-wider" style={{ borderColor: 'var(--border-color)' }}>
                <th className="py-3 px-4">Admin Name</th>
                <th className="py-3 px-4">Email</th>
                <th className="py-3 px-4">Action</th>
                <th className="py-3 px-4">Page</th>
                <th className="py-3 px-4">Date / Time</th>
                <th className="py-3 px-4 text-right">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {activities.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-6 text-center text-slate-400">No activity logs recorded yet.</td>
                </tr>
              ) : (
                activities.slice(0, 10).map((act, i) => (
                  <tr key={act.id || i} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-3 px-4 font-semibold text-slate-200">{act.adminName}</td>
                    <td className="py-3 px-4 text-slate-400">{act.adminEmail}</td>
                    <td className="py-3 px-4">
                      <span className={`inline-block px-2 py-0.5 rounded text-[10px] font-bold ${
                        act.action === 'LOGIN' ? 'bg-emerald-500/20 text-emerald-400' :
                        act.action === 'LOGOUT' ? 'bg-slate-700 text-slate-300' :
                        act.action === 'DELETE_USER' ? 'bg-rose-500/20 text-rose-400' :
                        'bg-indigo-500/20 text-indigo-300'
                      }`}>
                        {act.action}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-slate-400 font-mono text-[11px]">{act.page}</td>
                    <td className="py-3 px-4 text-slate-400">
                      {act.timestamp ? new Date(act.timestamp as string).toLocaleString() : 'N/A'}
                    </td>
                    <td className="py-3 px-4 text-right font-semibold text-emerald-400 uppercase">
                      {act.status}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* VIEW USER MODAL */}
      <AnimatePresence>
        {viewUserModal && selectedUser && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm">
            <motion.div initial={{ scale: 0.95, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.95, opacity: 0 }} className="glass-card max-w-md w-full p-6 space-y-4">
              <div className="flex items-center justify-between border-b pb-3" style={{ borderColor: 'var(--border-color)' }}>
                <h3 className="font-bold text-lg flex items-center gap-2">
                  <Users className="w-5 h-5 text-indigo-400" /> User Details
                </h3>
                <button onClick={() => setViewUserModal(false)} className="p-1 rounded-lg text-slate-400 hover:text-white">
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-3 text-xs">
                <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-700/50">
                  <p className="text-slate-400">Full Name</p>
                  <p className="text-sm font-semibold text-slate-100">{selectedUser.name}</p>
                </div>

                <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-700/50">
                  <p className="text-slate-400">Email Address</p>
                  <p className="text-sm font-semibold text-slate-100">{selectedUser.email}</p>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-700/50">
                    <p className="text-slate-400">Role</p>
                    <span className="font-bold text-emerald-400 uppercase">{selectedUser.role}</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-700/50">
                    <p className="text-slate-400">Account Status</p>
                    <span className={`font-bold uppercase ${selectedUser.accountStatus === 'active' ? 'text-emerald-400' : 'text-rose-400'}`}>
                      {selectedUser.accountStatus}
                    </span>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-700/50">
                    <p className="text-slate-400">Created Date</p>
                    <p className="font-semibold text-slate-200">{selectedUser.createdAt ? new Date(selectedUser.createdAt as string).toLocaleDateString() : 'N/A'}</p>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-700/50">
                    <p className="text-slate-400">Login Count</p>
                    <p className="font-semibold text-slate-200">{selectedUser.loginCount} Logins</p>
                  </div>
                </div>
              </div>

              <button onClick={() => setViewUserModal(false)} className="btn btn-secondary w-full">
                Close
              </button>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      {/* CONFIRMATION DIALOG MODAL */}
      <AnimatePresence>
        {confirmModal.isOpen && confirmModal.user && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm">
            <motion.div initial={{ scale: 0.95, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.95, opacity: 0 }} className="glass-card max-w-sm w-full p-6 space-y-4 text-center">
              <div className="w-12 h-12 rounded-2xl mx-auto flex items-center justify-center bg-amber-500/10 text-amber-400 border border-amber-500/30">
                <Shield className="w-6 h-6" />
              </div>
              <div>
                <h3 className="font-bold text-lg">Confirm Action</h3>
                <p className="text-xs text-slate-300 mt-2">
                  {confirmModal.type === 'role' && `Are you sure you want to change ${confirmModal.user.name}'s role to ${confirmModal.targetRole?.toUpperCase()}?`}
                  {confirmModal.type === 'status' && `Are you sure you want to set ${confirmModal.user.name}'s status to ${confirmModal.targetStatus?.toUpperCase()}?`}
                  {confirmModal.type === 'delete' && `Are you sure you want to delete ${confirmModal.user.name}'s account? This action cannot be undone.`}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3 pt-2">
                <button
                  onClick={() => setConfirmModal({ isOpen: false, type: 'role', user: null })}
                  disabled={processing}
                  className="btn btn-secondary"
                >
                  Cancel
                </button>
                <button
                  onClick={handleConfirmAction}
                  disabled={processing}
                  className={`btn ${confirmModal.type === 'delete' ? 'bg-rose-600 hover:bg-rose-700 text-white' : 'btn-primary'}`}
                >
                  {processing ? 'Processing...' : 'Confirm'}
                </button>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
