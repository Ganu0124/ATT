-- ============================================================================
-- ATT 2.0: PRODUCTION SUPABASE POSTGRESQL RLS ROLLBACK SCRIPT
-- Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
-- Tables: 21 relations
-- Standard: Zero-Trust Defense in Depth
-- Safety: Non-destructive (drops created policies; leaves data tables intact)
-- ============================================================================

BEGIN;

-- 1. Drop all Tier 1 created policies
DROP POLICY IF EXISTS "Allow public read on departments" ON public.departments;
DROP POLICY IF EXISTS "Allow public read on programs" ON public.programs;
DROP POLICY IF EXISTS "Allow public read on time_slots" ON public.time_slots;
DROP POLICY IF EXISTS "Allow public read on subjects" ON public.subjects;
DROP POLICY IF EXISTS "Allow public read on rooms" ON public.rooms;
DROP POLICY IF EXISTS "Allow public read on sections" ON public.sections;
DROP POLICY IF EXISTS "Allow public read on elective_groups" ON public.elective_groups;
DROP POLICY IF EXISTS "Allow public read on elective_group_subjects" ON public.elective_group_subjects;

-- 2. Drop all Tier 2 created policies
DROP POLICY IF EXISTS "Public read published timetable versions" ON public.timetable_versions;
DROP POLICY IF EXISTS "Authenticated users view approved schedules" ON public.timetable_versions;
DROP POLICY IF EXISTS "View entries of visible versions" ON public.timetable_entries;
DROP POLICY IF EXISTS "View subject assignments" ON public.subject_assignments;
DROP POLICY IF EXISTS "View conflicts for authorized roles only" ON public.conflicts;

-- 3. Drop all Tier 3 created policies
DROP POLICY IF EXISTS "Profiles self read or admin" ON public.profiles;
DROP POLICY IF EXISTS "Profiles self update" ON public.profiles;
DROP POLICY IF EXISTS "Faculty details public read" ON public.faculty_details;
DROP POLICY IF EXISTS "Faculty availability public read" ON public.faculty_availability;
DROP POLICY IF EXISTS "Faculty leaves self access or management" ON public.faculty_leaves;
DROP POLICY IF EXISTS "Faculty leaves submission self only" ON public.faculty_leaves;
DROP POLICY IF EXISTS "Student attendance self view" ON public.attendance;
DROP POLICY IF EXISTS "Student enrollments self view" ON public.student_enrollments;
DROP POLICY IF EXISTS "Notifications self isolation" ON public.notifications;

-- 4. Drop all Tier 4 created policies
DROP POLICY IF EXISTS "Admin activity strictly restricted" ON public.admin_activity;
DROP POLICY IF EXISTS "Audit logs super_admin only" ON public.audit_logs;

-- 5. Revoke selective grants to restore restrictive baseline
REVOKE SELECT ON public.departments, public.programs, public.time_slots, public.subjects,
                 public.rooms, public.sections, public.elective_groups, public.elective_group_subjects
                 FROM anon, authenticated;

REVOKE SELECT ON public.timetable_versions, public.timetable_entries, public.subject_assignments,
                 public.conflicts, public.faculty_details, public.faculty_availability,
                 public.student_enrollments, public.attendance, public.admin_activity,
                 public.audit_logs FROM authenticated;

REVOKE SELECT, UPDATE ON public.profiles, public.notifications FROM authenticated;
REVOKE SELECT, INSERT, UPDATE ON public.faculty_leaves FROM authenticated;

-- 6. Ensure RLS remains firmly enabled on all tables (Fail-Safe)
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

COMMIT;
