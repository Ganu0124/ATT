'use client';

import { useEffect, useRef } from 'react';
import { getSupabaseClient } from '@/lib/supabase/client';

type RealtimeEvent = 'INSERT' | 'UPDATE' | 'DELETE' | '*';

/**
 * Hook to subscribe to Supabase Realtime changes on a table.
 * Calls `callback` whenever a change event occurs.
 */
export function useRealtime(
  table: string,
  callback: (payload: unknown) => void,
  event: RealtimeEvent = '*'
) {
  const callbackRef = useRef(callback);

  useEffect(() => {
    callbackRef.current = callback;
  }, [callback]);

  useEffect(() => {
    const supabase = getSupabaseClient();
    const channel = supabase.channel(`realtime:${table}`);

    channel
      .on(
        'postgres_changes' as never,
        { event: event as string, schema: 'public', table } as never,
        (payload: unknown) => {
          callbackRef.current(payload);
        }
      )
      .subscribe();

    return () => {
      supabase.removeChannel(channel);
    };
  }, [table, event]);
}
