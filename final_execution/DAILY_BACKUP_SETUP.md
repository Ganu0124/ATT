# ATT 2.0: AUTOMATED DAILY BACKUP SETUP & TASK SCHEDULER INSTRUCTIONS
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `DAILY_BACKUP_SETUP.md`  
**Target Platform:** Windows Server / Windows 11 Enterprise (Task Scheduler)  
**Designated Operator:** System Administrator / DevOps Lead  
**Date:** November 2026  

---

## 1. PURPOSE & AUTOMATION SCHEDULE

To meet institutional disaster recovery mandates (RPO < 5 minutes, RTO < 30 minutes), the database backup script `D:\ATT\ATT_POSTGRES_BACKUP.ps1` must execute automatically every night at 02:00 AM under the `SYSTEM` account.

---

## 2. REGISTRATION INSTRUCTIONS (FOR SYSTEM ADMINISTRATOR)

Open PowerShell with **Elevated Administrator Privileges** (`Run as Administrator`) and execute:

```powershell
# 1. Create the scheduled daily task
schtasks /create /tn "ATT2_Daily_Database_Backup" `
    /tr "powershell.exe -ExecutionPolicy Bypass -File D:\ATT\ATT_POSTGRES_BACKUP.ps1" `
    /sc DAILY `
    /st 02:00 `
    /ru "SYSTEM" `
    /f

# 2. Verify task registration in the system library
schtasks /query /tn "ATT2_Daily_Database_Backup" /fo LIST
```

### Expected Output Upon Successful Registration:
```
Folder: \
TaskName:                                 \ATT2_Daily_Database_Backup
Next Run Time:                            30-11-2026 02:00:00
Status:                                   Ready
Logon Mode:                               Interactive/Background
```

---

## 3. LOGGING & RETENTION MONITORING

- **Backup Archives Destination:** `D:\ATT\backups\att_pg_backup_*.sql`
- **Integrity Hashes:** `D:\ATT\backups\att_pg_backup_*.sql.sha256`
- **Rolling Retention:** 30 days. Snapshots older than 30 days are purged automatically.
- **Current Registration Status:** **PENDING (Awaiting Administrator Execution)**
