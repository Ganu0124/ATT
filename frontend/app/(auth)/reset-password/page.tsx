'use client';

import { useState } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { GraduationCap, KeyRound, ArrowLeft } from 'lucide-react';
import { sendPasswordReset } from '@/lib/supabase-services';

export default function ResetPasswordPage() {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);

  const handleReset = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email) {
      toast.error('Please enter your email address');
      return;
    }
    setLoading(true);
    try {
      await sendPasswordReset(email);
      setSent(true);
      toast.success('Password reset link sent to your email!');
    } catch (err: unknown) {
      toast.error((err as Error).message || 'Failed to send password reset email');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center relative overflow-hidden" style={{ background: 'var(--bg-primary)' }}>
      <div className="absolute top-1/4 left-1/4 w-96 h-96 rounded-full opacity-10" style={{ background: 'radial-gradient(circle, var(--color-primary), transparent)', filter: 'blur(80px)' }} />
      <div className="absolute bottom-1/4 right-1/4 w-96 h-96 rounded-full opacity-10" style={{ background: 'radial-gradient(circle, var(--color-secondary), transparent)', filter: 'blur(80px)' }} />

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="w-full max-w-md px-6"
      >
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl mb-4 animate-pulse-glow" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
            <GraduationCap className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold gradient-text" style={{ fontFamily: 'var(--font-display)' }}>ATT System</h1>
          <p className="mt-2 text-sm" style={{ color: 'var(--text-secondary)' }}>Reset Your Account Password</p>
        </div>

        <div className="glass-card p-8">
          <div className="flex items-center gap-2 mb-6">
            <KeyRound className="w-5 h-5" style={{ color: 'var(--color-primary-light)' }} />
            <h2 className="text-xl font-semibold" style={{ fontFamily: 'var(--font-display)' }}>Forgot Password</h2>
          </div>

          {sent ? (
            <div className="text-center space-y-4">
              <div className="p-4 rounded-xl" style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.2)', color: '#10b981' }}>
                Password reset instructions have been sent to <strong>{email}</strong>.
              </div>
              <Link href="/login" className="btn btn-primary w-full inline-flex items-center justify-center gap-2">
                <ArrowLeft className="w-4 h-4" /> Back to Login
              </Link>
            </div>
          ) : (
            <form onSubmit={handleReset} className="space-y-5">
              <div>
                <label className="label">Registered Email Address</label>
                <input
                  id="reset-email"
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="input"
                  placeholder="admin@college.edu"
                  required
                  autoComplete="email"
                />
              </div>

              <button
                id="reset-submit"
                type="submit"
                disabled={loading}
                className="btn btn-primary w-full"
              >
                {loading ? (
                  <span className="flex items-center gap-2">
                    <span className="spinner" style={{ width: 16, height: 16 }} />
                    Sending Reset Email...
                  </span>
                ) : 'Send Reset Link'}
              </button>
            </form>
          )}

          <div className="mt-6 text-center">
            <Link href="/login" className="text-sm font-semibold inline-flex items-center gap-1" style={{ color: 'var(--color-primary-light)' }}>
              <ArrowLeft className="w-3.5 h-3.5" /> Back to Sign In
            </Link>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
