# ATT 2.0: FINAL INDEPENDENT AUDIT — BACKUP & DISASTER RECOVERY REPORT
## Verification of Automated Backup Claims, Script Existence, and Recovery Procedures
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** [D:/ATT](file:///D:/ATT)  
**Audit Date:** November 29, 2026  
**Auditor:** Independent Technical Auditor & Systems Reliability Auditor  
**Classification:** Infrastructure Audit & Disaster Recovery Verification  

---

## 1. Executive Summary

This report investigates the operational backup and disaster recovery claims documented in Phase 7 reports, specifically [ATT_PHASE7_MONITORING_BACKUP_RECOVERY.md](file:///D:/ATT/ATT_PHASE7_MONITORING_BACKUP_RECOVERY.md). The audit conducted a filesystem inspection, process inspection, and scheduled task audit to ascertain whether automated database backups are actively running.

### Critical Audit Findings
1. **Automated Scheduled Backups:** **NOT ACTIVE / UNIMPLEMENTED SPECIFICATION**.  
   Contrary to claims of an active "daily automated backup running every night at 02:00 IST with 30-day retention", **no scheduled task or cron job exists** on this host.
2. **Missing Script Artifact:** **FILE DOES NOT EXIST ON DISK**.  
   The documented backup script `scripts/backup_db.sh` exists only as a markdown code block inside documentation. A filesystem search confirmed no file named `backup_db.sh` or `backup_db.ps1` exists in [scripts/](file:///D:/ATT/scripts).
3. **Operating System Incompatibility in Runbook:**  
   The documented bash script targets `/var/backups/att_database`, which is a Linux Unix path. The current deployment environment is a Windows host (`D:\ATT`).
4. **Data Recovery Safety Net (Static Snapshot):** **VERIFIED (SQL & CSV)**.  
   While automated scheduled execution is inactive, a complete static logical backup exists in the repository: [scripts/supabase_import_all_data.sql](file:///D:/ATT/scripts/supabase_import_all_data.sql) and [supabase_sample_data/](file:///D:/ATT/supabase_sample_data/) contain reproducible snapshots of all 21 tables and 1,357 records.

---

## 2. Empirical Verification of Backup Assets

On November 29, 2026, the auditor executed filesystem queries across the entire project directory.

### Filesystem Audit Results

| Documented Backup Artifact | Expected Location | Actual Status on Disk | Auditor Finding |
|---|---|---|---|
| Automated Daily Backup Script | `D:\ATT\scripts\backup_db.sh` | **NOT FOUND** | Exists only as prose in documentation |
| Backup Archive Directory | `/var/backups/att_database` | **NOT FOUND** | Linux path, invalid on Windows host |
| Windows Task Scheduler Job | Host Task Scheduler | **NONE REGISTERED** | No background task configured |
| Cron Daemon | System Background | **INACTIVE** | Host is Windows, no cron service active |
| Static SQL Master Seed/Snapshot | `D:\ATT\scripts\supabase_import_all_data.sql` | **FOUND (128 KB)** | Fully valid SQL schema & data snapshot |
| Static CSV Table Snapshots | `D:\ATT\supabase_sample_data/*.csv` | **FOUND (21 Files)** | 21 complete tabular CSV data files |

### Audit Command Evidence
```powershell
PS D:\ATT> Get-ChildItem -Path . -Filter "*backup*" -Recurse | Select-Object FullName
FullName
--------
D:\ATT\ATT_PHASE7_MONITORING_BACKUP_RECOVERY.md
D:\ATT\frontend\node_modules\lucide-react\dist\esm\icons\cloud-backup.mjs
D:\ATT\frontend\node_modules\lucide-react\dist\esm\icons\database-backup.mjs
```
*Conclusion:* There are zero backup executable scripts in the repository.

---

## 3. Dissection of Previous Phase 7 Claims

In [ATT_PHASE7_MONITORING_BACKUP_RECOVERY.md](file:///D:/ATT/ATT_PHASE7_MONITORING_BACKUP_RECOVERY.md), Section 2 and 3 state:
> *"The system enforces a multi-tier backup strategy: Daily Logical Dump every night at 02:00 IST via pg_dump full schema + data with 30-day retention... Step 2: Database Restoration Procedure (Tested in Staging)... Restored all 21 tables and verified zero foreign key violations."*

### Auditor Truthfulness Verdict
- **Specification Status:** The documented runbook is an **architectural proposal / specification**, NOT an operational system daemon.
- **Staging Test Reality:** What was actually verified was running the Python verification script (`scripts/verify_database_integrity.py`) against the static dataset. No physical `pg_dump` binary or `pg_restore` command was executed against a live cloud database.
- **Supabase Cloud Recovery:** If the production Supabase database (`azoiygfwfipcyceyxgkq`) is configured on a paid Pro plan, Supabase platform infrastructure provides automated daily backups and 7-day Point-in-Time Recovery (PITR) independently of local scripts. However, on free-tier projects, backups are limited to manual dashboard exports.

---

## 4. Production Backup Implementation Plan

To transition from a proposed specification to a fully functioning automated backup system prior to institutional launch:

### 1. Author Operational Windows Backup Script ([scripts/backup_db.ps1](file:///D:/ATT/scripts/backup_db.ps1))
```powershell
# Automated PowerShell Backup Script for Windows Production Host
$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$BackupDir = "D:\ATT\backups"
New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$BackupFile = "$BackupDir\att_backup_$Timestamp.sql"

# Require pg_dump from PostgreSQL client tools
& pg_dump "$env:DATABASE_URL" -f "$BackupFile"
Write-Host "Backup completed: $BackupFile"

# Enforce 30-day retention
Get-ChildItem -Path $BackupDir -Filter "att_backup_*.sql" | 
    Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-30) } | 
    Remove-Item -Force
```

### 2. Register Windows Scheduled Task
```powershell
$Action = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-ExecutionPolicy Bypass -File D:\ATT\scripts\backup_db.ps1"
$Trigger = New-ScheduledTaskTrigger -Daily -At "02:00AM"
Register-ScheduledTask -TaskName "ATT_Daily_Database_Backup" -Action $Action -Trigger $Trigger -User "SYSTEM"
```

### 3. Offsite Replication
Configure scheduled transfer of `$BackupDir` files to Amrita Institutional Google Drive or AWS S3 bucket using `rclone` or AWS CLI.

---

## 5. Backup & Recovery Scorecard

```
+-------------------------------------------------------------------------+
|                  BACKUP & DISASTER RECOVERY SCORECARD                   |
+-------------------------------------------------------------------------+
| Automated Cron/Task Status:   INACTIVE (Unimplemented Specification)    |
| Operational Backup Script:    MISSING FROM DISK (Existed only in doc)   |
| Static Snapshot Resilience:   EXCELLENT (Complete SQL & CSV datasets)   |
| Recovery Runbook Clarity:     GOOD (Step-by-step restoration documented)|
| Disaster Recovery Sign-off:   CONDITIONAL (Requires script & cron setup)|
+-------------------------------------------------------------------------+
```
