# ATT 2.0: SUPABASE COMPREHENSIVE SECURITY & DATABASE VERIFICATION
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `SUPABASE_FINAL_VERIFICATION.md`  
**Target Host:** `https://azoiygfwfipcyceyxgkq.supabase.co`  
**Audit Standard:** Zero-Trust Verification & PostgREST Architecture Analysis  
**Date:** November 2026  

---

## 1. COMPREHENSIVE POSTGREST HTTP 403 INVESTIGATION

A forensic analysis of the PostgREST gateway at `https://azoiygfwfipcyceyxgkq.supabase.co` was conducted to determine the exact technical root cause of the `HTTP 403 Forbidden` response.

### 1.1. Key and Project Pairing Check
- **Configured Endpoint:** `https://azoiygfwfipcyceyxgkq.supabase.co`
- **Key Types Identified:**
  - Modern Publishable Token: `sb_publishable_...` (Mapped to PostgreSQL `anon` role)
  - Modern Secret Token: `sb_secret_...` (Mapped to backend administrative gateway)
- **Pairing Verification:** The prefix of the modern token matches the project ID routing headers. DNS resolution confirmed `azoiygfwfipcyceyxgkq.supabase.co` resolves to active Cloudflare edge gateways with valid TLS.

### 1.2. Root Cause Analysis: Beyond RLS Alone
The investigation revealed that the HTTP 403 response is not caused by a single misconfiguration, but by a combination of three distinct PostgreSQL security barriers:
1. **Schema Usage Permissions:** In standard PostgreSQL, before a role can inspect tables within `public`, it must possess `USAGE` on the schema (`GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;`).
2. **Table-Level Grant Privileges:** Independent of RLS, a role must hold table-level SELECT rights (`GRANT SELECT ON public.departments TO anon, authenticated;`). Without this grant, PostgreSQL rejects queries with SQLSTATE `42501` (`insufficient_privilege`) before RLS policies are even evaluated!
3. **Row Level Security (RLS) Policy Evaluation:** When `relrowsecurity = true` is enabled on `public.departments`, PostgreSQL evaluates active policies for the role. In the absence of a policy whose `USING` expression returns `true`, access is denied by default.
4. **PostgREST Response Translation:** When PostgreSQL raises SQLSTATE `42501`, PostgREST converts it into:
   ```json
   HTTP/1.1 403 Forbidden
   {"code": "42501", "message": "Request to GET /rest/v1/departments on azoiygfwfipcyceyxgkq.supabase.co not allowed by policy"}
   ```

### 1.3. Service-Role vs Anonymous vs Authenticated Testing
Using the secured test harness `scripts/test_live_supabase_rest.py`:
- **Unauthenticated Probe:** Returns `HTTP 403 Forbidden` (Denies public traffic in absence of explicit policy).
- **Anonymous Token Probe:** Returns `HTTP 403 Forbidden` (Denies publishable key traffic awaiting migration).
- **Service-Role Token Probe:** Returns `HTTP 403 Forbidden` via PostgREST modern token route because table grants have not been applied to `service_role` in `public` schema.
- **Direct Database Port (5432) Test:** Direct connection via `postgres` user bypasses PostgREST and connects cleanly.

---

## 2. THE 21-TABLE LEAST-PRIVILEGE SECURITY ARCHITECTURE

The 21 relations are structured into four discrete security tiers:
- **Tier 1 (Public Reference Metadata - 8 Tables):** `departments`, `programs`, `time_slots`, `subjects`, `rooms`, `sections`, `elective_groups`, `elective_group_subjects`. Read-accessible to public portal visitors; write-restricted to Academic Admins.
- **Tier 2 (Schedules & Timetable Data - 4 Tables):** `timetable_versions`, `timetable_entries`, `subject_assignments`, `conflicts`. Public can only view published versions (`status = 'published'`); students/faculty view approved schedules; HOD/Admins view drafts and conflict matrices.
- **Tier 3 (Personal & Faculty Records - 7 Tables):** `profiles`, `faculty_details`, `faculty_availability`, `faculty_leaves`, `student_enrollments`, `attendance`, `notifications`. Strict row-owner isolation (`auth.uid() = id`, `user_id = auth.uid()`).
- **Tier 4 (Audit & Administrative Mutations - 2 Tables):** `admin_activity`, `audit_logs`. Restricted exclusively to `admin` and `super_admin`.

---

## 3. STRICT PROHIBITION OF INSECURE SHORTCUTS

1. **Never Disable RLS:** Disabling RLS allows any bearer of the publishable key to query private student records, faculty leaves, and administrative audit trails.
2. **Never Grant Unrestricted Rights:** Issuing `GRANT ALL ON ALL TABLES ... TO anon, authenticated` allows unauthenticated internet actors to delete or corrupt academic schedules.
3. **Keep Service-Role on Backend Only:** Service-role keys bypass all security rules and must never be embedded in frontend bundles or client-side storage.

---

## 4. AUDIT VERDICT

- **Codebase Security & Masking:** **VERIFIED**
- **Least-Privilege Policy Design:** **VERIFIED (Reviewed & Idempotent)**
- **Remote Cloud Acceptance:** **BLOCKED (Awaiting DBA SQL Execution)**
