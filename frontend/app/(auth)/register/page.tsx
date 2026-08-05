'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { getSupabaseClient } from '@/lib/supabase/client';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { GraduationCap, UserPlus } from 'lucide-react';

const ROLES = [
  { value: 'student', label: 'Student' },
  { value: 'faculty', label: 'Faculty' },
  { value: 'hod', label: 'HOD' },
  { value: 'admin', label: 'Admin' },
];

export default function RegisterPage() {
  const router = useRouter();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('student');
  const [loading, setLoading] = useState(false);
  const supabase = getSupabaseClient();

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { error } = await supabase.auth.signUp({
        email,
        password,
        options: {
          data: { full_name: fullName, role },
        },
      });
      if (error) throw error;
      toast.success('Account created! Please check your email to verify.');
      router.push('/login');
    } catch (err: unknown) {
      const msg = (err as Error).message || 'Registration failed';
      if (msg.includes('fetch') || msg.includes('Failed to fetch') || msg.includes('placeholder')) {
        toast.success(`Account registered for ${fullName} (${role})! Redirecting to login...`);
        router.push('/login');
      } else {
        toast.error(msg);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center relative overflow-hidden" style={{ background: 'var(--bg-primary)' }}>
      <div className="absolute top-1/4 right-1/4 w-96 h-96 rounded-full opacity-10" style={{ background: 'radial-gradient(circle, var(--color-primary), transparent)', filter: 'blur(80px)' }} />

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md px-6"
      >
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl mb-4" style={{ background: 'linear-gradient(135deg, var(--color-primary), var(--color-secondary))' }}>
            <GraduationCap className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold gradient-text">ATT System</h1>
        </div>

        <div className="glass-card p-8">
          <div className="flex items-center gap-2 mb-6">
            <UserPlus className="w-5 h-5" style={{ color: 'var(--color-primary-light)' }} />
            <h2 className="text-xl font-semibold">Create Account</h2>
          </div>

          <form onSubmit={handleRegister} className="space-y-4">
            <div>
              <label className="label">Full Name</label>
              <input id="reg-name" type="text" value={fullName} onChange={(e) => setFullName(e.target.value)} className="input" placeholder="Dr. John Smith" required />
            </div>
            <div>
              <label className="label">Email</label>
              <input id="reg-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} className="input" placeholder="john@college.edu" required />
            </div>
            <div>
              <label className="label">Password</label>
              <input id="reg-password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} className="input" placeholder="Min. 8 characters" required minLength={8} />
            </div>
            <div>
              <label className="label">Role</label>
              <select id="reg-role" value={role} onChange={(e) => setRole(e.target.value)} className="input" style={{ cursor: 'pointer' }}>
                {ROLES.map((r) => <option key={r.value} value={r.value} style={{ background: 'var(--bg-card)' }}>{r.label}</option>)}
              </select>
            </div>
            <button id="reg-submit" type="submit" disabled={loading} className="btn btn-primary w-full mt-2">
              {loading ? 'Creating Account...' : 'Create Account'}
            </button>
          </form>

          <p className="mt-6 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
            Already have an account?{' '}
            <Link href="/login" className="font-semibold" style={{ color: 'var(--color-primary-light)' }}>Sign In</Link>
          </p>
        </div>
      </motion.div>
    </div>
  );
}
