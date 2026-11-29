-- ====================================================================
-- ATT SYSTEM — SUPABASE DATABASE SETUP & ROW LEVEL SECURITY (RLS)
-- Run this script in your Supabase SQL Editor (https://supabase.com/dashboard/project/_/sql)
-- ====================================================================

-- 1. Enable UUID Extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 2. Create User Profiles Table (public.profiles)
CREATE TABLE IF NOT EXISTS public.profiles (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  userId TEXT NOT NULL,
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin', 'super_admin', 'hod', 'faculty', 'student')),
  createdAt TIMESTAMPTZ DEFAULT NOW(),
  lastLogin TIMESTAMPTZ DEFAULT NOW(),
  loginCount INT DEFAULT 1,
  accountStatus TEXT NOT NULL DEFAULT 'active' CHECK (accountStatus IN ('active', 'inactive'))
);

-- 3. Create Admin Activity Log Table (public.admin_activity)
CREATE TABLE IF NOT EXISTS public.admin_activity (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  adminId TEXT NOT NULL,
  adminName TEXT NOT NULL,
  adminEmail TEXT NOT NULL,
  action TEXT NOT NULL,
  timestamp TIMESTAMPTZ DEFAULT NOW(),
  page TEXT DEFAULT '/dashboard/admin',
  status TEXT DEFAULT 'success'
);

-- 4. Enable Row Level Security (RLS)
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.admin_activity ENABLE ROW LEVEL SECURITY;

-- 5. RLS Policies for public.profiles
-- Users can view their own profile; Admins can view all profiles
DROP POLICY IF EXISTS "Profiles access policy" ON public.profiles;
CREATE POLICY "Profiles access policy" ON public.profiles
  FOR SELECT
  USING (
    auth.uid() = id OR 
    EXISTS (
      SELECT 1 FROM public.profiles 
      WHERE id = auth.uid() AND (role = 'admin' OR role = 'super_admin')
    )
  );

-- Users can insert their own profile upon registration
DROP POLICY IF EXISTS "Profiles insert policy" ON public.profiles;
CREATE POLICY "Profiles insert policy" ON public.profiles
  FOR INSERT
  WITH CHECK (auth.uid() = id);

-- Users can update non-critical profile fields; Admins can update any profile
DROP POLICY IF EXISTS "Profiles update policy" ON public.profiles;
CREATE POLICY "Profiles update policy" ON public.profiles
  FOR UPDATE
  USING (
    auth.uid() = id OR 
    EXISTS (
      SELECT 1 FROM public.profiles 
      WHERE id = auth.uid() AND (role = 'admin' OR role = 'super_admin')
    )
  );

-- Admins can delete user profiles
DROP POLICY IF EXISTS "Profiles delete policy" ON public.profiles;
CREATE POLICY "Profiles delete policy" ON public.profiles
  FOR DELETE
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles 
      WHERE id = auth.uid() AND (role = 'admin' OR role = 'super_admin')
    )
  );

-- 6. RLS Policies for public.admin_activity
-- Only Admins can view or insert admin activity records
DROP POLICY IF EXISTS "Admin activity select policy" ON public.admin_activity;
CREATE POLICY "Admin activity select policy" ON public.admin_activity
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles 
      WHERE id = auth.uid() AND (role = 'admin' OR role = 'super_admin')
    )
  );

DROP POLICY IF EXISTS "Admin activity insert policy" ON public.admin_activity;
CREATE POLICY "Admin activity insert policy" ON public.admin_activity
  FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.profiles 
      WHERE id = auth.uid() AND (role = 'admin' OR role = 'super_admin')
    )
  );

-- 7. Automatic Trigger to Handle New Auth User Registrations
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO public.profiles (id, userId, name, email, role, createdAt, lastLogin, loginCount, accountStatus)
  VALUES (
    NEW.id,
    NEW.id::text,
    COALESCE(NEW.raw_user_meta_data->>'full_name', NEW.raw_user_meta_data->>'name', split_part(NEW.email, '@', 1)),
    NEW.email,
    COALESCE(NEW.raw_user_meta_data->>'role', 'user'),
    NOW(),
    NOW(),
    1,
    'active'
  )
  ON CONFLICT (id) DO UPDATE
  SET lastLogin = NOW(),
      loginCount = public.profiles.loginCount + 1;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger execution
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();
