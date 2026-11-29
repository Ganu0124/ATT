import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { UserProfile } from '@/lib/supabase-services';
import type { UserRole } from '@/types';

export type AuthUser = UserProfile;

interface AuthState {
  user: AuthUser | null;
  token: string | null;
  isLoading: boolean;
  setUser: (user: AuthUser | null) => void;
  setRole: (role: UserRole) => void;
  setToken: (token: string | null) => void;
  setLoading: (v: boolean) => void;
  logout: () => void;
  isAuthenticated: () => boolean;
  isAdmin: () => boolean;
  isSuperAdmin: () => boolean;
  isHOD: () => boolean;
  isFaculty: () => boolean;
  isStudent: () => boolean;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      isLoading: false,
      setUser: (user) => set({ user }),
      setRole: (role: UserRole) => {
        const current = get().user;
        if (current) {
          set({ user: { ...current, role } });
        } else {
          set({
            user: {
              userId: 'c5311aec-8cb0-4fe0-a156-afb02a9504a0',
              name: 'Preview User',
              email: 'user@college.edu',
              role,
              createdAt: null,
              lastLogin: null,
              loginCount: 1,
              accountStatus: 'active',
            },
          });
        }
      },
      setToken: (token) => set({ token }),
      setLoading: (isLoading) => set({ isLoading }),
      logout: () => set({ user: null, token: null }),
      isAuthenticated: () => !!get().user,
      isAdmin: () => {
        const role = get().user?.role;
        return role === 'admin' || role === 'super_admin';
      },
      isSuperAdmin: () => get().user?.role === 'super_admin',
      isHOD: () => get().user?.role === 'hod',
      isFaculty: () => get().user?.role === 'faculty',
      isStudent: () => get().user?.role === 'student',
    }),
    {
      name: 'att-auth',
      partialize: (s) => ({ user: s.user, token: s.token }),
      onRehydrateStorage: () => (state) => {
        if (state) state.setLoading(false);
      },
    }
  )
);
