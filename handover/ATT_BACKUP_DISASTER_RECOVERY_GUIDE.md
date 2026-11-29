# ATT 2.0: BACKUP & DISASTER RECOVERY OPERATIONS GUIDE
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Audience:** Infrastructure Engineers, Systems Administrators, Campus IT  
**File Location:** `D:\ATT\handover\ATT_BACKUP_DISASTER_RECOVERY_GUIDE.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Disaster Recovery Objectives (RPO & RTO)

| Metric | Target Standard | Operational Strategy |
| :--- | :---: | :--- |
| **Recovery Point Objective (RPO)** | **< 24 Hours** | Automated daily midnight snapshots of SQLite store, SQL seed state, and PostgreSQL dumps. |
| **Recovery Time Objective (RTO)** | **< 2 Hours** | Rapid atomic restore via pre-scripted PowerShell restore procedures and containerized failover. |

---

## 2. Backup Architecture & Script Inspection

The disaster recovery subsystem is implemented via the production PowerShell script:
[scripts/backup_db.ps1](file:///D:/ATT/scripts/backup_db.ps1).

### Backup Pipeline Workflow
```
[Production State]
       │
       ├──► 1. Atomic copy of local SQLite database (att.db -> att_sqlite_YYYYMMDD_HHMMSS.db)
       ├──► 2. Master SQL dataset archive (supabase_import_all_data.sql -> att_seed_YYYYMMDD_HHMMSS.sql)
       ├──► 3. PostgreSQL binary dump via pg_dump -F c (if DATABASE_URL is configured)
       └──► 4. 30-Day Retention Pruning (prunes files with LastWriteTime > 30 days)
       │
[Target: D:\ATT\backups\]
```

---

## 3. Windows Task Scheduler Audit & Registration

### 3.1 Empirical Audit Finding
An independent host inspection via `schtasks /query /fo LIST` confirmed that **no automated Task Scheduler task is currently registered** for ATT on the host environment.

### 3.2 Mandatory Administrator Registration Command
To activate automated daily backups at 02:00 AM under the Windows `SYSTEM` account, execute the following command in an Administrative PowerShell terminal:

```powershell
schtasks /create `
    /tn "ATT2_Database_Daily_Backup" `
    /tr "powershell.exe -ExecutionPolicy Bypass -File D:\ATT\scripts\backup_db.ps1 -BackupDir D:\ATT\backups -RetentionDays 30" `
    /sc daily `
    /st 02:00 `
    /ru "SYSTEM" `
    /rl HIGHEST
```

### 3.3 Verifying Task Scheduler Registration
After executing the above command, verify active status:
```powershell
schtasks /query /tn "ATT2_Database_Daily_Backup" /fo LIST
```
*(Status must report: `Status: Ready`, `Next Run Time: Tomorrow at 02:00:00 AM`).*

---

## 4. Operational Backup Protocols

### 4.1 Daily Backup Execution (Automated)
- **Time:** 02:00 AM Daily.
- **Action:** Executed automatically by Windows Task Scheduler via `scripts/backup_db.ps1`.
- **Target:** `D:\ATT\backups\`.
- **Integrity Check:** Confirms non-zero byte size and valid database magic bytes.

### 4.2 Weekly Backup Verification (Human Inspection)
Every Monday morning, the Systems Administrator must:
1. Open `D:\ATT\backups\`.
2. Verify that 7 daily snapshots exist from the preceding week.
3. Check backup file sizes (SQLite snapshot ~120 KB; SQL master seed ~50 KB).
4. Verify event logs for exit code 0.

### 4.3 Monthly Disaster Recovery Drill (Staging Restore)
On the first Saturday of each month, execute a mock restoration into an isolated staging environment:
1. Copy the latest backup from `D:\ATT\backups\`.
2. Restore into a staging test database (`att_staging.db`).
3. Run the automated test suite: `python -m unittest backend/tests/test_final_security_verification.py`.
4. Log the drill result in the IT Disaster Recovery Log.

---

## 5. Restoration Procedures

### 5.1 Local SQLite Database Recovery
In the event of filesystem corruption or erroneous administrative deletion:
1. Stop the application backend:
   ```powershell
   Stop-Process -Name "python" -Force
   ```
2. Navigate to `D:\ATT\backups\` and identify the most recent valid snapshot (e.g., `att_sqlite_20261129_140232.db`).
3. Overwrite the corrupted database:
   ```powershell
   Copy-Item -Path "D:\ATT\backups\att_sqlite_20261129_140232.db" -Destination "D:\ATT\att.db" -Force
   ```
4. Restart the backend service:
   ```powershell
   cd D:\ATT\backend
   .\venv\Scripts\Activate.ps1
   uvicorn app.main:app --port 8000
   ```
5. Confirm operational readiness: `curl.exe http://127.0.0.1:8000/ready`

### 5.2 Enterprise PostgreSQL (Supabase) Recovery
To restore the cloud PostgreSQL instance from a compressed binary dump (`.dump`):
1. Ensure the PostgreSQL client binary `pg_restore` is available.
2. Set the authorized target connection string:
   ```powershell
   $env:DATABASE_URL = "postgresql://postgres.[ref]:[password]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres"
   ```
3. Execute the restoration:
   ```powershell
   pg_restore --clean --if-exists --no-owner --no-privileges -d "$env:DATABASE_URL" "D:\ATT\backups\att_postgres_YYYYMMDD_HHMMSS.dump"
   ```
4. Re-verify database tables: `python D:\ATT\scripts\verify_database_integrity.py`

### 5.3 Live Cloud Restoration Safety Boundary
- **Verification Status:** **BLOCKED BY EXTERNAL AUTHORIZATION**
- **Safety Policy:** Executing a destructive `pg_restore` or table drop against the live production Supabase instance is strictly forbidden during automated audit routines. This operation may only be performed during an authorized emergency maintenance window approved by the Campus IT Director.

---

## 6. Disaster Recovery Incident Checklist

```
[ ] 1. Declare Disaster Recovery Incident and notify Academic Dean & Campus IT.
[ ] 2. Freeze incoming web traffic at reverse proxy (Caddy / Nginx maintenance page).
[ ] 3. Stop backend service processes to prevent partial writes.
[ ] 4. Assess incident scope (Local disk corruption vs. Cloud Supabase outage).
[ ] 5. Select latest verified backup snapshot from D:\ATT\backups\.
[ ] 6. Execute atomic restore procedure (Section 5.1 or 5.2).
[ ] 7. Execute automated test suite to confirm 100% integrity.
[ ] 8. Re-enable reverse proxy routing to live application.
[ ] 9. Verify student and faculty portal logins.
[ ] 10. Publish Incident Resolution Report to Campus Administration.
```
