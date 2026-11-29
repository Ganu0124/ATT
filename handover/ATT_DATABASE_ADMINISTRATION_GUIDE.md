# ATT 2.0: DATABASE ADMINISTRATION & DATA GOVERNANCE GUIDE
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Audience:** Database Administrators (DBA), Cloud Infrastructure Engineers  
**File Location:** `D:\ATT\handover\ATT_DATABASE_ADMINISTRATION_GUIDE.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Relational Database Overview

ATT 2.0 utilizes an enterprise PostgreSQL 15 database hosted via Supabase, with an asynchronous driver layer (`asyncpg-0.32.0`) and local SQLite caching. The relational schema consists of **21 tables** organized across four operational tiers.

### Data Security Tiers
- **Tier 1 (Public Reference):** `departments`, `programs`, `time_slots`, `subjects`, `rooms`, `sections`, `elective_groups`, `elective_group_subjects`.
- **Tier 2 (Academic Schedules):** `timetable_versions`, `timetable_entries`, `subject_assignments`, `conflicts`.
- **Tier 3 (Personal & Operational):** `profiles`, `faculty_details`, `faculty_availability`, `faculty_leaves`, `student_enrollments`, `attendance`, `notifications`.
- **Tier 4 (System & Audit):** `admin_activity`, `audit_logs`.

---

## 2. Comprehensive Catalog of All 21 Application Tables

### 1. `departments`
- **Purpose:** Academic departments operating on campus.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** None.
- **Key Columns:** `name` (VARCHAR), `code` (VARCHAR, Unique), `campus` (VARCHAR), `created_at` (TIMESTAMPTZ).
- **Access Rules:** Public read (Tier 1 RLS); write restricted to Super Admin.
- **Data Retention:** Permanent reference data.

### 2. `programs`
- **Purpose:** Academic degree programs offered by departments.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `department_id` REFERENCES `departments(id)`.
- **Key Columns:** `name` (VARCHAR), `code` (VARCHAR, Unique), `degree_type` (UG/PG), `duration_years` (INT).
- **Access Rules:** Public read; write restricted to Admin.
- **Data Retention:** Permanent reference data.

### 3. `time_slots`
- **Purpose:** Standardized institutional teaching periods and designated break times.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** None.
- **Key Columns:** `slot_index` (INT), `day_of_week` (VARCHAR), `start_time` (TIME), `end_time` (TIME), `is_break` (BOOLEAN).
- **Access Rules:** Public read; write restricted to Admin.
- **Data Retention:** Permanent academic bell schedule.

### 4. `rooms`
- **Purpose:** Physical classrooms, lecture halls, and specialized computer laboratories.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `department_id` (UUID, Optional) REFERENCES `departments(id)`.
- **Key Columns:** `room_number` (VARCHAR), `building` (VARCHAR), `floor` (INT), `capacity` (INT), `room_type` (classroom/lab), `has_projector` (BOOLEAN), `is_active` (BOOLEAN).
- **Access Rules:** Public read; write restricted to Admin.
- **Data Retention:** Permanent facility inventory.

### 5. `subjects`
- **Purpose:** Course catalog defining lecture/lab credit requirements.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `program_id` REFERENCES `programs(id)`.
- **Key Columns:** `code` (VARCHAR, Unique), `name` (VARCHAR), `semester` (INT), `credits` (INT), `lecture_hours` (INT), `lab_hours` (INT), `requires_lab` (BOOLEAN).
- **Access Rules:** Public read; write restricted to Admin.
- **Data Retention:** Preserved across academic terms for curriculum audits.

### 6. `sections`
- **Purpose:** Student cohorts representing discrete class groups.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `program_id` REFERENCES `programs(id)`, `home_room_id` REFERENCES `rooms(id)`.
- **Key Columns:** `name` (VARCHAR, e.g., 'Section A'), `semester` (INT), `academic_year` (VARCHAR), `student_count` (INT).
- **Access Rules:** Public read; write restricted to Admin.
- **Data Retention:** Retained for 5 years after cohort graduation.

### 7. `elective_groups`
- **Purpose:** Elective course groupings that must run in parallel slots.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `program_id` REFERENCES `programs(id)`.
- **Key Columns:** `name` (VARCHAR), `semester` (INT), `min_selections` (INT).
- **Access Rules:** Public read; write restricted to Admin.
- **Data Retention:** Retained per active syllabus revision.

### 8. `elective_group_subjects`
- **Purpose:** Associative mapping of subjects into elective groups.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `elective_group_id` REFERENCES `elective_groups(id)`, `subject_id` REFERENCES `subjects(id)`.
- **Access Rules:** Public read; write restricted to Admin.
- **Data Retention:** Aligned with syllabus lifecycle.

### 9. `profiles`
- **Purpose:** Extended user profile metadata linked to Supabase Auth (`auth.users`).
- **Primary Key:** `id` (UUID, references `auth.users.id`).
- **Key Columns:** `email` (VARCHAR), `full_name` (VARCHAR), `role` (`student`, `faculty`, `hod`, `admin`, `super_admin`), `account_status` (active/inactive).
- **Access Rules:** Row owner read/update; Admin full read; RLS enforced.
- **Data Retention:** Retained during institutional tenure; anonymized upon separation.

### 10. `faculty_details`
- **Purpose:** Academic profile, designation, and teaching capacity.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `profile_id` REFERENCES `profiles(id)`, `department_id` REFERENCES `departments(id)`.
- **Key Columns:** `faculty_id_code` (VARCHAR), `designation` (VARCHAR), `max_weekly_hours` (INT, Default 18), `is_available` (BOOLEAN).
- **Access Rules:** Authenticated read; write restricted to Admin.
- **Data Retention:** Permanent HR/Academic record.

### 11. `faculty_availability`
- **Purpose:** Weekly day/slot availability bitmasks and scheduling constraints.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `faculty_id` REFERENCES `faculty_details(id)`.
- **Key Columns:** `day_of_week` (VARCHAR), `slot_index` (INT), `is_available` (BOOLEAN), `preference_score` (INT).
- **Access Rules:** Faculty own read/update; Admin full access.
- **Data Retention:** Refreshed at the start of each semester.

### 12. `faculty_leaves`
- **Purpose:** Approved and pending faculty leaves affecting timetable assignments.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `faculty_id` REFERENCES `faculty_details(id)`, `approved_by` REFERENCES `profiles(id)`.
- **Key Columns:** `start_date` (DATE), `end_date` (DATE), `leave_type` (VARCHAR), `status` (pending/approved/rejected).
- **Access Rules:** Faculty own read/submit; HOD/Admin review and approval.
- **Data Retention:** Retained for 3 years for attendance compliance.

### 13. `student_enrollments`
- **Purpose:** Student registration into sections and elective options.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `student_id` REFERENCES `profiles(id)`, `section_id` REFERENCES `sections(id)`.
- **Key Columns:** `roll_number` (VARCHAR), `enrollment_status` (active/withdrawn).
- **Access Rules:** Student own read; Admin full access.
- **Data Retention:** Retained for duration of degree plus 7 years.

### 14. `subject_assignments`
- **Purpose:** Faculty teaching allocations linking an instructor to a subject and section.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `subject_id` REFERENCES `subjects(id)`, `faculty_id` REFERENCES `faculty_details(id)`, `section_id` REFERENCES `sections(id)`.
- **Key Columns:** `weekly_hours` (INT), `is_primary_instructor` (BOOLEAN).
- **Access Rules:** Authenticated read; write restricted to Admin.
- **Data Retention:** Preserved per academic semester.

### 15. `timetable_versions`
- **Purpose:** Metadata and status lifecycle for generated timetable schedules.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `created_by` REFERENCES `profiles(id)`, `approved_by` REFERENCES `profiles(id)`.
- **Key Columns:** `version_code` (VARCHAR), `academic_year` (VARCHAR), `semester_term` (VARCHAR), `status` (draft/submitted/approved/published/archived), `fitness_score` (FLOAT).
- **Access Rules:** Public read for `published` status; Authenticated read for `approved`; Admin/HOD full access.
- **Data Retention:** Published schedules archived permanently.

### 16. `timetable_entries`
- **Purpose:** Individual class sessions placed at specific coordinates.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `version_id` REFERENCES `timetable_versions(id)`, `assignment_id` REFERENCES `subject_assignments(id)`, `time_slot_id` REFERENCES `time_slots(id)`, `room_id` REFERENCES `rooms(id)`.
- **Key Columns:** `day_of_week` (VARCHAR), `is_locked` (BOOLEAN).
- **Access Rules:** Inherits access from parent `timetable_versions`.
- **Data Retention:** Permanent historical academic schedule archive.

### 17. `conflicts`
- **Purpose:** Audit flags and collision reports detected by the validator.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `version_id` REFERENCES `timetable_versions(id)`.
- **Key Columns:** `conflict_type` (VARCHAR), `severity` (hard/soft), `description` (TEXT), `is_resolved` (BOOLEAN).
- **Access Rules:** Restricted to Admin and HOD.
- **Data Retention:** Cleared upon version archiving.

### 18. `attendance`
- **Purpose:** Class-by-class student attendance logging.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `entry_id` REFERENCES `timetable_entries(id)`, `student_id` REFERENCES `profiles(id)`.
- **Key Columns:** `date` (DATE), `status` (present/absent/late).
- **Access Rules:** Student own read; Faculty own write; Admin read-only.
- **Data Retention:** Retained for 5 years per university accreditation rules.

### 19. `notifications`
- **Purpose:** In-app alert queue for schedule publications and room changes.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `user_id` REFERENCES `profiles(id)`.
- **Key Columns:** `title` (VARCHAR), `message` (TEXT), `is_read` (BOOLEAN), `created_at` (TIMESTAMPTZ).
- **Access Rules:** Isolated strictly to recipient `user_id`.
- **Data Retention:** Auto-pruned after 90 days.

### 20. `admin_activity`
- **Purpose:** Trace log of administrative data mutations.
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** `admin_id` REFERENCES `profiles(id)`.
- **Key Columns:** `action` (VARCHAR), `entity_type` (VARCHAR), `entity_id` (UUID), `details` (JSONB), `timestamp` (TIMESTAMPTZ).
- **Access Rules:** Admin and Super Admin read-only.
- **Data Retention:** Retained for 7 years for regulatory audit compliance.

### 21. `audit_logs`
- **Purpose:** High-security event logging (privilege elevations, authentication breaches).
- **Primary Key:** `id` (UUID).
- **Foreign Keys:** None (Immutable append-only).
- **Key Columns:** `event_type` (VARCHAR), `severity` (VARCHAR), `payload` (JSONB), `ip_address` (INET), `created_at` (TIMESTAMPTZ).
- **Access Rules:** Strictly restricted to Super Admin.
- **Data Retention:** Immutable log; minimum 10-year retention.

---

## 3. Database Administration Procedures

### 3.1 Verifying Database Connectivity
Execute the automated integrity probe:
```powershell
python D:\ATT\scripts\verify_database_integrity.py
```
*(Confirms table counts, primary key existence, foreign key integrity, and active records).*

### 3.2 Row Level Security (RLS) Policy Maintenance
- **Rule 1:** RLS must remain enabled on all 21 tables (`ALTER TABLE ... ENABLE ROW LEVEL SECURITY`).
- **Rule 2:** Never issue blanket permissions (`GRANT ALL TO anon`).
- **Rule 3:** Reference data is read-only for public/authenticated users; personal and audit tables are strictly row-isolated.

### 3.3 Safe Data Import Protocol
To populate or refresh academic datasets:
```powershell
# Step 1: Execute SQL batch import in Supabase SQL Editor
# File: D:\ATT\scripts\supabase_import_all_data.sql

# Step 2: Regenerate TypeScript sample baseline
node D:\ATT\scripts\build_sample_data_ts.js
```
*(Always test imports on a local SQLite or staging instance prior to production execution).*
