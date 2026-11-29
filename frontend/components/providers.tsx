'use client';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useEffect } from 'react';
import { useThemeStore } from '@/store/theme';
import { useAuthStore } from '@/store/auth';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      /**
       * Performance tuning for large dataset:
       * staleTime 5 min — most entities (departments, rooms, faculty) change
       *   rarely; avoid redundant network hits on every navigation.
       * gcTime 10 min — keep cached responses in memory across page transitions.
       * refetchOnWindowFocus false — prevents burst fetches when tab regains focus.
       * retry with exponential back-off — avoid hammering Supabase on transient errors.
       */
      staleTime: 5 * 60 * 1000,       // 5 minutes
      gcTime: 10 * 60 * 1000,         // 10 minutes (formerly cacheTime)
      retry: 2,
      retryDelay: (attempt) => Math.min(1000 * 2 ** attempt, 10_000),
      refetchOnWindowFocus: false,
      refetchOnReconnect: 'always',   // sync after offline gap
    },
  },
});

export function Providers({ children }: { children: React.ReactNode }) {
  const theme = useThemeStore((s) => s.theme);

  useEffect(() => {
    document.documentElement.className = theme;
    useAuthStore.getState().setLoading(false);
  }, [theme]);

  return (
    <QueryClientProvider client={queryClient}>
      <div className={theme}>
        {children}
      </div>
    </QueryClientProvider>
  );
}
