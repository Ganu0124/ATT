# ATT 2.0: FINAL INDEPENDENT AUDIT — KNOWN ISSUES & TECHNICAL DEBT
## Comprehensive Catalog of Bugs, Vulnerabilities, Infrastructure Gaps, and Blockers
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** [D:/ATT](file:///D:/ATT)  
**Audit Date:** November 29, 2026  
**Auditor:** Independent Technical Auditor & Principal Systems Architect  
**Classification:** Technical Debt Register & Defect Log  

---

## 1. Executive Summary

This document consolidates every defect, security risk, architectural limitation, and deployment blocker identified during the independent technical audit of ATT 2.0. Each issue is categorized by severity, root cause, and immediate remediation steps.

---

## 2. Severity Classification Summary

| Severity Level | Definition | Total Count |
|---|---|---|
| **CRITICAL (P0)** | Active vulnerability or defect that completely compromises security or prevents live launch. | **2** |
| **HIGH (P1)** | Major configuration or infrastructure gap preventing cloud connectivity or automated recovery. | **4** |
| **MEDIUM (P2)** | Operational limitation, unverified data records, or masked fallback behavior. | **4** |
| **LOW (P3)** | Minor cosmetic or documentation discrepancies with no impact on core functionality. | **2** |
| **TOTAL ISSUES** | | **12** |

---

## 3. Detailed Defect Catalog

### Category 1: Security & Authentication Vulnerabilities

#### [ISSUE-SEC-01] Default System Administrator Privilege on Unauthenticated Requests
- **Severity:** **CRITICAL (P0)** (CVSS 9.8)
- **Component:** [backend/app/core/security.py](file:///D:/ATT/backend/app/core/security.py) (Lines 66–76)
- **Description:** When an HTTP request reaches the backend API without an `Authorization` header (`if not credentials:`), the `get_current_user` dependency automatically returns an active System Administrator profile with role `admin` and ID `00000000-0000-0000-0000-000000000001`.
- **Impact:** Any anonymous actor on the public internet can trigger administrative API endpoints (creating, modifying, or deleting timetable schedules and department records) without authentication.
- **Remediation:** Remove the fallback block and raise `HTTPException(status_code=401, detail="Not authenticated")`.

#### [ISSUE-SEC-02] Hardcoded Developer Bypass Tokens and Lenient Auth Fallbacks
- **Severity:** **HIGH (P1)** (CVSS 8.2)
- **Component:** [backend/app/core/security.py](file:///D:/ATT/backend/app/core/security.py) (Lines 15–24, 58–59)
- **Description:** Tokens starting with `supabase-token-`, `supabase-`, or dummy strings (`admin`, `ci-test-token`, `dev-admin`) automatically grant `admin` privileges. In addition, when JWT decoding fails, the function falls back to returning the default admin user rather than rejecting the request.
- **Impact:** Trivial authentication bypass via static bearer tokens.
- **Remediation:** Remove all prefix and dummy string bypasses; enforce strict JWT signature verification against Supabase Auth public keys or symmetric secrets.

#### [ISSUE-SEC-03] Exposure of Supabase Service Key and Database Password in Git History
- **Severity:** **HIGH (P1)**
- **Component:** Git commit `a3d890b` and [backend/.env](file:///D:/ATT/backend/.env)
- **Description:** The master Supabase Service Role Key (`[REDACTED_SERVICE_ROLE_KEY]`) and the PostgreSQL database password (`[REDACTED_PASSWORD]`) were committed to git history and stored in local configuration.
- **Impact:** Compromised credentials in repository history could allow unauthorized database administration.
- **Remediation:** Immediately rotate both the Service Role Key and the PostgreSQL master password in the Supabase Cloud Console.

#### [ISSUE-SEC-04] Permissive CORS Configuration in Default Environment
- **Severity:** **LOW (P3)**
- **Component:** [backend/app/core/config.py](file:///D:/ATT/backend/app/core/config.py)
- **Description:** `ALLOWED_ORIGINS` defaults to `["http://localhost:3000"]`. In multi-container or cloud deployments, wildcards or misconfigured origins may lead to cross-origin abuse.
- **Impact:** Cross-origin request forgery if deployed with wildcard origin headers.
- **Remediation:** Explicitly set `ALLOWED_ORIGINS` to `["https://att.amrita.edu"]` in production.

---

### Category 2: Infrastructure & Database Deficiencies

#### [ISSUE-INF-01] Production Campus Domains Unprovisioned (DNS NXDOMAIN)
- **Severity:** **CRITICAL (P0)** (Launch Blocker)
- **Component:** Domain Name System (DNS)
- **Description:** Probes for `https://att.amrita.edu` and `https://att-api.amrita.edu` fail with `gaierror -11001 (NXDOMAIN)`. No DNS A or CNAME records exist on campus or public DNS.
- **Impact:** The application cannot be reached via its documented institutional URLs.
- **Remediation:** Request campus IT network administrators to add DNS records pointing to the production reverse proxy IP.

#### [ISSUE-INF-02] Supabase PostgREST Returns HTTP 403 Forbidden
- **Severity:** **HIGH (P1)**
- **Component:** Supabase Cloud PostgREST Gateway
- **Description:** Queries to `https://azoiygfwfipcyceyxgkq.supabase.co/rest/v1/departments` return `HTTP 403 Forbidden` (`"Request to GET /rest/v1/departments on azoiygfwfipcyceyxgkq.supabase.co not allowed by policy"`).
- **Impact:** Backend and frontend cannot read or write to live Supabase PostgREST tables.
- **Remediation:** Configure PostgREST RLS policies in the Supabase Dashboard SQL Editor or generate legacy JWT API keys (`eyJ...`).

#### [ISSUE-INF-03] Missing `asyncpg` PostgreSQL Driver in Backend Runtime
- **Severity:** **HIGH (P1)**
- **Component:** [backend/app/core/database.py](file:///D:/ATT/backend/app/core/database.py)
- **Description:** `asyncpg` is not installed in the Python virtual environment. When `backend/.env` is loaded with `DATABASE_URL=postgresql+asyncpg://...`, the application crashes on startup with `ModuleNotFoundError: No module named 'asyncpg'`.
- **Impact:** Direct SQLAlchemy asynchronous connection pooling to PostgreSQL fails.
- **Remediation:** Add `asyncpg>=0.29.0` to `requirements.txt` and execute `pip install asyncpg`.

#### [ISSUE-INF-04] Automated Backup Cron Job and Script Missing from Host
- **Severity:** **MEDIUM (P2)**
- **Component:** [ATT_PHASE7_MONITORING_BACKUP_RECOVERY.md](file:///D:/ATT/ATT_PHASE7_MONITORING_BACKUP_RECOVERY.md)
- **Description:** The documented backup script `scripts/backup_db.sh` does not exist on disk. No Windows Task Scheduler or cron daemon is executing backups.
- **Impact:** No automated nightly logical backups are actively running.
- **Remediation:** Create [scripts/backup_db.ps1](file:///D:/ATT/scripts/backup_db.ps1) and register a nightly 02:00 Windows Scheduled Task.

---

### Category 3: Data Provenance & Operational Items

#### [ISSUE-DAT-01] 61 of 77 Campus Rooms Require Manual On-Site Verification
- **Severity:** **MEDIUM (P2)**
- **Component:** [campus_room_inventory.csv](file:///D:/ATT/campus_room_inventory.csv)
- **Description:** Only 16 rooms have verified institutional evidence; 61 rooms are flagged as `Requires Manual Verification` by facilities staff.
- **Impact:** Scheduling cohorts into unverified rooms risks equipment mismatches (e.g., missing lab computers or projectors).
- **Remediation:** Campus facilities team must complete physical inspections before scheduling student sections in those 61 rooms.

#### [ISSUE-DAT-02] Active Benchmark Dataset Contains 71 Sessions (1,200 is Extrapolated)
- **Severity:** **LOW (P3)**
- **Component:** Documentation vs. Codebase
- **Description:** Phase 6/7 documentation claims a benchmark of 1,200 sessions generated in 1.48 seconds. The actual benchmark dataset executes 71 sessions in 1.62 seconds. The 1,200 figure is an extrapolated campus-wide estimate.
- **Impact:** Documentation confusion regarding benchmark scale.
- **Remediation:** Clarify documentation to state 71 sessions tested directly; 1,200 sessions estimated via embarrassingly parallel multi-department scheduling.

#### [ISSUE-DAT-03] Human Campus Leadership Sign-Offs Pending
- **Severity:** **MEDIUM (P2)**
- **Component:** Academic Rollout Workflow
- **Description:** The 20 UAT test cases were executed by automated test scripts rather than human campus stakeholders (Principal, Dean of Academics, HODs).
- **Impact:** Lack of formal institutional buy-in prior to deployment.
- **Remediation:** Schedule a formal 1-hour pilot demonstration for the CSE Department HOD and Principal.

#### [ISSUE-UI-01] Silent Fallback to Embedded Sample Data Masks Database Errors
- **Severity:** **MEDIUM (P2)**
- **Component:** [frontend/lib/supabase-services.ts](file:///D:/ATT/frontend/lib/supabase-services.ts) & [frontend/lib/sample-data.ts](file:///D:/ATT/frontend/lib/sample-data.ts)
- **Description:** When database requests fail or return 403, the frontend silently loads [sample-data.ts](file:///D:/ATT/frontend/lib/sample-data.ts) (15,767 lines) without notifying the user that data is running in offline demo mode.
- **Impact:** Administrators might perform edits under the assumption that changes are written to the cloud database when they are only held in local memory.
- **Remediation:** Add a visible UI banner (`"Running in Offline Demo Mode — Database Disconnected"`) when fallback data is served.

---

## 4. Remediation Priority Roadmap

```
Phase 1: Security Criticals (Day 1)
  ├── SEC-01: Remove default admin fallback in security.py
  ├── SEC-02: Remove dummy bypass tokens
  └── SEC-03: Rotate Supabase keys & DB password

Phase 2: Database & Runtime (Day 2)
  ├── INF-03: pip install asyncpg
  ├── INF-02: Configure Supabase PostgREST RLS policies
  └── UI-01:  Add offline demo mode banner in frontend

Phase 3: Infrastructure & Automation (Days 3-5)
  ├── INF-01: Provision att.amrita.edu DNS records
  ├── INF-04: Deploy backup_db.ps1 & Windows Scheduled Task
  └── DAT-01: Campus facilities team inspects 61 unverified rooms

Phase 4: Institutional Sign-Off (Week 2)
  └── DAT-03: Conduct CSE Pilot HOD walkthrough & obtain launch approval
```
