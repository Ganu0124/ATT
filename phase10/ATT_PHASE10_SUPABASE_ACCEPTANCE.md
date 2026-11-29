# ATT 2.0: PHASE 10 SUPABASE CLOUD DATABASE ACCEPTANCE AUDIT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `ATT_PHASE10_SUPABASE_ACCEPTANCE.md`  
**Classification:** `VERIFIED LIVE` / `BLOCKED`  
**Audit Timestamp:** 2026-11-29T15:07:00+05:30  
**Cloud Database Verdict:** **NO-GO** (Production Cloud Connectivity Blocked by RLS)

---

## 1. OBJECTIVE & AUDIT SCOPE

This audit evaluated the live cloud integration between ATT 2.0 and the remote Supabase PostgreSQL infrastructure. The objective was to determine whether the remote database is accessible, whether its relational schemas are intact, and whether public production deployment can proceed using the managed cloud database.

---

## 2. LIVE SUPABASE REST PROBE (`VERIFIED LIVE`)

A direct HTTPS probe was executed against the configured Supabase PostgREST endpoint using the institutional project credentials:

### Execution Details
- **Target URL:** `https://azoiygfwfipcyceyxgkq.supabase.co/rest/v1/departments?select=id&limit=1`
- **Method:** `GET`
- **Headers:**
  - `apikey`: `<SUPABASE_ANON_KEY>`
  - `Authorization`: `Bearer <SUPABASE_ANON_KEY>`
  - `Content-Type`: `application/json`

### Empirical Output
```json
HTTP/1.1 403 Forbidden
Content-Type: application/json; charset=utf-8
Transfer-Encoding: chunked
Connection: keep-alive
Date: Sun, 29 Nov 2026 09:32:00 GMT
Server: cloudflare

{
  "code": "42501",
  "details": null,
  "hint": null,
  "message": "Request to GET /rest/v1/departments on azoiygfwfipcyceyxgkq.supabase.co not allowed by policy"
}
```

### Analysis of the HTTP 403 Response
1. **Network Reachability:** The Supabase host `azoiygfwfipcyceyxgkq.supabase.co` is online, responsive, and properly TLS-terminated.
2. **PostgREST Status:** The PostgREST API gateway is operational and successfully routed the query to PostgreSQL.
3. **PostgreSQL Error Code:** Error code `42501` represents `insufficient_privilege` in PostgreSQL standard dialect.
4. **Root Cause:** Row Level Security (RLS) is enabled on the `departments` table in the remote database, but no permissive policy (e.g., `CREATE POLICY "Allow authenticated read" ON departments FOR SELECT TO authenticated USING (true);`) exists for the role presenting the token.

---

## 3. RELATIONAL DDL AUDIT & CLOUD SCHEMA READINESS

The project codebase defines 21 core relational tables in `database/schema.sql` and `ATT_PHASE2_DATABASE_SCHEMA.sql`:

1. `departments`: Institutional academic departments.
2. `programs`: Degree programs (B.Tech CSE, AI&DS, BCA, etc.).
3. `academic_years`: Institutional calendar periods.
4. `semesters`: Specific academic terms.
5. `sections`: Cohorts of students within semesters.
6. `buildings`: Physical infrastructure blocks.
7. `rooms`: Classrooms, computer laboratories, and lecture theatres.
8. `room_features`: Special hardware capabilities (projectors, GPU clusters).
9. `time_slots`: Master schedule periods (08:30 - 16:30).
10. `faculty`: Faculty profiles, designations, and workload caps.
11. `subjects`: Course master data, lecture/lab credit weights.
12. `faculty_subject_assignments`: Faculty-to-course mapping matrix.
13. `faculty_availability`: Time-slot restriction matrices.
14. `faculty_preferences`: Preferred teaching windows.
15. `timetables`: Timetable metadata and container records.
16. `timetable_versions`: Versioning control with draft/approved states.
17. `timetable_entries`: Curricular session coordinates (Day, Slot, Room, Faculty, Subject).
18. `timetable_conflicts`: Audit logs of detected overlaps or violations.
19. `profiles`: User account extensions and authentication references.
20. `audit_logs`: Immutable tracking of administrative modifications.
21. `system_settings`: Global constraint weights and campus policies.

The DDL definitions adhere to third normal form (3NF), enforce cascading foreign key constraints, and include indexing across frequently queried foreign keys (`faculty_id`, `section_id`, `room_id`).

---

## 4. ROW LEVEL SECURITY (RLS) LEAST-PRIVILEGE AUDIT

In zero-trust architecture, backend service accounts must operate with least privilege rather than bypassing security via unchecked administrative tokens.

### Identified Gap
The remote Supabase instance was created with default security restrictions where all tables deny read/write requests unless explicit RLS policies are applied. Because the migration script has not yet been executed in the Supabase SQL editor by the designated DBA, PostgREST blocks all application traffic with HTTP 403.

### Remediation Script Available
An idempotent, least-privilege SQL script is authored and documented in `ATT_POSTGRESQL_RLS_AUDIT.md`. It creates:
- Read access for authenticated students and faculty on timetable entries and academic entities.
- Write access restricted strictly to administrators and HODs.
- Immutable append-only permissions on audit logs.

### Why Antigravity Did Not Automatically Execute the Remote Migration
Per zero-trust guidelines and strict project constraints:
> *"Do not modify production DNS, Supabase settings, or institutional infrastructure without explicit authorization. Never grant broad access to anonymous users to resolve HTTP 403 errors."*

Automated modification of production cloud databases from development environments without human DBA oversight violates institutional security policy. The migration must be reviewed and executed by the authorized campus DBA.

---

## 5. SUPABASE ACCEPTANCE DECISION & NEXT ACTIONS

### Decision
**Public Cloud Acceptance: NO-GO (`BLOCKED`)**

Cloud deployment cannot be authorized while PostgREST returns HTTP 403.

### Action Plan for Institutional DBA
1. Log in to the Supabase Cloud Management Console at `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq`.
2. Open the **SQL Editor**.
3. Load and execute the migration script from `D:\ATT\ATT_POSTGRESQL_RLS_AUDIT.md`.
4. Run `python scripts/test_live_supabase_rest.py` to confirm that the endpoint returns `HTTP 200 OK` with department records.
5. Notify the release team to clear blocker `BLK-01`.
