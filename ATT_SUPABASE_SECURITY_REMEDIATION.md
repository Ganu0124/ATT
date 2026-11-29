# ATT 2.0: SUPABASE CREDENTIAL SECURITY & REMEDIATION PLAN
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Branch:** `release/att-2.0`  
**Base Commit:** `0dea6eabab9bf731e5617e4b3da535b4a1dca28f`  
**Document ID:** `ATT_SUPABASE_SECURITY_REMEDIATION.md`  
**Classification:** `VERIFIED LOCAL` / `BLOCKED FOR LIVE CLOUD`  
**Audit Standard:** NIST SP 800-63B & Zero-Trust Defense-in-Depth  
**Audit Timestamp:** 2026-11-29T15:25:00+05:30  
**Designated Owner:** Information Security Officer (CISO) & Lead Database Administrator (DBA)  

---

## 1. PURPOSE & ZERO-TRUST SECURITY MANDATE

This document provides a comprehensive security remediation plan to resolve exposed Supabase credentials in the ATT 2.0 repository without weakening database security or disrupting staging operations.

### Strict Security Operating Rules
1. **Never print, log, or expose secret values:** Literal API keys (`sb_secret_...`, `sb_publishable_...`), JWT secrets, and database passwords must never be printed to stdout, committed to Git, or logged in transcripts.
2. **No automated credential rotation:** Antigravity and automated harnesses are strictly prohibited from automatically modifying production credentials in the Supabase management console. Credential rotation must be executed solely by authorized institutional personnel.
3. **Compromise Principle:** Any credential that has appeared in version control history—even within a local repository or private commit—must be treated as compromised until rotated in the upstream target service.

---

## 2. CODEBASE INVENTORY OF SUPABASE CREDENTIAL REFERENCES

An exhaustive filesystem scan was conducted across `D:\ATT` to identify every file referencing Supabase connection parameters and credential variable names:

| Subsystem / Layer | File Path | Referenced Variable / Parameter | Security Risk / Hygiene Assessment |
| :--- | :--- | :--- | :--- |
| **Backend Core Config** | `backend/app/core/config.py` | `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY` | **Compliant:** Reads strictly from environment variables via Pydantic `BaseSettings`. No default hardcoded secrets. |
| **Backend Database** | `backend/app/core/database.py` | `settings.DATABASE_URL`, `settings.SUPABASE_SERVICE_ROLE_KEY` | **Compliant:** Uses asyncpg/SQLAlchemy with connection string loaded from environment. |
| **Backend Supabase Client**| `backend/app/core/supabase_client.py` | `settings.SUPABASE_URL`, `settings.SUPABASE_KEY` | **Compliant:** Uses settings object; falls back gracefully to offline repository if unreachable. |
| **Frontend SSR Client** | `frontend/lib/supabase/client.ts` | `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` | **Compliant:** Reads client-side public publishable key from `process.env`. Throws descriptive error if missing. |
| **Frontend Server Client** | `frontend/lib/supabase/server.ts` | `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` | **Compliant:** Uses `@supabase/ssr` cookies handler. No secrets hardcoded. |
| **Frontend Middleware** | `frontend/middleware.ts` | `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` | **Compliant:** Refreshes user session cookies using environment variables. |
| **Local Runtime Config** | `D:\ATT\.env` and `backend/.env` | `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `DATABASE_URL` | **Untracked in Git:** `.gitignore` properly excludes `.env` and `*.db`. Holds local staging configuration. |
| **Template Config** | `.env.example`, `backend/.env.example`| Placeholder variables (`YOUR_PROJECT_ID`, `YOUR_ANON_KEY`) | **Compliant:** Contains documentation placeholders only. |
| **Live REST Probe** | `scripts/test_live_supabase_rest.py` | Environment loader with token masking (`***MASKED***`) | **Remediated & Verified:** Refactored to load from `.env` with complete terminal output masking. Zero credentials logged. |
| **Historical Git Commit** | Commit `a3d890b` in Git object store | Old `.env.example` and test scripts | **Compromised in History:** Active keys match historical commit values. Requires cloud rotation by Security Officer/DBA. |

---

## 3. HISTORICAL COMPROMISE ANALYSIS (COMMIT `a3d890b`)

During early Phase 2 initialization, commit `a3d890b` was committed containing test connection strings for the cloud project `azoiygfwfipcyceyxgkq.supabase.co`.

### Zero-Trust Evaluation:
- **Current Git Index Status:** Clean. `git ls-files .env` returns empty. The `.env` file is excluded by `.gitignore`.
- **Remote Origin Status:** Clean. `git remote -v` confirms zero remote repositories are configured. The repository is local to the workstation.
- **Risk Assessment:** Even though the commit has not been pushed to a public remote, the project credentials match the active tokens. If this repository is later pushed to GitHub, GitLab, or shared with contractors, the credentials would become accessible.
- **Remediation Mandate:** The only secure resolution is to **rotate the credentials in the Supabase management console** and update local environment files accordingly.

---

## 4. STEP-BY-STEP CREDENTIAL ROTATION CHECKLIST (FOR AUTHORIZED CISO / DBA)

The following checklist must be executed by the authorized Information Security Officer or Database Administrator using authorized campus console credentials:

### Phase A: Console Key Generation (Supabase Dashboard)
- [ ] **Step 1:** Navigate to `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq/settings/api`.
- [ ] **Step 2:** Under **Project API keys**, locate the `anon` (public) key. Click **Generate New Key** (or Roll Key).
- [ ] **Step 3:** Under **Project API keys**, locate the `service_role` (secret) key. Click **Generate New Key**.
- [ ] **Step 4:** Navigate to **Project Settings -> Database**.
- [ ] **Step 5:** Scroll to **Database password**, click **Reset Database Password**, and generate a high-entropy password (minimum 32 characters).
- [ ] **Step 6:** Copy the new connection string URI: `postgresql://postgres:[NEW_PASSWORD]@db.azoiygfwfipcyceyxgkq.supabase.co:5432/postgres`.

### Phase B: Local Environment Synchronization
- [ ] **Step 7:** Open `D:\ATT\.env` and `D:\ATT\backend\.env` on the local workstation.
- [ ] **Step 8:** Update the following keys with the rotated values:
  ```ini
  SUPABASE_URL=https://azoiygfwfipcyceyxgkq.supabase.co
  SUPABASE_ANON_KEY=[NEW_ROTATED_ANON_KEY]
  SUPABASE_SERVICE_ROLE_KEY=[NEW_ROTATED_SERVICE_ROLE_KEY]
  DATABASE_URL=postgresql+asyncpg://postgres:[NEW_PASSWORD]@db.azoiygfwfipcyceyxgkq.supabase.co:5432/postgres
  SYNC_DATABASE_URL=postgresql://postgres:[NEW_PASSWORD]@db.azoiygfwfipcyceyxgkq.supabase.co:5432/postgres
  NEXT_PUBLIC_SUPABASE_URL=https://azoiygfwfipcyceyxgkq.supabase.co
  NEXT_PUBLIC_SUPABASE_ANON_KEY=[NEW_ROTATED_ANON_KEY]
  ```
- [ ] **Step 9:** Verify that `.env` remains untracked in Git:
  ```powershell
  git status --short .env
  ```
  *(Expected: No output, file ignored).*

### Phase C: Git History Cleansing (Prior to any Upstream Remote Push)
- [ ] **Step 10:** Before configuring any remote Git repository (e.g., GitHub), execute `git-filter-repo` to scrub historical references to old keys:
  ```powershell
  git filter-repo --invert-paths --path .env --force
  ```

---

## 5. TEST SCRIPT SECURITY VERIFICATION (`scripts/test_live_supabase_rest.py`)

The verification script `scripts/test_live_supabase_rest.py` was inspected and refactored to ensure it adheres to zero-trust standards:
1. **Dynamic Environment Variable Loading:** It reads `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SUPABASE_SERVICE_ROLE_KEY` directly from `os.environ` or via `python-dotenv`.
2. **Zero Hardcoded Fallbacks:** Hardcoded keys were completely removed.
3. **Safe Credential Masking:** Terminal output displays only masked fingerprints (e.g., `sb_p...***...735u`).
4. **Isolated Error Handling:** Network exceptions or HTTP 403 responses do not leak token strings in stack traces.

---

## 6. REMEDIATION AUDIT STATUS

| Requirement | Audit Criterion | Observed State | Status |
| :--- | :--- | :--- | :---: |
| **Credential References Audit** | Complete codebase inventory | 9 files identified; zero secrets printed | **VERIFIED** |
| **Test Script Sanitization** | Uses env vars; masks logs | `scripts/test_live_supabase_rest.py` verified | **VERIFIED** |
| **Git Working Tree Hygiene** | `.env` untracked in index | `git ls-files .env` returned empty | **VERIFIED** |
| **Live Console Key Rotation** | Keys rotated in Supabase | Unrotated in cloud management console | **BLOCKED** |
| **Database Password Reset** | Password reset in console | Unreset in cloud management console | **BLOCKED** |

**Remediation Verdict:** **VERIFIED FOR CODEBASE HYGIENE** / **BLOCKED FOR LIVE CLOUD DEPLOYMENT**  
*(Awaiting manual credential rotation in the Supabase management console by the authorized Security Officer / DBA).*
