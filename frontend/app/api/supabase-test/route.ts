import { NextResponse } from 'next/server';
import { createServerSupabaseClient } from '@/lib/supabase/server';

export async function GET() {
  try {
    const supabase = await createServerSupabaseClient();
    const { data: { session }, error: sessionError } = await supabase.auth.getSession();

    if (sessionError) {
      return NextResponse.json({
        status: 'error',
        message: sessionError.message,
      }, { status: 500 });
    }

    return NextResponse.json({
      status: 'connected',
      message: 'Supabase Server Client successfully initialized and connected',
      projectUrl: process.env.NEXT_PUBLIC_SUPABASE_URL,
      hasSession: !!session,
      timestamp: new Date().toISOString(),
    });
  } catch (error: unknown) {
    return NextResponse.json({
      status: 'error',
      message: (error as Error).message || 'Internal Server Error',
    }, { status: 500 });
  }
}
