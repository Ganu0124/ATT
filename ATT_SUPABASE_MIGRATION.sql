-- ============================================================================
-- ATT 2.0: PRODUCTION SUPABASE POSTGRESQL RLS MIGRATION SCRIPT
-- Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
-- Tables: 21 relations
-- Standard: Principle of Least Privilege, PostgreSQL RLS Standards
-- Target Host: azoiygfwfipcyceyxgkq.supabase.co
-- Safety: Idempotent (DROP POLICY IF EXISTS followed by CREATE POLICY)
-- ============================================================================

BEGIN;

-- 1. Ensure Schema Usage for standard PostgREST roles
GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;

-- 2. Explicitly Enable Row Level Security across all 21 core tables
ALTER TABLE public.departments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.programs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.time_slots ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.rooms ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.sections ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.elective_groups ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.elective_group_subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.faculty_details ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.faculty_availability ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.faculty_leaves ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.student_enrollments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subject_assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.timetable_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.timetable_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.conflicts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attendance ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.admin_activity ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;

-- 3. Selective Table-Level Permissions
-- Tier 1: Public Read
GRANT SELECT ON public.departments, public.programs, public.time_slots, public.subjects,
               public.rooms, public.sections, public.elective_groups, public.elective_group_subjects
               TO anon, authenticated;

-- Tier 2 & 3: Authenticated Read
GRANT SELECT ON public.timetable_versions, public.timetable_entries, public.subject_assignments,
               public.conflicts, public.faculty_details, public.faculty_availability,
               public.student_enrollments, public.attendance, public.admin_activity,
               public.audit_logs TO authenticated;

-- Tier 3 Updates/Inserts
GRANT SELECT, UPDATE ON public.profiles, public.notifications TO authenticated;
GRANT SELECT, INSERT, UPDATE ON public.faculty_leaves TO authenticated;

-- Service Role (Full administrative access for background daemons)
GRANT ALL ON ALL TABLES IN SCHEMA public TO service_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO service_role;
GRANT ALL ON ALL ROUTINES IN SCHEMA public TO service_role;

-- 4. Idempotent Policy Definitions

-- ----------------------------------------------------------------------------
-- TIER 1: PUBLIC REFERENCE METADATA (Read-only for all, write for admin/service)
-- ----------------------------------------------------------------------------
DROP POLICY IF EXISTS "Allow public read on departments" ON public.departments;
CREATE POLICY "Allow public read on departments" ON public.departments FOR SELECT USING (true);

DROP POLICY IF EXISTS "Allow public read on programs" ON public.programs;
CREATE POLICY "Allow public read on programs" ON public.programs FOR SELECT USING (true);

DROP POLICY IF EXISTS "Allow public read on time_slots" ON public.time_slots;
CREATE POLICY "Allow public read on time_slots" ON public.time_slots FOR SELECT USING (true);

DROP POLICY IF EXISTS "Allow public read on subjects" ON public.subjects;
CREATE POLICY "Allow public read on subjects" ON public.subjects FOR SELECT USING (true);

DROP POLICY IF EXISTS "Allow public read on rooms" ON public.rooms;
CREATE POLICY "Allow public read on rooms" ON public.rooms FOR SELECT USING (true);

DROP POLICY IF EXISTS "Allow public read on sections" ON public.sections;
CREATE POLICY "Allow public read on sections" ON public.sections FOR SELECT USING (true);

DROP POLICY IF EXISTS "Allow public read on elective_groups" ON public.elective_groups;
CREATE POLICY "Allow public read on elective_groups" ON public.elective_groups FOR SELECT USING (true);

DROP POLICY IF EXISTS "Allow public read on elective_group_subjects" ON public.elective_group_subjects;
CREATE POLICY "Allow public read on elective_group_subjects" ON public.elective_group_subjects FOR SELECT USING (true);

-- ----------------------------------------------------------------------------
-- TIER 2: ACADEMIC SCHEDULES & TIMETABLE DATA
-- ----------------------------------------------------------------------------
DROP POLICY IF EXISTS "Public read published timetable versions" ON public.timetable_versions;
CREATE POLICY "Public read published timetable versions" ON public.timetable_versions FOR SELECT
    USING (status = 'published');

DROP POLICY IF EXISTS "Authenticated users view approved schedules" ON public.timetable_versions;
CREATE POLICY "Authenticated users view approved schedules" ON public.timetable_versions FOR SELECT TO authenticated
    USING (status IN ('approved', 'published') OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'hod'));

DROP POLICY IF EXISTS "View entries of visible versions" ON public.timetable_entries;
CREATE POLICY "View entries of visible versions" ON public.timetable_entries FOR SELECT TO authenticated
    USING (EXISTS (
        SELECT 1 FROM public.timetable_versions v
        WHERE v.id = timetable_entries.version_id
        AND (v.status IN ('approved', 'published') OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'hod'))
    ));

DROP POLICY IF EXISTS "View subject assignments" ON public.subject_assignments;
CREATE POLICY "View subject assignments" ON public.subject_assignments FOR SELECT TO authenticated
    USING (true);

DROP POLICY IF EXISTS "View conflicts for authorized roles only" ON public.conflicts;
CREATE POLICY "View conflicts for authorized roles only" ON public.conflicts FOR SELECT TO authenticated
    USING ((auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'hod'));

-- ----------------------------------------------------------------------------
-- TIER 3: PERSONAL & FACULTY RECORDS
-- ----------------------------------------------------------------------------
DROP POLICY IF EXISTS "Profiles self read or admin" ON public.profiles;
CREATE POLICY "Profiles self read or admin" ON public.profiles FOR SELECT TO authenticated
    USING (auth.uid() = id OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin'));

DROP POLICY IF EXISTS "Profiles self update" ON public.profiles;
CREATE POLICY "Profiles self update" ON public.profiles FOR UPDATE TO authenticated
    USING (auth.uid() = id) WITH CHECK (auth.uid() = id);

DROP POLICY IF EXISTS "Faculty details public read" ON public.faculty_details;
CREATE POLICY "Faculty details public read" ON public.faculty_details FOR SELECT TO authenticated
    USING (true);

DROP POLICY IF EXISTS "Faculty availability public read" ON public.faculty_availability;
CREATE POLICY "Faculty availability public read" ON public.faculty_availability FOR SELECT TO authenticated
    USING (true);

DROP POLICY IF EXISTS "Faculty leaves self access or management" ON public.faculty_leaves;
CREATE POLICY "Faculty leaves self access or management" ON public.faculty_leaves FOR SELECT TO authenticated
    USING (faculty_id IN (SELECT id FROM public.faculty_details WHERE profile_id = auth.uid())
           OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'hod'));

DROP POLICY IF EXISTS "Faculty leaves submission self only" ON public.faculty_leaves;
CREATE POLICY "Faculty leaves submission self only" ON public.faculty_leaves FOR INSERT TO authenticated
    WITH CHECK (faculty_id IN (SELECT id FROM public.faculty_details WHERE profile_id = auth.uid()));

DROP POLICY IF EXISTS "Student attendance self view" ON public.attendance;
CREATE POLICY "Student attendance self view" ON public.attendance FOR SELECT TO authenticated
    USING (student_id = auth.uid() OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'faculty', 'hod'));

DROP POLICY IF EXISTS "Student enrollments self view" ON public.student_enrollments;
CREATE POLICY "Student enrollments self view" ON public.student_enrollments FOR SELECT TO authenticated
    USING (student_id = auth.uid() OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'faculty', 'hod'));

DROP POLICY IF EXISTS "Notifications self isolation" ON public.notifications;
CREATE POLICY "Notifications self isolation" ON public.notifications FOR SELECT TO authenticated
    USING (user_id = auth.uid());

-- ----------------------------------------------------------------------------
-- TIER 4: ADMINISTRATIVE MUTATIONS & IMMUTABLE AUDIT LOGS
-- ----------------------------------------------------------------------------
DROP POLICY IF EXISTS "Admin activity strictly restricted" ON public.admin_activity;
CREATE POLICY "Admin activity strictly restricted" ON public.admin_activity FOR SELECT TO authenticated
    USING ((auth.jwt() ->> 'role') IN ('admin', 'super_admin'));

DROP POLICY IF EXISTS "Audit logs super_admin only" ON public.audit_logs;
CREATE POLICY "Audit logs super_admin only" ON public.audit_logs FOR SELECT TO authenticated
    USING ((auth.jwt() ->> 'role') = 'super_admin');

COMMIT;
