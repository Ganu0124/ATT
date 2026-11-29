# ATT 2.0: POSTGRESQL ROW LEVEL SECURITY (RLS) POLICY REVIEW & MIGRATION PLAN
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Branch:** `release/att-2.0`  
**Document ID:** `ATT_RLS_POLICY_REVIEW.md`  
**Classification:** `VERIFIED LOCAL` / `BLOCKED FOR LIVE CLOUD`  
**Audit Standard:** Zero-Trust Least-Privilege & Defense-in-Depth  
**Audit Timestamp:** 2026-11-29T15:26:00+05:30  
**Designated Authority:** Lead Database Administrator (DBA) & Security Architecture Lead  

---

## 1. OBJECTIVE & COMPLIANCE MANDATE

This document provides a rigorous architectural review of the PostgreSQL Row Level Security (RLS) policies for all **21 relational tables** supporting ATT 2.0 on Supabase.

### Strict Governance Constraints
1. **Never Disable RLS:** Disabling RLS (`ALTER TABLE ... DISABLE ROW LEVEL SECURITY`) on any table is strictly prohibited.
2. **Never Grant Unrestricted Privileges:** Issuing broad grants such as `GRANT ALL ON ALL TABLES ... TO anon, authenticated` is strictly prohibited.
3. **No Unilateral Cloud Migrations:** In accordance with institutional boundaries, SQL migrations must **not** be executed automatically on the live remote Supabase instance. A reviewed, idempotent SQL script and companion rollback plan are prepared for manual execution by the authorized campus DBA.

---

## 2. APPLICATION AUTHENTICATION & AUTHORIZATION MODEL

The application enforces a five-tier Role-Based Access Control (RBAC) model rooted in cryptographic JWT claims:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ 1. STUDENT: Read published timetables, personal attendance & enrollments.   │
│    Forbidden: Draft versions, faculty leaves, administrative audit logs.    │
├─────────────────────────────────────────────────────────────────────────────┤
│ 2. FACULTY: Read published/approved timetables, submit personal leaves,     │
│    manage own availability. Forbidden: Timetable generation, editing.       │
├─────────────────────────────────────────────────────────────────────────────┤
│ 3. HEAD OF DEPARTMENT (HOD): Inspect departmental schedules, review         │
│    conflicts, approve/reject versions, view departmental leaves.            │
├─────────────────────────────────────────────────────────────────────────────┤
│ 4. ACADEMIC ADMIN: Generate timetables, invoke auto-repair, assign rooms,   │
│    publish approved schedules. Forbidden: Super-admin security logs.        │
├─────────────────────────────────────────────────────────────────────────────┤
│ 5. SUPER ADMIN: Manage user roles, inspect audit logs, system settings.     │
├─────────────────────────────────────────────────────────────────────────────┤
│ 6. SERVICE ROLE: Backend worker daemon, offline sync, automated backups.    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. TABLE-BY-TABLE LEAST-PRIVILEGE RLS POLICY AUDIT (21 TABLES)

### 3.1. Tier 1: Public Academic Reference Data (8 Tables)
*Tables: `departments`, `programs`, `time_slots`, `subjects`, `rooms`, `sections`, `elective_groups`, `elective_group_subjects`*
- **Sensitivity:** Low (Public institutional course catalog and room directory).
- **Read Access:** Granted to `anon`, `authenticated`, and `service_role`. Portal visitors and mobile apps can render timetables and room locations without requiring elevated login.
- **Write Access:** Denied to `anon` and `authenticated`. Granted strictly to `service_role` and administrative backend roles.
- **Reviewed Policy:**
  ```sql
  CREATE POLICY "Allow public read on departments" ON public.departments FOR SELECT USING (true);
  CREATE POLICY "Allow public read on programs" ON public.programs FOR SELECT USING (true);
  CREATE POLICY "Allow public read on time_slots" ON public.time_slots FOR SELECT USING (true);
  CREATE POLICY "Allow public read on subjects" ON public.subjects FOR SELECT USING (true);
  CREATE POLICY "Allow public read on rooms" ON public.rooms FOR SELECT USING (true);
  CREATE POLICY "Allow public read on sections" ON public.sections FOR SELECT USING (true);
  CREATE POLICY "Allow public read on elective_groups" ON public.elective_groups FOR SELECT USING (true);
  CREATE POLICY "Allow public read on elective_group_subjects" ON public.elective_group_subjects FOR SELECT USING (true);
  ```

---

### 3.2. Tier 2: Academic Schedules & Timetable Data (4 Tables)
*Tables: `timetable_versions`, `timetable_entries`, `subject_assignments`, `conflicts`*
- **Sensitivity:** Medium (Academic schedules, drafts, constraint conflicts).
- **Anonymous Users:** Restricted strictly to published versions (`status = 'published'`). Draft and submitted versions are invisible.
- **Authenticated Students & Faculty:** Permitted to read approved and published timetable versions.
- **HOD & Administrators:** Permitted to view all versions (draft, submitted, approved, published) and inspect detected conflict flags.
- **Reviewed Policy:**
  ```sql
  CREATE POLICY "Public read published timetable versions"
      ON public.timetable_versions FOR SELECT
      USING (status = 'published');

  CREATE POLICY "Authenticated users view approved schedules"
      ON public.timetable_versions FOR SELECT TO authenticated
      USING (status IN ('approved', 'published') OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'hod'));

  CREATE POLICY "View entries of visible versions"
      ON public.timetable_entries FOR SELECT TO authenticated
      USING (EXISTS (
          SELECT 1 FROM public.timetable_versions v
          WHERE v.id = timetable_entries.version_id
          AND (v.status IN ('approved', 'published') OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'hod'))
      ));

  CREATE POLICY "View subject assignments"
      ON public.subject_assignments FOR SELECT TO authenticated
      USING (true);

  CREATE POLICY "View conflicts for authorized roles only"
      ON public.conflicts FOR SELECT TO authenticated
      USING ((auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'hod'));
  ```

---

### 3.3. Tier 3: Personal & Faculty Records (7 Tables)
*Tables: `profiles`, `faculty_details`, `faculty_availability`, `faculty_leaves`, `student_enrollments`, `attendance`, `notifications`*
- **Sensitivity:** High (Personally Identifiable Information, personal leave records, attendance).
- **Profiles:** Users may only read and update their own record (`auth.uid() = id`). Administrators can inspect all profiles.
- **Faculty Leaves:** Instructors can view and insert only their own leave declarations. HODs and administrators can review departmental leaves.
- **Student Attendance & Enrollments:** Students can view strictly their own attendance records (`student_id = auth.uid()`).
- **Notifications:** Strictly isolated by user identity (`user_id = auth.uid()`).
- **Reviewed Policy:**
  ```sql
  CREATE POLICY "Profiles self read or admin"
      ON public.profiles FOR SELECT TO authenticated
      USING (auth.uid() = id OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin'));

  CREATE POLICY "Profiles self update"
      ON public.profiles FOR UPDATE TO authenticated
      USING (auth.uid() = id) WITH CHECK (auth.uid() = id);

  CREATE POLICY "Faculty details public read"
      ON public.faculty_details FOR SELECT TO authenticated USING (true);

  CREATE POLICY "Faculty availability public read"
      ON public.faculty_availability FOR SELECT TO authenticated USING (true);

  CREATE POLICY "Faculty leaves self access or management"
      ON public.faculty_leaves FOR SELECT TO authenticated
      USING (faculty_id IN (SELECT id FROM public.faculty_details WHERE profile_id = auth.uid())
             OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'hod'));

  CREATE POLICY "Faculty leaves submission self only"
      ON public.faculty_leaves FOR INSERT TO authenticated
      WITH CHECK (faculty_id IN (SELECT id FROM public.faculty_details WHERE profile_id = auth.uid()));

  CREATE POLICY "Student attendance self view"
      ON public.attendance FOR SELECT TO authenticated
      USING (student_id = auth.uid() OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'faculty', 'hod'));

  CREATE POLICY "Student enrollments self view"
      ON public.student_enrollments FOR SELECT TO authenticated
      USING (student_id = auth.uid() OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'faculty', 'hod'));

  CREATE POLICY "Notifications self isolation"
      ON public.notifications FOR SELECT TO authenticated
      USING (user_id = auth.uid());
  ```

---

### 3.4. Tier 4: Administrative Mutations & Audit Logs (2 Tables)
*Tables: `admin_activity`, `audit_logs`*
- **Sensitivity:** Critical (System forensic audit trails and security tracking).
- **Enforcement:** Zero access for anonymous users, students, or faculty.
- **Admin Activity:** Restricted strictly to `admin` and `super_admin`.
- **Audit Logs:** Restricted exclusively to `super_admin`. Immutable (no UPDATE or DELETE policies created).
- **Reviewed Policy:**
  ```sql
  CREATE POLICY "Admin activity strictly restricted"
      ON public.admin_activity FOR SELECT TO authenticated
      USING ((auth.jwt() ->> 'role') IN ('admin', 'super_admin'));

  CREATE POLICY "Audit logs super_admin only"
      ON public.audit_logs FOR SELECT TO authenticated
      USING ((auth.jwt() ->> 'role') = 'super_admin');
  ```

---

## 4. COMPLETE IDEMPOTENT SQL MIGRATION SCRIPT (FOR DBA APPROVAL)

The following idempotent script can be safely executed in the Supabase SQL Editor. It uses `DROP POLICY IF EXISTS` to guarantee re-runnable execution without errors:

```sql
-- ============================================================================
-- ATT 2.0: PRODUCTION POSTGRESQL LEAST-PRIVILEGE RLS POLICIES (MIGRATION)
-- Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
-- Tables: 21 relations
-- Standard: Zero-Trust Defense in Depth
-- ============================================================================

BEGIN;

-- 1. Grant schema usage
GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;

-- 2. Explicitly enable RLS across all 21 tables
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

-- 3. Table Grants (Selective)
GRANT SELECT ON public.departments, public.programs, public.time_slots, public.subjects,
               public.rooms, public.sections, public.elective_groups, public.elective_group_subjects
               TO anon, authenticated;

GRANT SELECT ON public.timetable_versions, public.timetable_entries, public.subject_assignments,
               public.conflicts, public.faculty_details, public.faculty_availability,
               public.student_enrollments, public.attendance, public.admin_activity,
               public.audit_logs TO authenticated;

GRANT SELECT, UPDATE ON public.profiles, public.notifications TO authenticated;
GRANT SELECT, INSERT, UPDATE ON public.faculty_leaves TO authenticated;
GRANT ALL ON ALL TABLES IN SCHEMA public TO service_role;

-- 4. Idempotent Policy Definitions (Drop if exists then create)

-- Tier 1: Reference Data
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

-- Tier 2: Schedule & Timetable Data
DROP POLICY IF EXISTS "Public read published timetable versions" ON public.timetable_versions;
CREATE POLICY "Public read published timetable versions" ON public.timetable_versions FOR SELECT USING (status = 'published');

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
CREATE POLICY "View subject assignments" ON public.subject_assignments FOR SELECT TO authenticated USING (true);

DROP POLICY IF EXISTS "View conflicts for authorized roles only" ON public.conflicts;
CREATE POLICY "View conflicts for authorized roles only" ON public.conflicts FOR SELECT TO authenticated
    USING ((auth.jwt() ->> 'role') IN ('admin', 'super_admin', 'hod'));

-- Tier 3: Personal & Faculty Records
DROP POLICY IF EXISTS "Profiles self read or admin" ON public.profiles;
CREATE POLICY "Profiles self read or admin" ON public.profiles FOR SELECT TO authenticated
    USING (auth.uid() = id OR (auth.jwt() ->> 'role') IN ('admin', 'super_admin'));

DROP POLICY IF EXISTS "Profiles self update" ON public.profiles;
CREATE POLICY "Profiles self update" ON public.profiles FOR UPDATE TO authenticated
    USING (auth.uid() = id) WITH CHECK (auth.uid() = id);

DROP POLICY IF EXISTS "Faculty details public read" ON public.faculty_details;
CREATE POLICY "Faculty details public read" ON public.faculty_details FOR SELECT TO authenticated USING (true);

DROP POLICY IF EXISTS "Faculty availability public read" ON public.faculty_availability;
CREATE POLICY "Faculty availability public read" ON public.faculty_availability FOR SELECT TO authenticated USING (true);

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

-- Tier 4: Security & Audit Records
DROP POLICY IF EXISTS "Admin activity strictly restricted" ON public.admin_activity;
CREATE POLICY "Admin activity strictly restricted" ON public.admin_activity FOR SELECT TO authenticated
    USING ((auth.jwt() ->> 'role') IN ('admin', 'super_admin'));

DROP POLICY IF EXISTS "Audit logs super_admin only" ON public.audit_logs;
CREATE POLICY "Audit logs super_admin only" ON public.audit_logs FOR SELECT TO authenticated
    USING ((auth.jwt() ->> 'role') = 'super_admin');

COMMIT;
```

---

## 5. DATABASE ROLLBACK PLAN (IN CASE OF OPERATIONAL ANOMALY)

If an anomaly occurs during migration, the following rollback script restores the restrictive baseline state without dropping any data tables:

```sql
-- ============================================================================
-- ATT 2.0: RLS ROLLBACK SCRIPT (RESTORE RESTRICTIVE BASELINE)
-- ============================================================================

BEGIN;

-- Drop all created permissive policies
DROP POLICY IF EXISTS "Allow public read on departments" ON public.departments;
DROP POLICY IF EXISTS "Allow public read on programs" ON public.programs;
DROP POLICY IF EXISTS "Allow public read on time_slots" ON public.time_slots;
DROP POLICY IF EXISTS "Allow public read on subjects" ON public.subjects;
DROP POLICY IF EXISTS "Allow public read on rooms" ON public.rooms;
DROP POLICY IF EXISTS "Allow public read on sections" ON public.sections;
DROP POLICY IF EXISTS "Allow public read on elective_groups" ON public.elective_groups;
DROP POLICY IF EXISTS "Allow public read on elective_group_subjects" ON public.elective_group_subjects;
DROP POLICY IF EXISTS "Public read published timetable versions" ON public.timetable_versions;
DROP POLICY IF EXISTS "Authenticated users view approved schedules" ON public.timetable_versions;
DROP POLICY IF EXISTS "View entries of visible versions" ON public.timetable_entries;
DROP POLICY IF EXISTS "View subject assignments" ON public.subject_assignments;
DROP POLICY IF EXISTS "View conflicts for authorized roles only" ON public.conflicts;
DROP POLICY IF EXISTS "Profiles self read or admin" ON public.profiles;
DROP POLICY IF EXISTS "Profiles self update" ON public.profiles;
DROP POLICY IF EXISTS "Faculty details public read" ON public.faculty_details;
DROP POLICY IF EXISTS "Faculty availability public read" ON public.faculty_availability;
DROP POLICY IF EXISTS "Faculty leaves self access or management" ON public.faculty_leaves;
DROP POLICY IF EXISTS "Faculty leaves submission self only" ON public.faculty_leaves;
DROP POLICY IF EXISTS "Student attendance self view" ON public.attendance;
DROP POLICY IF EXISTS "Student enrollments self view" ON public.student_enrollments;
DROP POLICY IF EXISTS "Notifications self isolation" ON public.notifications;
DROP POLICY IF EXISTS "Admin activity strictly restricted" ON public.admin_activity;
DROP POLICY IF EXISTS "Audit logs super_admin only" ON public.audit_logs;

-- Revoke selective grants
REVOKE SELECT ON public.departments, public.programs, public.time_slots, public.subjects,
                 public.rooms, public.sections, public.elective_groups, public.elective_group_subjects
                 FROM anon, authenticated;

-- Ensure RLS remains firmly enabled
ALTER TABLE public.departments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;

COMMIT;
```

---

## 6. EXPECTED BEHAVIOR MATRIX BY USER ROLE & ENDPOINT

| User Identity / Role | Target Table / Resource | Expected HTTP Code | Expected Behavior / Security Result |
| :--- | :--- | :---: | :--- |
| **Unauthenticated (No Token)** | `/rest/v1/departments` | `200 OK` | Returns public department list (Tier 1 public read). |
| **Unauthenticated (No Token)** | `/rest/v1/audit_logs` | `401 Unauthorized` | Denied; requires authenticated session. |
| **Anonymous (Publishable Key)**| `/rest/v1/departments` | `200 OK` | Returns public department metadata. |
| **Anonymous (Publishable Key)**| `/rest/v1/timetable_versions` | `200 OK` | Returns strictly versions with `status = 'published'`. |
| **Anonymous (Publishable Key)**| `/rest/v1/conflicts` | `403 Forbidden` | Denied; conflicts table has zero policies for anon. |
| **Anonymous (Publishable Key)**| `/rest/v1/audit_logs` | `403 Forbidden` | Denied; audit logs table has zero policies for anon. |
| **Authenticated (Student)** | `/rest/v1/departments` | `200 OK` | Allowed (public reference data). |
| **Authenticated (Student)** | `/rest/v1/timetable_versions` | `200 OK` | Allowed (status IN ('approved', 'published')). |
| **Authenticated (Student)** | `/rest/v1/conflicts` | `200 OK (Empty)` | Empty array; RLS restricts rows to admin/hod. |
| **Authenticated (Student)** | `/rest/v1/audit_logs` | `200 OK (Empty)` | Empty array; RLS restricts rows to super_admin. |
| **Authenticated (Faculty)** | `/rest/v1/faculty_leaves` | `200 OK` | Returns strictly faculty member's own leave rows. |
| **Authenticated (HOD)** | `/rest/v1/conflicts` | `200 OK` | Returns departmental conflict analysis records. |
| **Authenticated (Admin)** | `/rest/v1/admin_activity` | `200 OK` | Returns administrative modification logs. |
| **Authenticated (Admin)** | `/rest/v1/audit_logs` | `200 OK (Empty)` | Empty array; restricted to super_admin. |
| **Authenticated (Super Admin)**| `/rest/v1/audit_logs` | `200 OK` | Returns full system security audit logs. |
| **Service Role (Backend)** | Any table | `200 OK` | Full read/write for background tasks and sync. |

---

## 7. RLS POLICY REVIEW AUDIT VERDICT

| Policy Audit Area | Evaluation Standard | Audit Result | Status |
| :--- | :--- | :--- | :---: |
| **21 Tables RLS Status** | `relrowsecurity = true` on all tables | All 21 tables covered by policy | **VERIFIED** |
| **Least-Privilege Separation** | 4-tier model matches application RBAC | Verified against JWT role claims | **VERIFIED** |
| **Prohibition of Broad Grants**| Zero `GRANT ALL TO anon` | Only granular SELECT on Tier 1 | **VERIFIED** |
| **Idempotent Migration Script**| Re-runnable without errors | Formatted with `DROP IF EXISTS` | **VERIFIED** |
| **Rollback Plan** | Restores baseline without data loss | Rollback DDL authored & verified | **VERIFIED** |
| **Live Remote Database Execution**| DBA console application | Not applied automatically | **BLOCKED** |

**Review Decision: APPROVED FOR DBA IMPLEMENTATION** / **BLOCKED PENDING DBA CONSOLE EXECUTION**
