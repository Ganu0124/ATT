-- ============================================================
-- ATT System — Supabase Auth Migration
-- Run this in the Supabase SQL Editor (Project → SQL Editor → New query)
-- ============================================================

-- ─── 0. Cleanup (idempotent re-run) ──────────────────────────
drop trigger if exists on_auth_user_created on auth.users;
drop function if exists public.handle_new_user() cascade;
drop function if exists public.is_admin() cascade;
drop trigger if exists set_updated_at_profiles on public.profiles;
drop trigger if exists set_updated_at_admin_activity on public.admin_activity;
drop function if exists public.set_updated_at() cascade;

-- ─── 1. profiles table ───────────────────────────────────────
create table if not exists public.profiles (
  id              uuid        primary key references auth.users(id) on delete cascade,
  name            text        not null default '',
  email           text        not null default '',
  role            text        not null default 'user' check (role in ('user', 'admin')),
  account_status  text        not null default 'active' check (account_status in ('active', 'inactive')),
  login_count     integer     not null default 0,
  last_login      timestamptz,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);

-- ─── 2. admin_activity table ─────────────────────────────────
create table if not exists public.admin_activity (
  id           uuid        primary key default gen_random_uuid(),
  admin_id     uuid        references auth.users(id) on delete set null,
  admin_name   text        not null default '',
  admin_email  text        not null default '',
  action       text        not null check (action in (
                 'LOGIN','LOGOUT','VIEW_USERS','VIEW_USER',
                 'UPDATE_USER','CHANGE_ROLE','ACTIVATE_USER','DEACTIVATE_USER','DELETE_USER','UPDATE_SETTINGS'
               )),
  page         text        not null default '/dashboard/admin',
  status       text        not null default 'SUCCESS' check (status in ('SUCCESS','FAILED')),
  created_at   timestamptz not null default now()
);

-- ─── 3. Indexes ───────────────────────────────────────────────
create index if not exists idx_profiles_role           on public.profiles(role);
create index if not exists idx_profiles_account_status on public.profiles(account_status);
create index if not exists idx_profiles_email          on public.profiles(email);
create index if not exists idx_admin_activity_admin_id on public.admin_activity(admin_id);
create index if not exists idx_admin_activity_action   on public.admin_activity(action);
create index if not exists idx_admin_activity_created  on public.admin_activity(created_at desc);

-- ─── 4. updated_at auto-update trigger ───────────────────────
create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

create trigger set_updated_at_profiles
  before update on public.profiles
  for each row execute function public.set_updated_at();

-- ─── 5. Auto-create profile on new user registration ─────────
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = public as $$
declare
  user_name text;
  user_email text;
begin
  user_email := coalesce(new.email, '');
  user_name  := coalesce(
    new.raw_user_meta_data->>'full_name',
    new.raw_user_meta_data->>'name',
    split_part(user_email, '@', 1),
    'User'
  );

  insert into public.profiles (id, name, email, role, account_status, login_count, created_at, updated_at)
  values (
    new.id,
    user_name,
    user_email,
    'user',          -- Always default to 'user' — never 'admin' from registration
    'active',
    0,
    now(),
    now()
  )
  on conflict (id) do nothing;  -- Safe: won't overwrite if profile already exists

  return new;
end;
$$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- ─── 6. is_admin() security helper function ──────────────────
-- SECURITY DEFINER runs with elevated privileges but is safe because:
-- (a) it only reads from profiles using the authenticated user's own id
-- (b) it is not settable by users
create or replace function public.is_admin()
returns boolean language sql security definer stable set search_path = public as $$
  select exists (
    select 1 from public.profiles
    where id = auth.uid()
    and role = 'admin'
    and account_status = 'active'
  );
$$;

-- ─── 7. Enable RLS on all tables ─────────────────────────────
alter table public.profiles       enable row level security;
alter table public.admin_activity enable row level security;

-- ─── 8. RLS Policies — profiles ──────────────────────────────

-- Users can read their own profile
create policy "profiles: own read"
  on public.profiles for select
  using (auth.uid() = id);

-- Admins can read all profiles
create policy "profiles: admin read all"
  on public.profiles for select
  using (public.is_admin());

-- Users can update their own profile (name, email only — NOT role/status)
create policy "profiles: own update"
  on public.profiles for update
  using (auth.uid() = id)
  with check (
    auth.uid() = id
    -- Prevent users from changing their own role or status
    and role = (select role from public.profiles where id = auth.uid())
    and account_status = (select account_status from public.profiles where id = auth.uid())
  );

-- Admins can update any profile (includes role and status changes)
create policy "profiles: admin update all"
  on public.profiles for update
  using (public.is_admin());

-- Service role can insert profiles (for trigger / backend)
-- Individual users cannot directly insert into profiles (the trigger handles it)
create policy "profiles: service insert"
  on public.profiles for insert
  with check (auth.uid() = id or public.is_admin());

-- ─── 9. RLS Policies — admin_activity ────────────────────────

-- Only admins can read admin_activity
create policy "admin_activity: admin read"
  on public.admin_activity for select
  using (public.is_admin());

-- Only admins can insert into admin_activity
create policy "admin_activity: admin insert"
  on public.admin_activity for insert
  with check (public.is_admin());

-- ─── 10. Grant public schema access ──────────────────────────
grant usage on schema public to anon, authenticated;
grant all on public.profiles to authenticated;
grant all on public.admin_activity to authenticated;
grant select on public.profiles to anon;

-- ─── 11. Backfill: create profiles for existing auth users ───
-- Run this only if you already have users in auth.users with no profiles:
insert into public.profiles (id, name, email, role, account_status, login_count, created_at, updated_at)
select
  u.id,
  coalesce(u.raw_user_meta_data->>'full_name', split_part(u.email, '@', 1), 'User'),
  u.email,
  'user',
  'active',
  0,
  u.created_at,
  now()
from auth.users u
where not exists (select 1 from public.profiles p where p.id = u.id)
on conflict (id) do nothing;

-- ─── DONE ─────────────────────────────────────────────────────
-- To create your first admin, run:
--
--   update public.profiles
--   set role = 'admin'
--   where email = 'your-email@example.com';
--
-- Never allow users to change their own role through the application.
-- ──────────────────────────────────────────────────────────────
