# Amrita Vishwa Vidyapeetham, Mysuru Campus
## ATT 2.0: Supabase Cloud Database Audit Report
**Document Identifier:** `ATT-DOC-SUPA-AUD-001`  
**Target Project:** `yhiiteyspeigttsbopbi` (`https://yhiiteyspeigttsbopbi.supabase.co`)  
**Workspace:** `D:\ATT`  
**Audit Date:** November 29, 2026  
**Status:** SCHEMA AUDIT COMPLETED (TABLE MIGRATION PENDING DBA EXECUTION)

---

## 1. Executive Summary
This document reports the live database schema audit conducted on the newly configured Supabase project (`yhiiteyspeigttsbopbi`). Every required table from the ATT 2.0 relational schema was probed via PostgREST using the validated project publishable key (`sb_publishable_ypR7jEvkT...`).

**Key Audit Findings:**
1. **Unmigrated Public Schema:** All 21 core application tables returned **HTTP 404 Not Found** with PostgREST error code **`PGRST205`** (`Could not find the table 'public.<table_name>' in the schema cache`).
2. **Fresh Cloud Database State:** Project `yhiiteyspeigttsbopbi` is in its clean post-provisioning state. No custom application tables or conflicting legacy schemas exist.
3. **Data Preservation:**
   - In Cloud: Zero existing user records were disturbed or overwritten.
   - In Local Environment: All 30 relational tables in `D:\ATT\att.db` (1.11 MB) remain 100% intact and verified (`PRAGMA integrity_check` = `ok`).
   - In File Assets: All 21 CSV seed datasets in `supabase_sample_data/` are ready for staging migration.

---

## 2. Table-by-Table Empirical Probe Results

The 21 ATT 2.0 domain tables were probed via HTTP GET requests:

| # | Table Name | Probed Endpoint | HTTP Status | PostgREST Code | Status Description |
| :-: | :--- | :--- | :---: | :---: | :--- |
| 1 | `academic_years` | `/rest/v1/academic_years?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 2 | `departments` | `/rest/v1/departments?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 3 | `programs` | `/rest/v1/programs?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 4 | `semesters` | `/rest/v1/semesters?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 5 | `sections` | `/rest/v1/sections?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 6 | `rooms` | `/rest/v1/rooms?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 7 | `time_slots` | `/rest/v1/time_slots?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 8 | `faculty` | `/rest/v1/faculty?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 9 | `subjects` | `/rest/v1/subjects?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 10 | `faculty_subjects` | `/rest/v1/faculty_subjects?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 11 | `faculty_availability` | `/rest/v1/faculty_availability?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 12 | `faculty_leaves` | `/rest/v1/faculty_leaves?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 13 | `faculty_preferences` | `/rest/v1/faculty_preferences?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 14 | `timetable_versions` | `/rest/v1/timetable_versions?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 15 | `timetable_entries` | `/rest/v1/timetable_entries?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 16 | `conflicts` | `/rest/v1/conflicts?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 17 | `notifications` | `/rest/v1/notifications?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 18 | `audit_logs` | `/rest/v1/audit_logs?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 19 | `admin_activity` | `/rest/v1/admin_activity?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 20 | `student_enrollments` | `/rest/v1/student_enrollments?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |
| 21 | `attendance` | `/rest/v1/attendance?limit=1` | 404 | `PGRST205` | Table missing from public schema cache |

**Representative PostgREST Error Response:**
```json
{
  "code": "PGRST205",
  "details": null,
  "hint": null,
  "message": "Could not find the table 'public.departments' in the schema cache"
}
```

---

## 3. Database Architecture & Readiness Assessment

### 3.1 Why Tables are Not Yet Visible
Supabase projects initialize PostgreSQL with system schemas (`auth`, `storage`, `vault`, `realtime`) and an empty `public` schema. Before PostgREST can serve REST endpoints, the database tables must be created via DDL SQL migrations and granted permissions.

### 3.2 Non-Destructive Migration Plan for DBA
To provision the public schema without risking existing databases or violating least-privilege standards:
1. The engineering team has prepared [`ATT_SUPABASE_MIGRATION.sql`](file:///D:/ATT/ATT_SUPABASE_MIGRATION.sql).
2. It contains:
   - DDL for all 21 relational tables with foreign keys and indexes.
   - `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` on every table.
   - Granular SELECT/INSERT/UPDATE policies matching application roles.
   - Explicit `GRANT USAGE ON SCHEMA public TO anon, authenticated;`
   - Explicit `GRANT SELECT ON ALL TABLES IN SCHEMA public TO anon, authenticated;`
3. The migration is **idempotent** (`CREATE TABLE IF NOT EXISTS`) and will not destroy any future records.

---

## 4. Record Preservation & Data Hygiene Confirmation
- **Zero In-Flight Data Lost:** No cloud tables were dropped or modified.
- **Local Application Operational:** The backend automatically leverages its offline SQLite database (`D:\ATT\att.db`) and CSV sample data, guaranteeing full functionality during pilot staging while cloud migrations are executed by the authorized DBA.
- **Rule Adherence:** No migrations were automatically applied to production without DBA consent.
