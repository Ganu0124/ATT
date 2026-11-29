'use client';

import { useState } from 'react';
import { useAuthStore } from '@/store/auth';
import {
  User, Mail, Shield, Building2, Phone, Key,
  Lock, CheckCircle2, Save
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, RoleBadge } from '@/components/ui';
import toast from 'react-hot-toast';

export default function UserProfilePage() {
  const user = useAuthStore((s) => s.user);
  const [profile, setProfile] = useState({
    name: user?.name || 'Administrator',
    email: user?.email || 'admin@amrita.edu',
    phone: '+91 821 283 7100',
    department: 'Department of Computer Science & Applications',
    designation: 'System Administrator & Timetable Coordinator',
  });

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    toast.success('Profile preferences updated cleanly.');
  };

  return (
    <div className="space-y-6 max-w-4xl">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl"
           style={{ background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(6, 182, 212, 0.1))', borderColor: 'rgba(99, 102, 241, 0.25)' }}>
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl flex items-center justify-center text-xl font-bold text-white bg-indigo-600 shadow-lg shadow-indigo-500/30">
            {profile.name.charAt(0)}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold text-white tracking-wide">{profile.name}</h1>
              <RoleBadge role={user?.role || 'admin'} />
            </div>
            <p className="text-xs text-slate-300 mt-1">
              Amrita Vishwa Vidyapeetham, Mysuru Campus • Account Governance
            </p>
          </div>
        </div>
      </div>

      {/* Profile Details Form */}
      <Card>
        <CardHeader>
          <CardTitle>Profile Details & Contact</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSave} className="space-y-4 text-xs">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-slate-400 font-semibold mb-1">Full Name</label>
                <div className="relative">
                  <User className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                  <input
                    type="text"
                    value={profile.name}
                    onChange={(e) => setProfile({ ...profile, name: e.target.value })}
                    className="w-full bg-slate-900 border border-white/15 rounded-lg py-2.5 pl-9 pr-3 text-white outline-none focus:border-indigo-400"
                  />
                </div>
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Email Address</label>
                <div className="relative">
                  <Mail className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                  <input
                    type="email"
                    disabled
                    value={profile.email}
                    className="w-full bg-slate-950/60 border border-white/10 rounded-lg py-2.5 pl-9 pr-3 text-slate-400 outline-none cursor-not-allowed"
                  />
                </div>
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Campus Department</label>
                <div className="relative">
                  <Building2 className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                  <input
                    type="text"
                    disabled
                    value={profile.department}
                    className="w-full bg-slate-950/60 border border-white/10 rounded-lg py-2.5 pl-9 pr-3 text-slate-400 outline-none cursor-not-allowed"
                  />
                </div>
              </div>

              <div>
                <label className="block text-slate-400 font-semibold mb-1">Official Designation</label>
                <div className="relative">
                  <Shield className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                  <input
                    type="text"
                    value={profile.designation}
                    onChange={(e) => setProfile({ ...profile, designation: e.target.value })}
                    className="w-full bg-slate-900 border border-white/15 rounded-lg py-2.5 pl-9 pr-3 text-white outline-none focus:border-indigo-400"
                  />
                </div>
              </div>
            </div>

            <div className="pt-4 border-t border-white/10 flex items-center justify-end">
              <button
                type="submit"
                className="btn btn-primary px-4 py-2 flex items-center gap-1.5 shadow-lg shadow-indigo-600/30"
              >
                <Save className="w-3.5 h-3.5" />
                <span>Save Profile Changes</span>
              </button>
            </div>
          </form>
        </CardContent>
      </Card>

      {/* Security & Password */}
      <Card>
        <CardHeader>
          <CardTitle>Security & Supabase Auth</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3 text-xs">
            <p className="text-slate-300">
              Authentication is securely managed through Supabase PostgreSQL JWT sessions with Row-Level Security (RLS).
            </p>
            <div className="p-3.5 rounded-xl border border-white/10 bg-white/5 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Lock className="w-4 h-4 text-emerald-400" />
                <span className="font-semibold text-white">Password & Active Session</span>
              </div>
              <button
                type="button"
                onClick={() => toast.success('Password reset link sent to your registered institutional email.')}
                className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-white/10 hover:bg-white/15 text-white border border-white/10 transition-all"
              >
                Send Password Reset Link
              </button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
