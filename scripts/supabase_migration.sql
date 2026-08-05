-- ============================================================
-- AI College Timetable Management System
-- Supabase PostgreSQL Migration
-- Run this in your Supabase SQL Editor
-- ============================================================

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ─── ENUMS ───────────────────────────────────────────────────

CREATE TYPE user_role AS ENUM ('super_admin', 'admin', 'hod', 'faculty', 'student');
CREATE TYPE room_type AS ENUM ('classroom', 'laboratory', 'seminar_hall', 'auditorium');
CREATE TYPE subject_type AS ENUM ('theory', 'laboratory', 'elective', 'tutorial');
CREATE TYPE day_of_week AS ENUM ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday');
CREATE TYPE timetable_status AS ENUM ('draft', 'published', 'archived');
CREATE TYPE leave_status AS ENUM ('pending', 'approved', 'rejected');
CREATE TYPE conflict_type AS ENUM ('faculty', 'room', 'section', 'lab_continuity');
CREATE TYPE notification_type AS ENUM ('info', 'warning', 'error', 'success');

-- ─── PROFILES (extends auth.users) ──────────────────────────

CREATE TABLE IF NOT EXISTS public.profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    avatar_url TEXT,
    role user_role NOT NULL DEFAULT 'student',
    phone TEXT,
    employee_id TEXT UNIQUE,
    department_id UUID,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── DEPARTMENTS ─────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.departments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    code TEXT NOT NULL UNIQUE,
    hod_id UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE public.profiles ADD CONSTRAINT fk_profiles_department
    FOREIGN KEY (department_id) REFERENCES public.departments(id) ON DELETE SET NULL;

-- ─── PROGRAMS ────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.programs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    code TEXT NOT NULL UNIQUE,
    department_id UUID NOT NULL REFERENCES public.departments(id) ON DELETE CASCADE,
    duration_years INTEGER NOT NULL DEFAULT 2,
    total_semesters INTEGER NOT NULL DEFAULT 4,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── SECTIONS ────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.sections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    program_id UUID NOT NULL REFERENCES public.programs(id) ON DELETE CASCADE,
    semester INTEGER NOT NULL,
    academic_year TEXT NOT NULL,
    strength INTEGER NOT NULL DEFAULT 60,
    class_teacher_id UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(name, program_id, semester, academic_year)
);

-- ─── ROOMS ───────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.rooms (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL UNIQUE,
    code TEXT NOT NULL UNIQUE,
    capacity INTEGER NOT NULL DEFAULT 60,
    room_type room_type NOT NULL DEFAULT 'classroom',
    building TEXT,
    floor INTEGER,
    has_projector BOOLEAN DEFAULT FALSE,
    has_ac BOOLEAN DEFAULT FALSE,
    has_smart_board BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── TIME SLOTS ──────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.time_slots (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    slot_number INTEGER NOT NULL,
    label TEXT NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    is_break BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(slot_number)
);

-- ─── SUBJECTS ────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.subjects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    code TEXT NOT NULL UNIQUE,
    credits INTEGER NOT NULL DEFAULT 3,
    hours_per_week INTEGER NOT NULL DEFAULT 3,
    subject_type subject_type NOT NULL DEFAULT 'theory',
    department_id UUID NOT NULL REFERENCES public.departments(id) ON DELETE CASCADE,
    semester INTEGER,
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── FACULTY DETAILS ─────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.faculty_details (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    profile_id UUID NOT NULL UNIQUE REFERENCES public.profiles(id) ON DELETE CASCADE,
    designation TEXT,
    qualification TEXT,
    specialization TEXT,
    max_hours_per_week INTEGER NOT NULL DEFAULT 18,
    max_consecutive_classes INTEGER NOT NULL DEFAULT 3,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── SUBJECT ASSIGNMENTS ─────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.subject_assignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    subject_id UUID NOT NULL REFERENCES public.subjects(id) ON DELETE CASCADE,
    faculty_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    section_id UUID NOT NULL REFERENCES public.sections(id) ON DELETE CASCADE,
    academic_year TEXT NOT NULL,
    semester INTEGER NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(subject_id, section_id, academic_year, semester)
);

-- ─── FACULTY AVAILABILITY ────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.faculty_availability (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    faculty_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    day day_of_week NOT NULL,
    time_slot_id UUID NOT NULL REFERENCES public.time_slots(id) ON DELETE CASCADE,
    is_available BOOLEAN NOT NULL DEFAULT TRUE,
    reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(faculty_id, day, time_slot_id)
);

-- ─── FACULTY LEAVES ──────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.faculty_leaves (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    faculty_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    reason TEXT NOT NULL,
    status leave_status NOT NULL DEFAULT 'pending',
    approved_by UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    approved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── TIMETABLE VERSIONS ──────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.timetable_versions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    label TEXT NOT NULL,
    academic_year TEXT NOT NULL,
    semester INTEGER NOT NULL,
    status timetable_status NOT NULL DEFAULT 'draft',
    generation_params JSONB,
    fitness_score DECIMAL(10,4),
    generated_by UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    generated_at TIMESTAMPTZ,
    published_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── TIMETABLE ENTRIES ───────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.timetable_entries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    version_id UUID NOT NULL REFERENCES public.timetable_versions(id) ON DELETE CASCADE,
    section_id UUID NOT NULL REFERENCES public.sections(id) ON DELETE CASCADE,
    subject_assignment_id UUID NOT NULL REFERENCES public.subject_assignments(id) ON DELETE CASCADE,
    room_id UUID NOT NULL REFERENCES public.rooms(id) ON DELETE CASCADE,
    day day_of_week NOT NULL,
    time_slot_id UUID NOT NULL REFERENCES public.time_slots(id) ON DELETE CASCADE,
    is_lab_session BOOLEAN NOT NULL DEFAULT FALSE,
    lab_session_group INTEGER,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── CONFLICTS ───────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.conflicts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    version_id UUID NOT NULL REFERENCES public.timetable_versions(id) ON DELETE CASCADE,
    entry1_id UUID REFERENCES public.timetable_entries(id) ON DELETE CASCADE,
    entry2_id UUID REFERENCES public.timetable_entries(id) ON DELETE CASCADE,
    conflict_type conflict_type NOT NULL,
    description TEXT,
    is_resolved BOOLEAN NOT NULL DEFAULT FALSE,
    resolved_by UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    resolved_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── ELECTIVE GROUPS ─────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.elective_groups (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    academic_year TEXT NOT NULL,
    semester INTEGER NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.elective_group_subjects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    elective_group_id UUID NOT NULL REFERENCES public.elective_groups(id) ON DELETE CASCADE,
    subject_id UUID NOT NULL REFERENCES public.subjects(id) ON DELETE CASCADE,
    UNIQUE(elective_group_id, subject_id)
);

-- ─── STUDENT ENROLLMENTS ─────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.student_enrollments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    section_id UUID NOT NULL REFERENCES public.sections(id) ON DELETE CASCADE,
    academic_year TEXT NOT NULL,
    roll_number TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(student_id, section_id, academic_year)
);

-- ─── ATTENDANCE ──────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.attendance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    timetable_entry_id UUID NOT NULL REFERENCES public.timetable_entries(id) ON DELETE CASCADE,
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    is_present BOOLEAN NOT NULL DEFAULT FALSE,
    marked_by UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    marked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE(timetable_entry_id, student_id, date)
);

-- ─── AUDIT LOGS ──────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES public.profiles(id) ON DELETE SET NULL,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id UUID,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── NOTIFICATIONS ───────────────────────────────────────────

CREATE TABLE IF NOT EXISTS public.notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    notification_type notification_type NOT NULL DEFAULT 'info',
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    action_url TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ─── INDEXES ─────────────────────────────────────────────────

CREATE INDEX idx_profiles_role ON public.profiles(role);
CREATE INDEX idx_profiles_department ON public.profiles(department_id);
CREATE INDEX idx_sections_program ON public.sections(program_id, semester, academic_year);
CREATE INDEX idx_subject_assignments_faculty ON public.subject_assignments(faculty_id);
CREATE INDEX idx_subject_assignments_section ON public.subject_assignments(section_id);
CREATE INDEX idx_timetable_entries_version ON public.timetable_entries(version_id);
CREATE INDEX idx_timetable_entries_section ON public.timetable_entries(section_id);
CREATE INDEX idx_timetable_entries_room ON public.timetable_entries(room_id);
CREATE INDEX idx_timetable_entries_day_slot ON public.timetable_entries(day, time_slot_id);
CREATE INDEX idx_faculty_availability_faculty ON public.faculty_availability(faculty_id);
CREATE INDEX idx_conflicts_version ON public.conflicts(version_id);
CREATE INDEX idx_audit_logs_user ON public.audit_logs(user_id);
CREATE INDEX idx_audit_logs_created ON public.audit_logs(created_at DESC);
CREATE INDEX idx_notifications_user ON public.notifications(user_id, is_read);
CREATE INDEX idx_attendance_entry_date ON public.attendance(timetable_entry_id, date);

-- ─── UPDATED_AT TRIGGER ──────────────────────────────────────

CREATE OR REPLACE FUNCTION public.handle_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.profiles FOR EACH ROW EXECUTE FUNCTION handle_updated_at();
CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.departments FOR EACH ROW EXECUTE FUNCTION handle_updated_at();
CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.programs FOR EACH ROW EXECUTE FUNCTION handle_updated_at();
CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.sections FOR EACH ROW EXECUTE FUNCTION handle_updated_at();
CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.rooms FOR EACH ROW EXECUTE FUNCTION handle_updated_at();
CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.subjects FOR EACH ROW EXECUTE FUNCTION handle_updated_at();
CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.subject_assignments FOR EACH ROW EXECUTE FUNCTION handle_updated_at();
CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.faculty_leaves FOR EACH ROW EXECUTE FUNCTION handle_updated_at();
CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.timetable_versions FOR EACH ROW EXECUTE FUNCTION handle_updated_at();
CREATE TRIGGER handle_updated_at BEFORE UPDATE ON public.timetable_entries FOR EACH ROW EXECUTE FUNCTION handle_updated_at();

-- ─── AUTO-CREATE PROFILE ON SIGNUP ───────────────────────────

CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, email, full_name, role)
    VALUES (
        NEW.id,
        NEW.email,
        COALESCE(NEW.raw_user_meta_data->>'full_name', split_part(NEW.email, '@', 1)),
        COALESCE((NEW.raw_user_meta_data->>'role')::user_role, 'student')
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

CREATE OR REPLACE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- ─── ROW LEVEL SECURITY ──────────────────────────────────────

ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.departments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.programs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.sections ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.rooms ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.time_slots ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.faculty_details ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subject_assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.faculty_availability ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.faculty_leaves ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.timetable_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.timetable_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.conflicts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.elective_groups ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.elective_group_subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.student_enrollments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attendance ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;

-- Helper function to get current user role
CREATE OR REPLACE FUNCTION public.get_user_role()
RETURNS user_role AS $$
    SELECT role FROM public.profiles WHERE id = auth.uid();
$$ LANGUAGE SQL SECURITY DEFINER STABLE;

-- ─── PROFILES POLICIES ───────────────────────────────────────

CREATE POLICY "Users can view their own profile"
    ON public.profiles FOR SELECT
    USING (auth.uid() = id OR get_user_role() IN ('super_admin', 'admin', 'hod'));

CREATE POLICY "Users can update their own profile"
    ON public.profiles FOR UPDATE
    USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

CREATE POLICY "Admins can manage profiles"
    ON public.profiles FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── DEPARTMENTS POLICIES ────────────────────────────────────

CREATE POLICY "Everyone can view departments"
    ON public.departments FOR SELECT
    USING (auth.uid() IS NOT NULL);

CREATE POLICY "Admins can manage departments"
    ON public.departments FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── PROGRAMS POLICIES ───────────────────────────────────────

CREATE POLICY "Everyone can view programs"
    ON public.programs FOR SELECT
    USING (auth.uid() IS NOT NULL);

CREATE POLICY "Admins can manage programs"
    ON public.programs FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── SECTIONS POLICIES ───────────────────────────────────────

CREATE POLICY "Everyone can view sections"
    ON public.sections FOR SELECT
    USING (auth.uid() IS NOT NULL);

CREATE POLICY "Admins can manage sections"
    ON public.sections FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── ROOMS POLICIES ──────────────────────────────────────────

CREATE POLICY "Everyone can view rooms"
    ON public.rooms FOR SELECT
    USING (auth.uid() IS NOT NULL);

CREATE POLICY "Admins can manage rooms"
    ON public.rooms FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── TIME SLOTS POLICIES ─────────────────────────────────────

CREATE POLICY "Everyone can view time slots"
    ON public.time_slots FOR SELECT
    USING (auth.uid() IS NOT NULL);

CREATE POLICY "Admins can manage time slots"
    ON public.time_slots FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── SUBJECTS POLICIES ───────────────────────────────────────

CREATE POLICY "Everyone can view subjects"
    ON public.subjects FOR SELECT
    USING (auth.uid() IS NOT NULL);

CREATE POLICY "Admins can manage subjects"
    ON public.subjects FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── FACULTY AVAILABILITY POLICIES ──────────────────────────

CREATE POLICY "Faculty can view own availability"
    ON public.faculty_availability FOR SELECT
    USING (auth.uid() = faculty_id OR get_user_role() IN ('super_admin', 'admin', 'hod'));

CREATE POLICY "Faculty can manage own availability"
    ON public.faculty_availability FOR ALL
    USING (auth.uid() = faculty_id OR get_user_role() IN ('super_admin', 'admin'));

-- ─── FACULTY LEAVES POLICIES ─────────────────────────────────

CREATE POLICY "Faculty can view own leaves"
    ON public.faculty_leaves FOR SELECT
    USING (auth.uid() = faculty_id OR get_user_role() IN ('super_admin', 'admin', 'hod'));

CREATE POLICY "Faculty can create own leaves"
    ON public.faculty_leaves FOR INSERT
    WITH CHECK (auth.uid() = faculty_id);

CREATE POLICY "Admins and HODs can manage leaves"
    ON public.faculty_leaves FOR UPDATE
    USING (get_user_role() IN ('super_admin', 'admin', 'hod'));

-- ─── TIMETABLE VERSIONS POLICIES ─────────────────────────────

CREATE POLICY "Everyone can view published timetables"
    ON public.timetable_versions FOR SELECT
    USING (status = 'published' OR get_user_role() IN ('super_admin', 'admin', 'hod'));

CREATE POLICY "Admins can manage timetable versions"
    ON public.timetable_versions FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── TIMETABLE ENTRIES POLICIES ──────────────────────────────

CREATE POLICY "Everyone can view timetable entries"
    ON public.timetable_entries FOR SELECT
    USING (auth.uid() IS NOT NULL);

CREATE POLICY "Admins can manage timetable entries"
    ON public.timetable_entries FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── SUBJECT ASSIGNMENTS POLICIES ────────────────────────────

CREATE POLICY "Everyone can view subject assignments"
    ON public.subject_assignments FOR SELECT
    USING (auth.uid() IS NOT NULL);

CREATE POLICY "Admins can manage subject assignments"
    ON public.subject_assignments FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── CONFLICTS POLICIES ──────────────────────────────────────

CREATE POLICY "Admins can manage conflicts"
    ON public.conflicts FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── STUDENT ENROLLMENTS POLICIES ────────────────────────────

CREATE POLICY "Students can view own enrollment"
    ON public.student_enrollments FOR SELECT
    USING (auth.uid() = student_id OR get_user_role() IN ('super_admin', 'admin', 'hod', 'faculty'));

CREATE POLICY "Admins can manage enrollments"
    ON public.student_enrollments FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin'));

-- ─── ATTENDANCE POLICIES ─────────────────────────────────────

CREATE POLICY "Students can view own attendance"
    ON public.attendance FOR SELECT
    USING (auth.uid() = student_id OR get_user_role() IN ('super_admin', 'admin', 'hod', 'faculty'));

CREATE POLICY "Faculty can manage attendance"
    ON public.attendance FOR ALL
    USING (get_user_role() IN ('super_admin', 'admin', 'faculty'));

-- ─── AUDIT LOGS POLICIES ─────────────────────────────────────

CREATE POLICY "Admins can view audit logs"
    ON public.audit_logs FOR SELECT
    USING (get_user_role() IN ('super_admin', 'admin'));

CREATE POLICY "System can insert audit logs"
    ON public.audit_logs FOR INSERT
    WITH CHECK (auth.uid() IS NOT NULL);

-- ─── NOTIFICATIONS POLICIES ──────────────────────────────────

CREATE POLICY "Users can view own notifications"
    ON public.notifications FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can update own notifications"
    ON public.notifications FOR UPDATE
    USING (auth.uid() = user_id);

CREATE POLICY "System can insert notifications"
    ON public.notifications FOR INSERT
    WITH CHECK (TRUE);

-- ─── REALTIME PUBLICATIONS ───────────────────────────────────

BEGIN;
    DROP PUBLICATION IF EXISTS supabase_realtime;
    CREATE PUBLICATION supabase_realtime FOR TABLE
        public.timetable_entries,
        public.timetable_versions,
        public.conflicts,
        public.notifications,
        public.faculty_leaves;
COMMIT;
