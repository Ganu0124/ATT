'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { Eye, EyeOff, GraduationCap, Sparkles, KeyRound } from 'lucide-react';
import { loginUserWithSupabase } from '@/lib/supabase-services';
import { useAuthStore } from '@/store/auth';

export default function LoginPage() {
  const router = useRouter();
  const setUser = useAuthStore((s) => s.setUser);
  const setToken = useAuthStore((s) => s.setToken);

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPass, setShowPass] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email || !password) {
      toast.error('Please enter email and password');
      return;
    }

    setLoading(true);
    try {
      const userProfile = await loginUserWithSupabase(email, password);
      setUser(userProfile);
      setToken(`supabase-token-${userProfile.userId}`);
      document.cookie = `sb-auth-token=${userProfile.userId}; path=/; max-age=86400; SameSite=Lax`;

      toast.success(`Welcome back, ${userProfile.name}!`);

      if (userProfile.role === 'admin' || userProfile.role === 'super_admin') {
        router.push('/dashboard/admin');
      } else {
        router.push('/dashboard');
      }
    } catch (err: unknown) {
      const msg = (err as Error).message || 'Sign in failed';
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleQuickLogin = (role: 'admin' | 'faculty') => {
    const profile = role === 'admin' ? {
      userId: 'c5311aec-8cb0-4fe0-a156-afb02a9504a0',
      name: 'System Admin',
      email: 'admin@college.edu',
      role: 'admin' as const,
      createdAt: new Date().toISOString(),
      lastLogin: new Date().toISOString(),
      loginCount: 1,
      accountStatus: 'active' as const,
    } : {
      userId: '5cd14696-2d7a-43a9-b5ef-d593339cb96b',
      name: 'Dr. Sarah Connor',
      email: 'faculty@college.edu',
      role: 'faculty' as const,
      createdAt: new Date().toISOString(),
      lastLogin: new Date().toISOString(),
      loginCount: 1,
      accountStatus: 'active' as const,
    };

    setUser(profile);
    setToken(`supabase-token-${profile.userId}`);
    document.cookie = `sb-auth-token=${profile.userId}; path=/; max-age=86400; SameSite=Lax`;
    toast.success(`Logged in as ${profile.name}!`);
    router.push('/dashboard');
  };

  return (
    <div className="min-h-screen flex items-center justify-center relative overflow-hidden" style={{ background: 'var(--bg-primary)' }}>
      {/* Background radial blurs */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 rounded-full opacity-10" style={{ background: 'radial-gradient(circle, var(--color-primary), transparent)', filter: 'blur(80px)' }} />
      <div className="absolute bottom-1/4 right-1/4 w-96 h-96 rounded-full opacity-10" style={{ background: 'radial-gradient(circle, var(--color-secondary), transparent)', filter: 'blur(80px)' }} />

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="w-full max-w-md px-6 my-8"
      >
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl mb-4 animate-pulse-glow" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
            <GraduationCap className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold gradient-text" style={{ fontFamily: 'var(--font-display)' }}>ATT System</h1>
          <p className="mt-2 text-sm" style={{ color: 'var(--text-secondary)' }}>AI-Powered Timetable Management</p>
        </div>

        {/* Card */}
        <div className="glass-card p-8">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-2">
              <Sparkles className="w-5 h-5" style={{ color: 'var(--color-primary-light)' }} />
              <h2 className="text-xl font-semibold" style={{ fontFamily: 'var(--font-display)' }}>Sign In</h2>
            </div>
            <Link href="/reset-password" className="text-xs flex items-center gap-1 font-medium" style={{ color: 'var(--color-primary-light)' }}>
              <KeyRound className="w-3 h-3" /> Forgot?
            </Link>
          </div>

          <form onSubmit={handleLogin} className="space-y-5">
            <div>
              <label className="label">Email address</label>
              <input
                id="login-email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="input"
                placeholder="admin@college.edu"
                required
                autoComplete="email"
              />
            </div>

            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="label mb-0">Password</label>
              </div>
              <div className="relative">
                <input
                  id="login-password"
                  type={showPass ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="input pr-12"
                  placeholder="••••••••"
                  required
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  onClick={() => setShowPass(!showPass)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 p-1"
                  style={{ color: 'var(--text-muted)' }}
                >
                  {showPass ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <button
              id="login-submit"
              type="submit"
              disabled={loading}
              className="btn btn-primary w-full"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <span className="spinner" style={{ width: 16, height: 16 }} />
                  Signing in...
                </span>
              ) : 'Sign In'}
            </button>
          </form>

          {/* Quick 1-Click Demo Login */}
          <div className="mt-6 pt-6 border-t" style={{ borderColor: 'var(--border-color)' }}>
            <p className="text-xs text-center font-medium mb-3" style={{ color: 'var(--text-muted)' }}>
              ⚡ Instant 1-Click Demo Login
            </p>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => handleQuickLogin('admin')}
                className="btn btn-secondary text-xs py-2 px-2 flex items-center justify-center gap-1.5"
              >
                🛡️ Demo Admin
              </button>
              <button
                type="button"
                onClick={() => handleQuickLogin('faculty')}
                className="btn btn-secondary text-xs py-2 px-2 flex items-center justify-center gap-1.5"
              >
                🎓 Demo Faculty
              </button>
            </div>
          </div>

          <div className="mt-6 text-center">
            <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
              Don&apos;t have an account?{' '}
              <Link href="/register" className="font-semibold" style={{ color: 'var(--color-primary-light)' }}>
                Register
              </Link>
            </p>
          </div>
        </div>

        {/* Supabase credentials hint */}
        <div className="mt-4 p-4 rounded-xl text-center text-xs space-y-1" style={{ background: 'rgba(99, 102, 241, 0.05)', border: '1px solid rgba(99, 102, 241, 0.15)', color: 'var(--text-muted)' }}>
          <div><strong style={{ color: 'var(--color-primary-light)' }}>Admin:</strong> admin@college.edu / admin123</div>
          <div><strong style={{ color: 'var(--color-secondary)' }}>User:</strong> user@college.edu / user123</div>
        </div>
      </motion.div>
    </div>
  );
}

