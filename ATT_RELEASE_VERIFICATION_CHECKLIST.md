# ATT 2.0: PRODUCTION RELEASE VERIFICATION CHECKLIST & REMEDIATION MANUAL
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `ATT_RELEASE_VERIFICATION_CHECKLIST.md`  
**Release Candidate Branch:** `release/att-2.0`  
**Base Commit Hash:** `0dea6eabab9bf731e5617e4b3da535b4a1dca28f`  
**Audit Standard:** Zero-Trust Verification & Pre-Deployment Operational Acceptance  
**Status Standard:** `VERIFIED`, `PENDING`, `BLOCKED`, `FAILED`  

---

## 1. PURPOSE & AUDIT BOUNDARIES

This operational checklist defines the exact step-by-step technical procedures, designated institutional owners, execution commands, and expected empirical results required to verify the remediation of all seven release blockers identified in Phase 10 and the Release Freeze.

### Mandatory Zero-Trust Rule:
> *"Do not modify production credentials, apply remote database policies, change campus DNS, or register system tasks automatically without explicit authorization from institutional personnel. Every external remediation must be verified with empirical tests upon completion."*

---

## 2. COMPREHENSIVE BLOCKER VERIFICATION PROTOCOLS

---

### ITEM 1: SUPABASE CREDENTIAL ROTATION (`BLK-REL-01`)
- **Category:** Information Security & Secret Management
- **Identified Defect:** Historical commit `a3d890b` contains literal Supabase API keys and database connection strings. Under NIST SP 800-63B standards, exposed credentials must be rotated.
- **Responsible External Owner:** **Information Security Officer (CISO) / Database Administrator (DBA)**
- **Remediation Procedure (For Authorized Personnel):**
  1. Access the Supabase Cloud Management Console for project `azoiygfwfipcyceyxgkq` at `https://supabase.com/dashboard`.
  2. Navigate to **Project Settings -> API**.
  3. Under Project API keys, click **Generate New API Keys** for both `anon` (public) and `service_role` (secret).
  4. Navigate to **Project Settings -> Database**, scroll to **Database password**, and click **Reset Database Password**.
  5. Copy the newly generated keys and update `D:\ATT\.env` on the staging host.
  6. Confirm that the local Git index does not track `.env` (`git status`).
- **Exact Verification Command:**
  ```powershell
  python scripts/test_live_supabase_rest.py
  ```
- **Expected Verification Output:**
  ```
  Testing Supabase REST Connectivity...
  Target URL: https://azoiygfwfipcyceyxgkq.supabase.co/rest/v1/departments?select=id&limit=1
  Response Status Code: 200 OK (or expected authenticated response with new credentials)
  Zero 401 Unauthorized or Expired Key errors detected.
  ```
- **Current Verification Status:** **BLOCKED** *(Awaiting console action by authorized CISO/DBA)*

---

### ITEM 2: POSTGRESQL ROW LEVEL SECURITY (RLS) ACCESS (`BLK-REL-02`)
- **Category:** Relational Database Security & Access Control
- **Identified Defect:** Live probe returned `HTTP 403 Forbidden` (`code 42501`) because table-level RLS is active on Supabase without permissive role policies for application access.
- **Responsible External Owner:** **Database Administrator (DBA)**
- **Remediation Procedure (For Authorized Personnel):**
  1. Log into the Supabase SQL Editor at `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq/sql`.
  2. Open the idempotent least-privilege script from `D:\ATT\ATT_POSTGRESQL_RLS_AUDIT.md`.
  3. Execute the SQL statements to create read policies for `authenticated` and `anon` users on reference tables (`departments`, `rooms`, `subjects`, `time_slots`) and write policies restricted to `admin` / `hod`.
- **Exact Verification Command:**
  ```powershell
  python -c "import os, httpx, dotenv; dotenv.load_dotenv(); url = f'{os.getenv(\"SUPABASE_URL\")}/rest/v1/departments?select=id,name&limit=6'; headers = {'apikey': os.getenv('SUPABASE_ANON_KEY'), 'Authorization': f'Bearer {os.getenv(\"SUPABASE_ANON_KEY\")}'}; res = httpx.get(url, headers=headers); print(f'Status: {res.status_code}'); print(res.json())"
  ```
- **Expected Verification Output:**
  ```
  Status: 200
  [{'id': 'dept-cse', 'name': 'Computer Science & Engineering'}, {'id': 'dept-aids', 'name': 'AI & Data Science'}, ...]
  ```
- **Current Verification Status:** **BLOCKED** *(Awaiting SQL execution by DBA in Supabase console)*

---

### ITEM 3: INSTITUTIONAL DOMAIN, DNS & HTTPS PROVISIONING (`BLK-REL-03`)
- **Category:** Network Infrastructure & Public Routing
- **Identified Defect:** Domain names `att.amrita.edu` and `att-api.amrita.edu` failed socket lookup with `[Errno 11001] getaddrinfo failed` (NXDOMAIN).
- **Responsible External Owner:** **Campus ICT Directorate / Network Administrator**
- **Remediation Procedure (For Authorized Personnel):**
  1. Access the authoritative DNS server for `amrita.edu`.
  2. Add an `A` record for `att.amrita.edu` pointing to the public IP of the campus edge router / reverse proxy.
  3. Add an `A` record for `att-api.amrita.edu` pointing to the public IP of the campus edge router / reverse proxy.
  4. Ensure TCP Port 80 and TCP Port 443 are forwarded through the institutional firewall to the production host.
  5. Start Caddy or Nginx reverse proxy using the staged templates in `D:\ATT\deploy\`.
- **Exact Verification Command:**
  ```powershell
  python -c "import socket; print('att.amrita.edu ->', socket.gethostbyname('att.amrita.edu')); print('att-api.amrita.edu ->', socket.gethostbyname('att-api.amrita.edu'))"
  ```
- **Expected Verification Output:**
  ```
  att.amrita.edu -> 117.x.x.x (or valid institutional IP)
  att-api.amrita.edu -> 117.x.x.x (or valid institutional IP)
  Zero getaddrinfo errors.
  ```
- **Current Verification Status:** **BLOCKED** *(Awaiting DNS zone entry by Campus ICT)*

---

### ITEM 4: AUTOMATED DAILY BACKUP SCHEDULING (`BLK-REL-04`)
- **Category:** Disaster Recovery & Operational Automation
- **Identified Defect:** `scripts/backup_db.ps1` exists and is verified, but no backup task is registered in Windows Task Scheduler (`schtasks /query /fo LIST` returned 0 ATT tasks).
- **Responsible External Owner:** **System Administrator / DevOps Engineer**
- **Remediation Procedure (For Authorized Personnel):**
  1. Open PowerShell with elevated Administrator privileges on the staging/production host.
  2. Execute the registration command:
     ```powershell
     schtasks /create /tn "ATT2_Daily_Database_Backup" `
         /tr "powershell.exe -ExecutionPolicy Bypass -File D:\ATT\scripts\backup_db.ps1" `
         /sc DAILY /st 02:00 /ru "SYSTEM"
     ```
  3. Verify task creation in Task Scheduler library.
- **Exact Verification Command:**
  ```powershell
  schtasks /query /tn "ATT2_Daily_Database_Backup" /fo LIST
  ```
- **Expected Verification Output:**
  ```
  TaskName:      \ATT2_Daily_Database_Backup
  Status:        Ready
  Next Run Time: [Tomorrow's date at 02:00:00]
  ```
- **Current Verification Status:** **PENDING** *(Awaiting registration with elevated admin privileges)*

---

### ITEM 5: POSTGRESQL RESTORE VERIFICATION DRILL (`BLK-REL-05`)
- **Category:** Data Resilience & Disaster Recovery Verification
- **Identified Defect:** Local SQLite disaster recovery drill is 100% verified (30/30 tables matched in 0.0017s), but cloud-hosted PostgreSQL disaster restore drill requires formal DBA execution.
- **Responsible External Owner:** **Database Administrator (DBA)**
- **Remediation Procedure (For Authorized Personnel):**
  1. Trigger an on-demand cloud snapshot or export using `python scripts/export_production_snapshot.py`.
  2. Restore the snapshot into an isolated secondary database instance or Docker PostgreSQL container.
  3. Execute automated schema and row-count verification across all 30 tables.
- **Exact Verification Command:**
  ```powershell
  python scripts/test_db_restore_drill.py
  ```
- **Expected Verification Output:**
  ```
  Integrity check result: ok
  Total Table Mismatches: 0 / 30
  Total Row Variance:     0
  DRILL CONCLUSION: 100% BIT-PERFECT RESTORE CONFIRMED.
  ```
- **Current Verification Status:** **VERIFIED LOCAL (PENDING CLOUD DRILL)**

---

### ITEM 6: HUMAN USER ACCEPTANCE TESTING (UAT) EXECUTION (`BLK-REL-06`)
- **Category:** Functional Academic Quality & User Acceptance
- **Identified Defect:** All 20 human UAT test cases in `handover/ATT_UAT_TEST_CASES.xlsx` are properly preserved in `PENDING` state awaiting real-world human test execution.
- **Responsible External Owner:** **Head of Department of CSE (Dr. Nandini S.) / Departmental UAT Committee**
- **Remediation Procedure (For Authorized Personnel):**
  1. Launch the 4-week supervised pilot in Department of Computer Science & Engineering.
  2. Assign test cases:
     - Administrator scenarios (UAT-ADM-01 to 06) -> Timetable Coordinator.
     - HOD approval scenarios (UAT-HOD-01 to 04) -> Dr. Nandini S.
     - Faculty scenarios (UAT-FAC-01 to 04) -> 4 designated CSE faculty members.
     - Student scenarios (UAT-STU-01 to 03) -> 2 section student representatives.
     - Super Admin scenarios (UAT-SUP-01 to 03) -> System Administrator.
  3. Testers execute actions, record observed behavior, update status to `PASS`, and enter their name and timestamp in `ATT_UAT_TEST_CASES.xlsx`.
- **Exact Verification Command:**
  ```powershell
  python -c "import openpyxl; wb=openpyxl.load_workbook('handover/ATT_UAT_TEST_CASES.xlsx'); ws=wb.active; statuses = [cell.value for cell in ws['H'][1:] if cell.value is not None]; print(f'Total: {len(statuses)}, Passed: {statuses.count(\"PASS\")}, Pending: {statuses.count(\"PENDING\")}')"
  ```
- **Expected Verification Output:**
  ```
  Total: 20, Passed: 20, Pending: 0
  ```
- **Current Verification Status:** **PENDING** *(Scheduled for completion during 4-week CSE pilot)*

---

### ITEM 7: INSTITUTIONAL EXECUTIVE HANDOVER SIGN-OFFS (`BLK-REL-07`)
- **Category:** Institutional Governance & Launch Decree
- **Identified Defect:** All 10 executive signature lines in `handover/ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md` are unexecuted, preserving compliance.
- **Responsible External Owner:** **Campus Director & Academic Dean / Institutional Leadership**
- **Remediation Procedure (For Authorized Personnel):**
  1. Complete the 4-week CSE departmental pilot and review `handover/ATT_CSE_PILOT_EVALUATION.xlsx`.
  2. Convene the Timetable Governance Committee.
  3. Collect physical or cryptographic signatures from all 10 designated leaders:
     - Campus Director
     - Academic Dean
     - Head of Department (CSE)
     - Timetable Committee Chair
     - Campus ICT Director
     - Lead Architect
     - Quality Assurance Lead
     - Information Security Officer
     - Database Administrator
     - Student Council Representative
- **Exact Verification Command:**
  ```powershell
  Get-Content handover/ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md | Select-String "Signature:\s*___"
  ```
- **Expected Verification Output:**
  ```
  Zero blank signature lines found; all 10 roles signed with dates.
  ```
- **Current Verification Status:** **PENDING** *(Awaiting pilot conclusion and committee sign-off)*

---

## 3. MASTER PRE-DEPLOYMENT VERIFICATION SUMMARY

| Item | Requirement | Assigned Owner | Verification Command | Status |
| :---: | :--- | :--- | :--- | :---: |
| **01** | Supabase Key & Password Rotation | CISO / DBA | `python scripts/test_live_supabase_rest.py` | **BLOCKED** |
| **02** | PostgreSQL Least-Privilege RLS | Lead DBA | `python scripts/test_live_supabase_rest.py` | **BLOCKED** |
| **03** | DNS A-Records & Firewall | Campus ICT | `python -c "import socket; ..."` | **BLOCKED** |
| **04** | Windows Backup Task Scheduling | SysAdmin | `schtasks /query /tn ATT2_Daily...` | **PENDING** |
| **05** | PostgreSQL Restore Drill | Lead DBA | `python scripts/test_db_restore_drill.py` | **VERIFIED LOCAL** |
| **06** | 20 Human UAT Test Cases | Head of CSE | Openpyxl workbook inspection | **PENDING** |
| **07** | 10 Institutional Sign-Offs | Campus Director | Checklist signature text audit | **PENDING** |

---

## 4. FINAL RELEASE SIGN-OFF BLOCK

```
----------------------------------------------------------------------------------------
ATT 2.0 RELEASE CANDIDATE AUDIT SIGN-OFF
Branch: release/att-2.0
Commit: 0dea6eabab9bf731e5617e4b3da535b4a1dca28f

Staging Release Decision:       GO (APPROVED)
CSE Departmental Pilot:         CONDITIONAL GO (CAMPUS INTRANET / LOCAL ONLY)
Public Cloud Production:        NO-GO (BLOCKED BY ITEMS 01, 02, 03)
Institutional Handover:         PENDING (AWAITING ITEMS 06, 07)

Lead Technical Auditor: ___________________________________ Date: 2026-11-29
Campus Director:        ___________________________________ Date: ______________
Academic Dean:          ___________________________________ Date: ______________
----------------------------------------------------------------------------------------
```
