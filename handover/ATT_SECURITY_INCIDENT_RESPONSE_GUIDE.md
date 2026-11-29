# ATT 2.0: SECURITY & INCIDENT RESPONSE OPERATIONS HANDBOOK
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Audience:** Information Security Officers, DevSecOps Engineers, Campus Systems Administrators  
**File Location:** `D:\ATT\handover\ATT_SECURITY_INCIDENT_RESPONSE_GUIDE.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Incident Classification & Severity Matrix

| Severity Level | Definition | Impact Scope | Maximum Response Time |
| :--- | :--- | :--- | :---: |
| **Critical (P1)** | Active data exfiltration, exposed service-role credentials, compromised super-admin account, uncontained database access failure. | Campus-wide data breach or total outage | **< 15 Minutes** |
| **High (P2)** | Unauthorized timetable modification on published schedule, RLS policy bypass on personal records, persistent server downtime. | Institutional schedule disruption | **< 1 Hour** |
| **Medium (P3)** | Isolated account compromise, repeated failed brute-force login attempts, backup routine failure. | Single user or operational subsystem | **< 4 Hours** |
| **Low (P4)** | Minor UI permission display defect, non-critical logging warning, expired non-privileged token report. | Cosmetic / Minor | **< 24 Hours** |

---

## 2. Standard Incident Response Lifecycle

```
┌────────────────┐     ┌────────────────┐     ┌────────────────┐     ┌────────────────┐
│ 1. DETECTION   │───► │ 2. CONTAINMENT │───► │ 3. REMEDIATION │───► │ 4. RECOVERY    │
│ & TRIAGE       │     │ & ISOLATION    │     │ & ROTATION     │     │ & CLOSURE      │
└────────────────┘     └────────────────┘     └────────────────┘     └────────────────┘
```

---

## 3. Playbooks for Specific Security Incidents

### Playbook 3.1: Compromised Account or Unauthorized Access
1. **Immediate Revocation:** In Supabase Dashboard > Authentication > Users, immediately click **Revoke All Sessions** on the compromised User ID.
2. **Account Locking:** Update the user's status in `profiles`:
   ```sql
   UPDATE public.profiles SET account_status = 'inactive' WHERE id = '[COMPROMISED_USER_UUID]';
   ```
3. **Password Reset:** Issue a mandatory password reset email to the user's verified Amrita email address.
4. **Audit Review:** Query `admin_activity` and `audit_logs` to identify any mutations performed during the compromised window.

### Playbook 3.2: Exposed API Keys or Database Credentials
*(Triggered if credentials are committed to version control, pasted in public channels, or detected in server logs).*
1. **Emergency Rotation:**
   - **Supabase Service Key:** Go to Supabase Dashboard > Project Settings > API > Click **Generate new secret key**.
   - **Database Password:** Go to Settings > Database > Click **Reset Database Password** (Enter a 32+ character high-entropy string).
   - **Application Secret:** Generate new JWT secret in backend:
     ```powershell
     python -c "import secrets; print(secrets.token_hex(32))"
     ```
2. **Update Environment Files:** Update `D:\ATT\backend\.env` and restart the backend service.
3. **Purge Git History:** If keys were committed to Git, execute `git-filter-repo` to permanently erase the commit from repository packfiles before pushing to remotes.

### Playbook 3.3: Database Access Failure or RLS Policy Violation
*(Triggered when API returns HTTP 503 or PostgREST returns HTTP 403).*
1. Check Supabase platform status (`status.supabase.com`).
2. Verify local internet/firewall connectivity from the server host to `*.supabase.co`.
3. Check PostgreSQL connection pool exhaustion:
   ```powershell
   curl.exe http://127.0.0.1:8000/ready
   ```
4. If PostgREST returns `403 Forbidden`, verify whether RLS policies have been overwritten. Re-execute the verified least-privilege script from `ATT_POSTGRESQL_RLS_AUDIT.md`.
5. **Never disable RLS or grant broad permissions (`GRANT ALL TO anon`) to bypass 403 errors.**

### Playbook 3.4: Suspicious Timetable Modification on Published Schedule
1. Identify the modified version ID and affected session entries.
2. Query `audit_logs` to identify the User ID, IP address, and timestamp of the unauthorized change.
3. Roll back to the prior approved version:
   ```sql
   UPDATE public.timetable_versions SET status = 'archived' WHERE id = '[COMPROMISED_VERSION_ID]';
   UPDATE public.timetable_versions SET status = 'published' WHERE id = '[PREVIOUS_APPROVED_VERSION_ID]';
   ```
4. Invalidate client caches by restarting the Next.js frontend service.
5. Notify affected faculty and student cohorts via an emergency notification banner.

### Playbook 3.5: Daily Automated Backup Failure
1. Inspect the Windows Task Scheduler history for `ATT2_Database_Daily_Backup`.
2. Inspect disk space on drive `D:\`: ensure minimum 5 GB available free storage.
3. Execute manual backup to capture failure logs:
   ```powershell
   powershell.exe -ExecutionPolicy Bypass -File D:\ATT\scripts\backup_db.ps1
   ```
4. Check if permissions on `D:\ATT\backups\` were altered. Re-grant Write access to `SYSTEM` and `Administrators`.

### Playbook 3.6: Application Outage & Server Downtime
1. Check process status via PowerShell:
   ```powershell
   Get-Process -Name "python", "node" -ErrorAction SilentlyContinue
   ```
2. Check Caddy reverse proxy logs: `caddy.exe status` or Windows Event Viewer.
3. If processes terminated unexpectedly, inspect the last 100 lines of `D:\ATT\backend\logs\` for uncaught exceptions or Out-Of-Memory (OOM) faults.
4. Restart services via NSSM:
   ```powershell
   nssm restart ATT_Backend
   nssm restart ATT_Frontend
   ```

---

## 4. Evidence Preservation & Forensic Logging

During any P1 or P2 incident, system administrators must preserve evidentiary artifacts before rebooting or modifying state:
1. Export current active connections: `netstat -ano > D:\ATT\incident_netstat.txt`
2. Archive backend access logs:
   ```powershell
   Copy-Item -Path "D:\ATT\backend\logs\*" -Destination "D:\ATT\incident_logs_$(Get-Date -Format 'yyyyMMdd_HHmmss')\" -Recurse
   ```
3. Export snapshot of `audit_logs` and `admin_activity` tables to an encrypted JSON dump.
4. Never delete server event logs during an investigation.

---

## 5. Post-Incident Review & Closure Template

Every security incident must culminate in a formal Post-Incident Report submitted to the Academic Dean and Campus IT Director within 48 hours of resolution:

```
=============================================================================
ATT 2.0 SECURITY INCIDENT CLOSURE REPORT
=============================================================================
Incident Reference ID:        SEC-2026-______
Incident Severity:            [ ] P1  [ ] P2  [ ] P3  [ ] P4
Date & Time Detected:         YYYY-MM-DD HH:MM IST
Date & Time Resolved:         YYYY-MM-DD HH:MM IST
Total Incident Downtime:      ____ Hours ____ Minutes

1. Summary of Incident:
   [Brief description of what occurred, affected systems, and impact]

2. Root Cause Analysis:
   [Technical explanation of the underlying defect or vulnerability]

3. Containment & Remediation Actions:
   [Specific commands, credential rotations, and code changes implemented]

4. Data Breach Assessment:
   Was student or faculty personal data exfiltrated?   [ ] YES   [ ] NO
   If YES, specify records affected: ____________________________________

5. Preventive Measures & Long-Term Corrective Actions:
   [Architecture updates, policy changes, or monitoring rules introduced]

Report Prepared By: __________________________   Date: ______________
Sign-Off by Campus IT Director: ______________   Date: ______________
=============================================================================
```
