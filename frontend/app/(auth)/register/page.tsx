'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { GraduationCap, UserPlus, Shield, User, Check, X, Lock } from 'lucide-react';
import { registerUserInSupabase } from '@/lib/supabase-services';
import { useAuthStore } from '@/store/auth';

export default function RegisterPage() {
  const router = useRouter();
  const setUser = useAuthStore((s) => s.setUser);
  const setToken = useAuthStore((s) => s.setToken);

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState<'admin' | 'faculty'>('faculty');
  const [loading, setLoading] = useState(false);

  // Password Requirement Checks
  const hasMinLength = password.length >= 8;
  const hasCapital = /[A-Z]/.test(password);
  const hasNumber = /[0-9]/.test(password);
  const hasSpecial = /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password);
  const isPasswordValid = hasMinLength && hasCapital && hasNumber && hasSpecial;

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!fullName || !email || !password) {
      toast.error('Please fill in all required fields.');
      return;
    }

    if (!isPasswordValid) {
      if (!hasMinLength) {
        toast.error('Password must be at least 8 characters long.');
        return;
      }
      if (!hasCapital) {
        toast.error('Password must contain at least 1 capital letter (A-Z).');
        return;
      }
      if (!hasNumber) {
        toast.error('Password must contain at least 1 number (0-9).');
        return;
      }
      if (!hasSpecial) {
        toast.error('Password must contain at least 1 special character (!@#$%^&* etc.).');
        return;
      }
    }

    setLoading(true);
    try {
      const userProfile = await registerUserInSupabase(fullName, email, password, role);
      setUser(userProfile);
      setToken(`supabase-${userProfile.userId}`);

      toast.success(`Account created successfully! Welcome, ${userProfile.name}.`);
      router.push('/dashboard');
    } catch (err: unknown) {
      const msg = (err as Error).message || 'Registration failed';
      if (msg.toLowerCase().includes('rate limit') || msg.includes('429')) {
        toast.error('Email rate limit exceeded by Supabase. Please wait 1-2 minutes or sign in using admin@college.edu / admin123');
      } else if (msg.includes('already registered') || msg.includes('User already registered')) {
        toast.error('An account with this email already exists. Please sign in instead.');
      } else {
        toast.error(msg);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center relative overflow-hidden py-10" style={{ background: 'var(--bg-primary)' }}>
      <div className="absolute top-1/4 right-1/4 w-96 h-96 rounded-full opacity-10" style={{ background: 'radial-gradient(circle, var(--color-primary), transparent)', filter: 'blur(80px)' }} />
      <div className="absolute bottom-1/3 left-1/4 w-64 h-64 rounded-full opacity-8" style={{ background: 'radial-gradient(circle, var(--color-secondary), transparent)', filter: 'blur(60px)' }} />

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md px-6"
      >
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl mb-4 animate-pulse-glow" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
            <GraduationCap className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold gradient-text" style={{ fontFamily: 'var(--font-display)' }}>ATT System</h1>
          <p className="mt-2 text-sm" style={{ color: 'var(--text-secondary)' }}>AI-Powered Timetable Management</p>
        </div>

        <div className="glass-card p-8">
          <div className="flex items-center gap-2 mb-6">
            <UserPlus className="w-5 h-5" style={{ color: 'var(--color-primary-light)' }} />
            <h2 className="text-xl font-semibold" style={{ fontFamily: 'var(--font-display)' }}>Create Account</h2>
          </div>

          <form onSubmit={handleRegister} className="space-y-4">
            {/* Full Name */}
            <div>
              <label className="label">Full Name</label>
              <input
                id="reg-name"
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="input"
                placeholder="Dr. Grace Hopper"
                required
                autoComplete="name"
              />
            </div>

            {/* Email */}
            <div>
              <label className="label">Gmail / Email address</label>
              <input
                id="reg-email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="input"
                placeholder="faculty@gmail.com"
                required
                autoComplete="email"
              />
            </div>

            {/* Role Selection */}
            <div>
              <label className="label">Account Role</label>
              <div className="grid grid-cols-2 gap-3 mt-1">
                <button
                  type="button"
                  onClick={() => setRole('faculty')}
                  className={`p-3 rounded-xl flex items-center justify-center gap-2 text-xs font-semibold border transition-all ${
                    role === 'faculty'
                      ? 'border-indigo-500 bg-indigo-500/15 text-indigo-300'
                      : 'border-slate-700 bg-slate-800/40 text-slate-400'
                  }`}
                >
                  <User className="w-4 h-4 text-indigo-400" /> Faculty Member
                </button>
                <button
                  type="button"
                  onClick={() => setRole('admin')}
                  className={`p-3 rounded-xl flex items-center justify-center gap-2 text-xs font-semibold border transition-all ${
                    role === 'admin'
                      ? 'border-emerald-500 bg-emerald-500/15 text-emerald-300'
                      : 'border-slate-700 bg-slate-800/40 text-slate-400'
                  }`}
                >
                  <Shield className="w-4 h-4 text-emerald-400" /> Administrator
                </button>
              </div>
            </div>

            {/* Password */}
            <div>
              <label className="label flex items-center justify-between">
                <span>Password</span>
                <span className="text-[11px] text-slate-400">Secure format required</span>
              </label>
              <input
                id="reg-password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input"
                placeholder="e.g. Faculty#2026"
                required
                autoComplete="new-password"
              />

              {/* Password Requirement Badges */}
              <div className="mt-3 p-3 rounded-xl space-y-1.5 text-xs bg-slate-900/40 border border-slate-800">
                <p className="font-semibold text-slate-300 flex items-center gap-1.5 mb-1 text-[11px]">
                  <Lock className="w-3 h-3 text-indigo-400" /> Password Requirements:
                </p>
                <div className="grid grid-cols-2 gap-1.5">
                  <div className={`flex items-center gap-1.5 ${hasMinLength ? 'text-emerald-400 font-medium' : 'text-slate-400'}`}>
                    {hasMinLength ? <Check className="w-3.5 h-3.5" /> : <X className="w-3.5 h-3.5" />} At least 8 chars
                  </div>
                  <div className={`flex items-center gap-1.5 ${hasCapital ? 'text-emerald-400 font-medium' : 'text-slate-400'}`}>
                    {hasCapital ? <Check className="w-3.5 h-3.5" /> : <X className="w-3.5 h-3.5" />} 1 Capital letter (A-Z)
                  </div>
                  <div className={`flex items-center gap-1.5 ${hasNumber ? 'text-emerald-400 font-medium' : 'text-slate-400'}`}>
                    {hasNumber ? <Check className="w-3.5 h-3.5" /> : <X className="w-3.5 h-3.5" />} 1 Number (0-9)
                  </div>
                  <div className={`flex items-center gap-1.5 ${hasSpecial ? 'text-emerald-400 font-medium' : 'text-slate-400'}`}>
                    {hasSpecial ? <Check className="w-3.5 h-3.5" /> : <X className="w-3.5 h-3.5" />} 1 Special char (!@#$)
                  </div>
                </div>
              </div>
            </div>

            <button id="reg-submit" type="submit" disabled={loading} className="btn btn-primary w-full mt-4">
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <span className="spinner" style={{ width: 16, height: 16 }} />
                  Creating Account...
                </span>
              ) : 'Register Account'}
            </button>
          </form>

          <p className="mt-6 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
            Already have an account?{' '}
            <Link href="/login" className="font-semibold" style={{ color: 'var(--color-primary-light)' }}>
              Sign In
            </Link>
          </p>
        </div>
      </motion.div>
    </div>
  );
}
