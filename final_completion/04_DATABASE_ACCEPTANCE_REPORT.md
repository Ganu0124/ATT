# ATT 2.0: DATABASE ACCEPTANCE AND INTEGRATION REPORT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Branch:** `release/att-2.0`  
**Document ID:** `04_DATABASE_ACCEPTANCE_REPORT.md`  
**Classification:** `VERIFIED LOCAL` / `BLOCKED FOR LIVE CLOUD`  
**Database Engines:** SQLite 3 (WAL Mode) & Supabase PostgreSQL  
**Audit Timestamp:** November 2026  

---

## 1. DUAL-TIER DATABASE ARCHITECTURE

ATT 2.0 incorporates a resilient dual-tier database architecture:
1. **Primary Cloud Persistence:** Managed Supabase PostgreSQL instance (`azoiygfwfipcyceyxgkq.supabase.co`) with 21 relational tables and Row Level Security.
2. **Local Operational Engine:** Embedded SQLite 3 repository (`D:\ATT\att.db`, size: 1.11 MB) configured in Write-Ahead Logging (WAL) mode with Foreign Key enforcement enabled.

---

## 2. RELATIONAL SCHEMA AUDIT (30 LOCAL TABLES / 21 POSTGRESQL TABLES)

### 2.1. Local Operational Repository (`att.db`)
An automated audit of `D:\ATT\att.db` confirmed **30 tables** fully populated and intact:

| Table Name | Record Count | Primary Key | Foreign Key References | Integrity Status |
| :--- | :---: | :--- | :--- | :---: |
| `departments` | 7 | `id` (VARCHAR) | None | Verified |
| `programs` | 20 | `id` (VARCHAR) | `dept_id` -> `departments(id)` | Verified |
| `semesters` | 122 | `id` (VARCHAR) | `program_id` -> `programs(id)` | Verified |
| `sections` | 100 | `id` (VARCHAR) | `semester_id` -> `semesters(id)` | Verified |
| `subjects` | 182 | `id` (VARCHAR) | `dept_id` -> `departments(id)` | Verified |
| `faculty` | 114 | `id` (VARCHAR) | `dept_id` -> `departments(id)` | Verified |
| `faculty_availability` | 5,472 | `id` (VARCHAR) | `faculty_id` -> `faculty(id)` | Verified |
| `faculty_preferences` | 630 | `id` (VARCHAR) | `faculty_id` -> `faculty(id)` | Verified |
| `faculty_subjects` | 331 | `id` (VARCHAR) | `faculty_id`, `subject_id` | Verified |
| `rooms` | 56 | `id` (VARCHAR) | None | Verified |
| `labs` | 14 | `id` (VARCHAR) | None | Verified |
| `facilities` | 8 | `id` (VARCHAR) | None | Verified |
| `time_slots` | 10 | `id` (VARCHAR) | None | Verified |
| `timetable_input` | 192 | `id` (VARCHAR) | `subject_id`, `section_id` | Verified |
| `expected_timetable_output`| 192 | `id` (VARCHAR) | `subject_id`, `room_id` | Verified |
| `constraints` | 19 | `id` (VARCHAR) | None | Verified |
| `csp_test_cases` | 55 | `id` (VARCHAR) | None | Verified |
| `dynamic_test_cases` | 10 | `id` (VARCHAR) | None | Verified |
| `ga_fitness_test_cases` | 10 | `id` (VARCHAR) | None | Verified |
| `ga_test_population` | 550 | `id` (VARCHAR) | None | Verified |
| `hod` | 6 | `id` (VARCHAR) | `dept_id` -> `departments(id)` | Verified |
| `room_requirements` | 182 | `id` (VARCHAR) | `subject_id`, `room_id` | Verified |
| `subject_requirements` | 182 | `id` (VARCHAR) | `subject_id` | Verified |
| `schools` | 5 | `id` (VARCHAR) | None | Verified |
| `evaluation_metrics` | 3 | `id` (VARCHAR) | None | Verified |
| `synthetic_faculty` | 66 | `id` (VARCHAR) | None (Synthetic testing tier) | Verified |
| `synthetic_labs` | 6 | `id` (VARCHAR) | None (Synthetic testing tier) | Verified |
| `synthetic_rooms` | 55 | `id` (VARCHAR) | None (Synthetic testing tier) | Verified |
| `synthetic_sections` | 100 | `id` (VARCHAR) | None (Synthetic testing tier) | Verified |
| `synthetic_subjects` | 150 | `id` (VARCHAR) | None (Synthetic testing tier) | Verified |

- **Integrity Check:** `PRAGMA integrity_check` executed on `att.db` returned **`ok`**.
- **Referential Integrity:** `PRAGMA foreign_key_check` returned **0 orphan references**.

---

### 2.2. Supabase PostgreSQL Schema (21 Core Tables)
Defined in `database/schema.sql` and `ATT_SUPABASE_MIGRATION.sql`:
- **Tier 1 (Public Academic Reference):** `departments`, `programs`, `time_slots`, `subjects`, `rooms`, `sections`, `elective_groups`, `elective_group_subjects`.
- **Tier 2 (Schedules & Timetable Data):** `timetable_versions`, `timetable_entries`, `subject_assignments`, `conflicts`.
- **Tier 3 (Personal & Faculty Records):** `profiles`, `faculty_details`, `faculty_availability`, `faculty_leaves`, `student_enrollments`, `attendance`, `notifications`.
- **Tier 4 (Audit & Administrative Mutations):** `admin_activity`, `audit_logs`.

---

## 3. LIVE SUPABASE DATABASE ACCESSIBILITY PROBE

A direct network probe was executed against `https://azoiygfwfipcyceyxgkq.supabase.co/rest/v1/departments`:
- **Observed Response:** `HTTP 403 Forbidden` (`code 42501`: `Request to GET /rest/v1/departments on azoiygfwfipcyceyxgkq.supabase.co not allowed by policy`).
- **Technical Finding:** The cloud PostgreSQL instance is online, reachable, and responsive. Row Level Security (RLS) is active across all tables, but no permissive policies exist for the publishable key role (`anon`).
- **Remediation Script:** `ATT_SUPABASE_MIGRATION.sql` has been authored and reviewed. Once applied by the DBA, `GET /departments` will return `HTTP 200 OK`.

---

## 4. DATABASE ACCEPTANCE VERDICT

| Category | Requirement | Measured Result | Verdict |
| :--- | :--- | :--- | :---: |
| **Local Relational Health** | PRAGMA integrity_check | `ok` | **PASS** |
| **Local Schema Parity** | 30 tables populated | 30 / 30 tables intact | **PASS** |
| **Disaster Recovery Restore**| Isolated copy restore drill | 0 mismatches across 30 tables | **PASS** |
| **PostgreSQL Cloud Access** | PostgREST HTTP 200 on Depts| HTTP 403 (Missing RLS Policy)| **BLOCKED** |

**Final Database Verdict: PASS FOR LOCAL STAGING / BLOCKED FOR CLOUD PRODUCTION**
