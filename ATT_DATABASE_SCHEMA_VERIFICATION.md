# ATT 2.0: Complete Database Schema Verification Report
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 2 — Supabase Database Schema Verification  
**Status**: VERIFIED (Source-Code & DDL Audited)  

---

## 1. Executive Summary

This report delivers a comprehensive 3-way comparative verification across all three database representations in the ATT codebase:
1. **PostgreSQL Migration DDL**: `scripts/supabase_migration.sql` (and companion auth/setup scripts)
2. **Prisma ORM Schema**: `prisma/schema.prisma`
3. **SQLAlchemy 2.0 Backend Models**: `backend/app/models/profile.py` and `backend/app/models/models.py`

### 1.1 Source of Truth Determination
- **Live Database Provider**: Supabase PostgreSQL 15 (`db.azoiygfwfipcyceyxgkq.supabase.co`).
- **Runtime Access Pattern**:
  - The Next.js frontend interacts directly with Supabase via `@supabase/supabase-js` / PostgREST (`frontend/lib/api.ts`).
  - The FastAPI backend interacts via `app.core.supabase_client.py` (PostgREST HTTP REST) and SQLAlchemy 2.0 async sessions (`backend/app/core/database.py`).
- **Official Source of Truth**: **`scripts/supabase_migration.sql`**. The PostgreSQL DDL governs the actual table definitions, triggers, constraints, indexes, and Row Level Security (RLS) policies on Supabase.

---

## 2. Table-by-Table 3-Way Consistency Matrix

The ATT platform encompasses **21 relational tables**. Below is the exhaustive audit of each table across the three schema layers:

| Table Name | SQL (PostgreSQL DDL) | Prisma (`schema.prisma`) | SQLAlchemy (`app/models/`) | Column Parity Status | Primary Key |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`departments`** | 8 cols | 7 cols | 8 cols | Minor (Prisma lacks `description`) | `id` (UUID) |
| **`programs`** | 9 cols | 9 cols | 9 cols | **100% MATCH** | `id` (UUID) |
| **`time_slots`** | 8 cols | 8 cols | 8 cols | **100% MATCH** | `id` (UUID) |
| **`rooms`** | 13 cols | 11 cols | 13 cols | Minor (Prisma lacks `building`, `floor`) | `id` (UUID) |
| **`elective_groups`** | 5 cols | 5 cols | **0 (Missing)** | Mismatch (Missing in SQLAlchemy) | `id` (UUID) |
| **`profiles`** | 20 cols | 10 cols | 11 cols | Expected (SQL has legacy CSV aliases) | `id` (UUID) |
| **`faculty_details`** | 9 cols | 6 cols | 9 cols | Minor (Prisma lacks qualification/spec) | `id` (UUID) |
| **`faculty_availability`** | 7 cols | 6 cols | 7 cols | Minor (Prisma lacks `reason`) | `id` (UUID) |
| **`faculty_leaves`** | 10 cols | 10 cols | 10 cols | **100% MATCH** | `id` (UUID) |
| **`subjects`** | 12 cols | 10 cols | 12 cols | Minor (Prisma lacks `description`, `sem`) | `id` (UUID) |
| **`elective_group_subjects`**| 3 cols | 3 cols | **0 (Missing)** | Mismatch (Missing in SQLAlchemy) | `id` (UUID) |
| **`sections`** | 10 cols | 10 cols | 10 cols | **100% MATCH** | `id` (UUID) |
| **`student_enrollments`** | 7 cols | 7 cols | 7 cols | **100% MATCH** | `id` (UUID) |
| **`subject_assignments`** | 9 cols | 9 cols | 9 cols | **100% MATCH** | `id` (UUID) |
| **`timetable_versions`** | 12 cols | 12 cols | 12 cols | **100% MATCH** | `id` (UUID) |
| **`timetable_entries`** | 11 cols | 11 cols | 11 cols | **100% MATCH** | `id` (UUID) |
| **`attendance`** | 8 cols | 8 cols | 8 cols | **100% MATCH** | `id` (UUID) |
| **`conflicts`** | 10 cols | 9 cols | 10 cols | Minor (Prisma lacks `description`) | `id` (UUID) |
| **`notifications`** | 8 cols | 8 cols | 8 cols | **100% MATCH** | `id` (UUID) |
| **`admin_activity`** | 12 cols | **0 (Missing)** | **0 (Missing)** | Mismatch (Only in SQL/PostgREST) | `id` (UUID) |
| **`audit_logs`** | 10 cols | 10 cols | 10 cols | **100% MATCH** | `id` (UUID) |

---

## 3. Detailed Table Specifications (PostgreSQL DDL)

### 3.1 `departments`
- **Columns**: `id` (UUID, PK), `name` (TEXT, NOT NULL), `code` (TEXT, UNIQUE, NOT NULL), `hod_id` (UUID, FK -> `profiles.id`), `description` (TEXT), `is_active` (BOOLEAN, DEFAULT true), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).
- **Indexes**: `departments_pkey`, `departments_code_key`.

### 3.2 `programs`
- **Columns**: `id` (UUID, PK), `name` (TEXT, NOT NULL), `code` (TEXT, UNIQUE, NOT NULL), `department_id` (UUID, FK -> `departments.id` ON DELETE CASCADE), `duration_years` (INT, DEFAULT 4), `total_semesters` (INT, DEFAULT 8), `is_active` (BOOLEAN, DEFAULT true), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).

### 3.3 `time_slots`
- **Columns**: `id` (UUID, PK), `slot_number` (INT, UNIQUE, NOT NULL), `label` (TEXT, NOT NULL), `start_time` (TIME, NOT NULL), `end_time` (TIME, NOT NULL), `is_break` (BOOLEAN, DEFAULT false), `is_active` (BOOLEAN, DEFAULT true), `created_at` (TIMESTAMPTZ).

### 3.4 `rooms`
- **Columns**: `id` (UUID, PK), `name` (TEXT, NOT NULL), `code` (TEXT, UNIQUE, NOT NULL), `capacity` (INT, DEFAULT 60), `room_type` (TEXT, DEFAULT 'classroom'), `building` (TEXT), `floor` (INT), `has_projector` (BOOLEAN, DEFAULT false), `has_ac` (BOOLEAN, DEFAULT false), `has_smart_board` (BOOLEAN, DEFAULT false), `is_active` (BOOLEAN, DEFAULT true), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).

### 3.5 `elective_groups`
- **Columns**: `id` (UUID, PK), `name` (TEXT, NOT NULL), `academic_year` (TEXT, NOT NULL), `semester` (INT, NOT NULL), `created_at` (TIMESTAMPTZ).

### 3.6 `profiles`
- **Columns**: `id` (UUID, PK), `name` (TEXT), `full_name` (TEXT), `email` (TEXT, UNIQUE, NOT NULL), `role` (TEXT, DEFAULT 'student'), `phone` (TEXT), `avatar_url` (TEXT), `employee_id` (TEXT), `department_id` (UUID, FK -> `departments.id`), `account_status` (TEXT, DEFAULT 'active'), `login_count` (INT, DEFAULT 0), `last_login` (TIMESTAMPTZ), `is_active` (BOOLEAN, DEFAULT true), `userid` (TEXT), `createdat` (TIMESTAMPTZ), `lastlogin` (TIMESTAMPTZ), `logincount` (INT), `accountstatus` (TEXT), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).

### 3.7 `faculty_details`
- **Columns**: `id` (UUID, PK), `profile_id` (UUID, UNIQUE, NOT NULL, FK -> `profiles.id` ON DELETE CASCADE), `designation` (TEXT), `qualification` (TEXT), `specialization` (TEXT), `max_hours_per_week` (INT, DEFAULT 18), `max_consecutive_classes` (INT, DEFAULT 3), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).

### 3.8 `faculty_availability`
- **Columns**: `id` (UUID, PK), `faculty_id` (UUID, NOT NULL, FK -> `profiles.id` ON DELETE CASCADE), `day` (TEXT, NOT NULL), `time_slot_id` (UUID, NOT NULL, FK -> `time_slots.id` ON DELETE CASCADE), `is_available` (BOOLEAN, DEFAULT true), `reason` (TEXT), `created_at` (TIMESTAMPTZ).
- **Constraints**: UNIQUE (`faculty_id`, `day`, `time_slot_id`).

### 3.9 `faculty_leaves`
- **Columns**: `id` (UUID, PK), `faculty_id` (UUID, NOT NULL, FK -> `profiles.id` ON DELETE CASCADE), `start_date` (DATE, NOT NULL), `end_date` (DATE, NOT NULL), `reason` (TEXT, NOT NULL), `status` (TEXT, DEFAULT 'pending'), `approved_by` (UUID, FK -> `profiles.id`), `approved_at` (TIMESTAMPTZ), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).

### 3.10 `subjects`
- **Columns**: `id` (UUID, PK), `name` (TEXT, NOT NULL), `code` (TEXT, UNIQUE, NOT NULL), `credits` (INT, DEFAULT 3), `hours_per_week` (INT, DEFAULT 3), `subject_type` (TEXT, DEFAULT 'theory'), `department_id` (UUID, NOT NULL, FK -> `departments.id` ON DELETE CASCADE), `semester` (INT), `description` (TEXT), `is_active` (BOOLEAN, DEFAULT true), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).

### 3.11 `elective_group_subjects`
- **Columns**: `id` (UUID, PK), `elective_group_id` (UUID, NOT NULL, FK -> `elective_groups.id` ON DELETE CASCADE), `subject_id` (UUID, NOT NULL, FK -> `subjects.id` ON DELETE CASCADE).
- **Constraints**: UNIQUE (`elective_group_id`, `subject_id`).

### 3.12 `sections`
- **Columns**: `id` (UUID, PK), `name` (TEXT, NOT NULL), `program_id` (UUID, NOT NULL, FK -> `programs.id` ON DELETE CASCADE), `semester` (INT, NOT NULL), `academic_year` (TEXT, NOT NULL), `strength` (INT, DEFAULT 60), `class_teacher_id` (UUID, FK -> `profiles.id`), `is_active` (BOOLEAN, DEFAULT true), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).
- **Constraints**: UNIQUE (`name`, `program_id`, `semester`, `academic_year`).

### 3.13 `student_enrollments`
- **Columns**: `id` (UUID, PK), `student_id` (UUID, NOT NULL, FK -> `profiles.id` ON DELETE CASCADE), `section_id` (UUID, NOT NULL, FK -> `sections.id` ON DELETE CASCADE), `academic_year` (TEXT, NOT NULL), `roll_number` (TEXT), `is_active` (BOOLEAN, DEFAULT true), `created_at` (TIMESTAMPTZ).
- **Constraints**: UNIQUE (`student_id`, `section_id`, `academic_year`).

### 3.14 `subject_assignments`
- **Columns**: `id` (UUID, PK), `subject_id` (UUID, NOT NULL, FK -> `subjects.id` ON DELETE CASCADE), `faculty_id` (UUID, NOT NULL, FK -> `profiles.id` ON DELETE CASCADE), `section_id` (UUID, NOT NULL, FK -> `sections.id` ON DELETE CASCADE), `academic_year` (TEXT, NOT NULL), `semester` (INT, NOT NULL), `is_active` (BOOLEAN, DEFAULT true), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).
- **Constraints**: UNIQUE (`subject_id`, `faculty_id`, `section_id`, `academic_year`).

### 3.15 `timetable_versions`
- **Columns**: `id` (UUID, PK), `label` (TEXT, NOT NULL), `academic_year` (TEXT, NOT NULL), `semester` (INT, NOT NULL), `status` (TEXT, DEFAULT 'draft'), `generation_params` (JSONB), `fitness_score` (NUMERIC), `generated_by` (UUID, FK -> `profiles.id`), `generated_at` (TIMESTAMPTZ), `published_at` (TIMESTAMPTZ), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).

### 3.16 `timetable_entries`
- **Columns**: `id` (UUID, PK), `version_id` (UUID, NOT NULL, FK -> `timetable_versions.id` ON DELETE CASCADE), `section_id` (UUID, NOT NULL, FK -> `sections.id` ON DELETE CASCADE), `subject_assignment_id` (UUID, NOT NULL, FK -> `subject_assignments.id` ON DELETE CASCADE), `room_id` (UUID, NOT NULL, FK -> `rooms.id` ON DELETE RESTRICT), `day` (TEXT, NOT NULL), `time_slot_id` (UUID, NOT NULL, FK -> `time_slots.id` ON DELETE RESTRICT), `is_lab_session` (BOOLEAN, DEFAULT false), `lab_session_group` (INT), `created_at` (TIMESTAMPTZ), `updated_at` (TIMESTAMPTZ).

### 3.17 `attendance`
- **Columns**: `id` (UUID, PK), `timetable_entry_id` (UUID, NOT NULL, FK -> `timetable_entries.id` ON DELETE CASCADE), `student_id` (UUID, NOT NULL, FK -> `profiles.id` ON DELETE CASCADE), `date` (DATE, NOT NULL), `is_present` (BOOLEAN, DEFAULT false), `marked_by` (UUID, FK -> `profiles.id`), `marked_at` (TIMESTAMPTZ), `created_at` (TIMESTAMPTZ).
- **Constraints**: UNIQUE (`timetable_entry_id`, `student_id`, `date`).

### 3.18 `conflicts`
- **Columns**: `id` (UUID, PK), `version_id` (UUID, NOT NULL, FK -> `timetable_versions.id` ON DELETE CASCADE), `entry1_id` (UUID, FK -> `timetable_entries.id` ON DELETE SET NULL), `entry2_id` (UUID, FK -> `timetable_entries.id` ON DELETE SET NULL), `conflict_type` (TEXT, NOT NULL), `description` (TEXT), `is_resolved` (BOOLEAN, DEFAULT false), `resolved_by` (UUID, FK -> `profiles.id`), `resolved_at` (TIMESTAMPTZ), `created_at` (TIMESTAMPTZ).

### 3.19 `notifications`
- **Columns**: `id` (UUID, PK), `user_id` (UUID, NOT NULL, FK -> `profiles.id` ON DELETE CASCADE), `title` (TEXT, NOT NULL), `message` (TEXT, NOT NULL), `notification_type` (TEXT, DEFAULT 'info'), `is_read` (BOOLEAN, DEFAULT false), `action_url` (TEXT), `created_at` (TIMESTAMPTZ).

### 3.20 `admin_activity`
- **Columns**: `id` (UUID, PK), `adminid` (TEXT), `admin_id` (UUID, FK -> `profiles.id`), `adminname` (TEXT), `admin_name` (TEXT), `adminemail` (TEXT), `admin_email` (TEXT), `action` (TEXT, NOT NULL), `timestamp` (TIMESTAMPTZ), `page` (TEXT), `status` (TEXT), `created_at` (TIMESTAMPTZ).

### 3.21 `audit_logs`
- **Columns**: `id` (UUID, PK), `user_id` (UUID, FK -> `profiles.id`), `action` (TEXT, NOT NULL), `entity_type` (TEXT, NOT NULL), `entity_id` (UUID), `old_values` (JSONB), `new_values` (JSONB), `ip_address` (TEXT), `user_agent` (TEXT), `created_at` (TIMESTAMPTZ).

---

## 4. Key Architectural Inconsistencies & Required Sync

1. **SQLAlchemy Models Gap**:
   - `admin_activity`, `elective_groups`, and `elective_group_subjects` are defined in SQL and used in API routes, but have no SQLAlchemy classes in `backend/app/models/models.py`.
   - *Impact*: Low, because FastAPI backend routes use PostgREST (`db.select('admin_activity', ...)`). However, for ORM completeness, adding models for these 3 tables in Phase 6 will enable native SQLAlchemy query support.

2. **Legacy Profile Field Aliases**:
   - The PostgreSQL DDL has redundant CSV import compatibility fields (`userid`, `createdat`, `lastlogin`, `logincount`, `accountstatus`).
   - The standard code uses `full_name`, `email`, `role`, `account_status`, `created_at`.
   - *Recommendation*: Keep the legacy columns nullable so automated CSV imports do not fail, while using clean snake_case fields in all new application code.

3. **Prisma Synchronization**:
   - Prisma schema is missing `admin_activity` and minor description fields. Prisma is not used at Next.js runtime (Supabase PostgREST client is used directly). Updating `schema.prisma` will be done as an auxiliary housekeeping step.
