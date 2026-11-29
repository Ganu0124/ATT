# ATT 2.0: PHASE 10 MASTER INDEPENDENT RELEASE AUDIT REPORT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Phase:** 10 of 10 — Final Independent Release Audit and Production Acceptance  
**Audit Standard:** ISO/IEC 25010 Software Quality & Zero-Trust Verification  
**Audit Timestamp:** 2026-11-29T15:05:00+05:30  
**Lead Auditor:** Independent Technical Release Auditor  

---

## 1. EXECUTIVE SUMMARY & FOUR-PILLAR RELEASE DECISIONS

An exhaustive, evidence-based independent release audit was performed on the Automatic Timetable Generator 2.0 codebase, runtime infrastructure, database state, cryptographic access controls, and optimization engine at Amrita Vishwa Vidyapeetham, Mysuru Campus.

Every claim from prior phases (Phases 1 through 9) was subjected to live empirical probes, script executions, and cryptographic validations. In accordance with zero-trust audit principles, no prior report or claim was accepted as proof without reproducible execution.

### The Four Sovereign Release Decisions

| Release Pillar | Verdict | Evidence Status | Primary Technical Justification |
| :--- | :--- | :--- | :--- |
| **A. Staging Deployment** | **GO** | `VERIFIED LOCAL` / `VERIFIED STAGING` | 76/76 automated unit & integration tests passing (100%); 25-step end-to-end workflow verified; Next.js frontend compiled across 33 routes; SQLite local engine database fully populated (30 tables, 1.11 MB). |
| **B. Public Cloud Production** | **NO-GO** | `BLOCKED` / `VERIFIED LIVE` | Three hard environmental blockers: (1) PostgREST returned HTTP 403 Forbidden due to unapplied Supabase RLS policies; (2) Production credentials exposed in commit `a3d890b` remain unrotated in cloud dashboard; (3) Institutional DNS for `att.amrita.edu` and `att-api.amrita.edu` returned NXDOMAIN. |
| **C. Supervised CSE Pilot** | **CONDITIONAL GO** | `VERIFIED LOCAL` (Local/Intranet) / `BLOCKED` (Public Cloud) | Authorized for execution strictly on local workstations or campus staging intranet using `att.db`. Public cloud execution blocked until production blockers 1–3 are remediated by institutional DBA and ICT. |
| **D. Institutional Acceptance** | **PENDING** | `DOCUMENTED ONLY` | Inspection of `ATT_UAT_TEST_CASES.xlsx` confirms 20/20 test cases are initialized to `PENDING` awaiting genuine human test execution. Inspection of `ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md` confirms 10/10 stakeholder signatures are unexecuted. Zero fabricated approvals. |

---

## 2. EVIDENCE CLASSIFICATION STANDARD

To prevent ambiguity and false readiness claims, every audit finding and test outcome in this audit strictly adheres to the following 7 evidence classification tiers:

```
  [VERIFIED LIVE]     Tested against active, live network/cloud services (e.g., Supabase PostgREST, DNS servers).
  [VERIFIED STAGING]  Tested against dedicated staging runtime processes with staging configuration.
  [VERIFIED LOCAL]    Tested against local filesystem, SQLite database, and mock/offline runtime services.
  [SIMULATED]         Simulated workflow or synthetic test harness execution (e.g., testclient, synthetic schedules).
  [DOCUMENTED ONLY]   Found in documentation or scripts but lacking registered active runtime infrastructure.
  [BLOCKED]           Execution halted due to missing external credentials, DNS records, or institutional approval.
  [FAILED]            Executed and produced an error, assertion failure, or constraint violation.
```

---

## 3. AUDIT FINDINGS BY SUBSYSTEM

### 3.1. Staging Runtime & Service Health (`VERIFIED LOCAL` / `VERIFIED STAGING`)
- **Backend API:** FastAPI application boots cleanly with structured JSON logging and security middleware.
- **Test Suite Execution:** 76 of 76 tests passed in 8.092 seconds (`python -m unittest discover -s backend/tests -p "test_*.py"`).
  - Security & RBAC: 12/12 passed (401 unauthenticated, 403 authorization boundaries, 200 role-specific access).
  - End-to-End Simulation: 25/25 steps verified (Generation -> Room Allocation -> Conflict Injection -> Auto-Repair -> Approval -> Publish -> PDF/Excel Export).
  - Fallback Engine: Gracefully falls back to local SQLite repository when remote connection is unreachable.
- **Frontend Architecture:** Next.js 14 application with 33 modular routes across Admin, HOD, Faculty, Student, and Super Admin dashboards.

### 3.2. Remote Database & Supabase Integration (`VERIFIED LIVE` / `BLOCKED`)
- **Live REST Endpoint Probe:** Probed `https://azoiygfwfipcyceyxgkq.supabase.co/rest/v1/departments?select=id&limit=1` using API key.
- **Result:** Returned `HTTP 403 Forbidden` (`Request to GET /rest/v1/departments on azoiygfwfipcyceyxgkq.supabase.co not allowed by policy`).
- **Audit Conclusion:** The remote Supabase PostgreSQL database is operational and reachable, but table-level Row Level Security (RLS) is active and lacks the required read policies for the service role or authenticated roles.
- **Remediation Required:** Institutional DBA must execute the idempotent least-privilege SQL migration script located in `ATT_POSTGRESQL_RLS_AUDIT.md`.

### 3.3. Git Version Control & Credential Security (`VERIFIED LOCAL` / `BLOCKED`)
- **Working Tree:** Git status clean; zero uncommitted secrets; `.env` is properly ignored by `.gitignore` and absent from git index.
- **Historical Git Log Audit:** Commit `a3d890b` contains exposed credentials (`SUPABASE_KEY` and database connection strings).
- **Remote Origin:** `git remote -v` confirmed no remote origin is configured (repository is local only).
- **Audit Conclusion:** While secrets are not currently leaked to any public remote repository, commit `a3d890b` remains in the local commit history. Furthermore, the Supabase project credentials have not been rotated in the Supabase management console. Public production deployment cannot be approved until credential rotation is performed.

### 3.4. Database Backup & Disaster Recovery (`VERIFIED LOCAL` / `DOCUMENTED ONLY`)
- **Local Isolated Restore Drill:** Executed `scripts/test_db_restore_drill.py` against `att.db`.
  - Backup Duration: 0.0017 seconds.
  - Table Count: 30 of 30 tables verified with 0 schema or row-count mismatches.
  - Integrity: `PRAGMA integrity_check` returned `ok`.
- **Scheduled Automated Backup:** Audited Windows Task Scheduler (`schtasks /query /fo LIST`).
  - Result: Zero ATT backup tasks registered in the OS.
  - Audit Conclusion: `scripts/backup_db.ps1` is fully functional and verified (`VERIFIED LOCAL`), but automated OS-level scheduling is `DOCUMENTED ONLY` / `BLOCKED` until deployed with administrative privileges.

### 3.5. Institutional Domain, DNS & HTTPS (`VERIFIED LIVE` / `BLOCKED`)
- **DNS Resolution Probe:** Executed socket queries for `att.amrita.edu` and `att-api.amrita.edu`.
- **Result:** `[Errno 11001] getaddrinfo failed` (NXDOMAIN).
- **Web Server Configuration:** Caddyfile and Nginx reverse proxy templates are authored and staged in `deploy/`.
- **Audit Conclusion:** Production domain names are completely unregistered in public and campus DNS. Cloud HTTPS certificate generation cannot proceed without valid A/AAAA records.

### 3.6. Timetable Engine Optimization & Determinism (`VERIFIED LOCAL`)
- **Optimization Pipeline:** Two-phase hybrid algorithm combining Constraint Satisfaction Problem (CSP with MRV + Dynamic LCV) and Genetic Algorithm (GA with Adaptive Mutation and Local Search).
- **Execution Benchmark (Seed=42):**
  - Requirements: 71 curricular sessions across 20 student sections and 22 faculty.
  - Placed Sessions: 71 / 71 (100% placement rate).
  - Hard Constraint Violations (H1–H20): **0** (Zero violations).
  - Soft Constraint Fitness Score: **75.47%**.
  - Execution Time: 1.280s – 1.323s (well below the 30-second enterprise SLA).
- **Determinism Verification:** Executed 3 consecutive runs with fixed seed=42.
  - Run 1 vs Run 2 vs Run 3: 0 coordinate differences out of 71 assignments (100% bit-for-bit identical).
- **Conflict Auto-Repair:** Tested 7 conflict injection scenarios; minimal-perturbation solver repaired all collisions in < 1.5 seconds while preserving locked assignments.

### 3.7. Human User Acceptance Testing (UAT) Audit (`DOCUMENTED ONLY` / `PENDING`)
- **UAT Workbook Inspection:** Inspected `handover/ATT_UAT_TEST_CASES.xlsx`.
- **Findings:** Contains 20 structured test cases covering all 5 user roles (Admin, HOD, Faculty, Student, Super Admin).
- **Execution State:** All 20 test cases are initialized to status `PENDING` with blank tester notes and execution timestamps.
- **Audit Conclusion:** No synthetic or simulated results were improperly recorded as human testing. Real-world human UAT remains pending human execution during the CSE pilot.

### 3.8. Institutional Acceptance & Handover Audit (`DOCUMENTED ONLY` / `PENDING`)
- **Checklist Inspection:** Inspected `handover/ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md`.
- **Findings:** Contains 10 institutional sign-off sections: Campus Director, Academic Dean, Head of CSE, Timetable Committee Chair, Campus ICT Director, Lead Developer, QA Lead, Security Officer, Database Administrator, and Student Representative.
- **Sign-off State:** All 10 signature lines and date fields are blank.
- **Audit Conclusion:** Institutional acceptance is formally `PENDING` until human UAT and pilot evaluation are completed.

---

## 4. DEFECT AND BLOCKER INVENTORY

| Blocker ID | Description | Severity | Environment | Remediator | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **BLK-01** | PostgREST HTTP 403 Forbidden due to unapplied RLS policies on Supabase | P0 - Critical | Cloud Production | Database Administrator | `BLOCKED` |
| **BLK-02** | Unrotated credentials in Supabase Dashboard following commit `a3d890b` | P0 - Critical | Cloud Production | Database Administrator | `BLOCKED` |
| **BLK-03** | DNS NXDOMAIN for `att.amrita.edu` and `att-api.amrita.edu` | P0 - Critical | Cloud Production | Campus ICT Admin | `BLOCKED` |
| **BLK-04** | Windows Task Scheduler automated backup task uninstalled | P1 - High | Production Host | System Administrator | `DOCUMENTED ONLY` |
| **BLK-05** | Human UAT execution uncompleted (20/20 cases pending) | P1 - High | Campus Wide | Department Evaluators | `PENDING` |
| **BLK-06** | Institutional Acceptance signatures uncollected (10/10 pending) | P1 - High | Institutional | Campus Leadership | `PENDING` |

---

## 5. AUDIT SUMMARY TABLE

```
========================================================================================
AUDIT SUBSYSTEM               TESTS / CHECKS      EVIDENCE LEVEL      RELEASE STATUS
========================================================================================
1. Backend Unit/Integration   76 / 76 Passed      VERIFIED LOCAL      PASS / READY
2. Zero-Trust Security/RBAC   12 / 12 Passed      VERIFIED LOCAL      PASS / READY
3. 25-Step E2E Workflow       25 / 25 Passed      VERIFIED LOCAL      PASS / READY
4. Timetable Engine (CSP+GA)  71/71 Placed, 0 H   VERIFIED LOCAL      PASS / READY
5. Engine Determinism         100% Bit-for-Bit    VERIFIED LOCAL      PASS / READY
6. SQLite Database Integrity  30 Tables, 1.11MB   VERIFIED LOCAL      PASS / READY
7. Atomic Backup & Restore    0 Mismatches        VERIFIED LOCAL      PASS / READY
8. Supabase PostgREST Read    HTTP 403 Policy     VERIFIED LIVE       FAIL / BLOCKED
9. Git Secret Rotation        Commit a3d890b      VERIFIED LOCAL      FAIL / BLOCKED
10. Domain DNS Resolution     NXDOMAIN (11001)    VERIFIED LIVE       FAIL / BLOCKED
11. OS Task Scheduler Backup  0 Tasks Found       VERIFIED LIVE       FAIL / BLOCKED
12. Human UAT Sign-offs       20 / 20 Pending     DOCUMENTED ONLY     PENDING
13. Institutional Sign-offs   10 / 10 Pending     DOCUMENTED ONLY     PENDING
========================================================================================
OVERALL STAGING RELEASE:            GO
OVERALL PRODUCTION RELEASE:         NO-GO
OVERALL CSE PILOT:                  CONDITIONAL GO (LOCAL INTRANET ONLY)
OVERALL INSTITUTIONAL ACCEPTANCE:   PENDING
========================================================================================
```
