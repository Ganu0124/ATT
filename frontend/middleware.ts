import { createServerClient } from '@supabase/ssr';
import { NextResponse, type NextRequest } from 'next/server';

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Check if browser has any auth cookies/tokens set (sub-millisecond check)
  const allCookies = request.cookies.getAll();
  const hasAuthCookie = allCookies.some(
    (c) => c.name.includes('auth') || c.name.includes('sb-') || c.name.includes('token')
  );

  const isAuthPage =
    pathname.startsWith('/login') ||
    pathname.startsWith('/register') ||
    pathname.startsWith('/reset-password');

  const isDashboard = pathname.startsWith('/dashboard');

  let supabaseResponse = NextResponse.next({ request });

  // If user has auth cookie and is accessing dashboard, pass through immediately (ultra fast)
  if (hasAuthCookie && isDashboard) {
    return supabaseResponse;
  }

  // If user has auth cookie and is on login page, redirect to dashboard
  if (hasAuthCookie && isAuthPage) {
    return NextResponse.redirect(new URL('/dashboard', request.url));
  }

  try {
    const supabase = createServerClient(
      process.env.NEXT_PUBLIC_SUPABASE_URL || '',
      process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || '',
      {
        cookies: {
          getAll() {
            return request.cookies.getAll();
          },
          setAll(cookiesToSet) {
            cookiesToSet.forEach(({ name, value }) =>
              request.cookies.set(name, value)
            );
            supabaseResponse = NextResponse.next({ request });
            cookiesToSet.forEach(({ name, value, options }) =>
              supabaseResponse.cookies.set(name, value, options)
            );
          },
        },
      }
    );

    // Fast-timeout session check (max 800ms) to prevent 25s hangs when offline
    const userPromise = supabase.auth.getUser();
    const timeoutPromise = new Promise<{ data: { user: null } }>((resolve) =>
      setTimeout(() => resolve({ data: { user: null } }), 800)
    );

    const { data: { user } } = await Promise.race([userPromise, timeoutPromise]);

    if (isAuthPage && user) {
      return NextResponse.redirect(new URL('/dashboard', request.url));
    }

    if (isDashboard && !user && !hasAuthCookie) {
      const loginUrl = new URL('/login', request.url);
      loginUrl.searchParams.set('redirectTo', pathname);
      return NextResponse.redirect(loginUrl);
    }
  } catch {
    // If Supabase network is unreachable, fallback to cookie state
    if (isDashboard && !hasAuthCookie) {
      const loginUrl = new URL('/login', request.url);
      loginUrl.searchParams.set('redirectTo', pathname);
      return NextResponse.redirect(loginUrl);
    }
  }

  return supabaseResponse;
}

export const config = {
  matcher: [
    '/((?!_next/static|_next/image|favicon.ico|api/|.*\\.(?:svg|png|jpg|jpeg|gif|webp)$).*)',
  ],
};
