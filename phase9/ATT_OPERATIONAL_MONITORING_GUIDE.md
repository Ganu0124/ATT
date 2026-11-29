# ATT 2.0: OPERATIONAL MONITORING & SYSTEM HEALTH GUIDE
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Execution Phase:** Phase 9 (Operational Governance Gate)  
**Date:** November 2026  
**Auditor:** DevSecOps & Site Reliability Engineering (SRE) Specialist  

---

## 1. Monitoring Architecture & Telemetry Scope

The operational monitoring framework provides continuous visibility into application availability, response latencies, security events, and database connectivity without introducing external paid telemetry SaaS.

All monitoring utilizes existing open-source and built-in runtime capabilities:
- **FastAPI Endpoints:** `/health` (Liveness) and `/ready` (Readiness & Database probe).
- **Sanitized Access Logging:** `ProductionLoggingMiddleware` capturing method, path, status, duration, and `X-Request-ID`.
- **System Resource Inspection:** PowerShell process and disk utilization monitors.
- **Audit Trails:** Database tables `audit_logs` and `admin_activity`.

---

## 2. Core Operational Health Metrics

| Metric Category | Target Indicator | Acceptable Threshold | Alert Trigger | Remediation Procedure |
| :--- | :--- | :---: | :---: | :--- |
| **Frontend Uptime** | Next.js Node Service on Port 3000 | **>= 99.5%** | Service Down / HTTP 502 | Restart service via NSSM: `nssm restart ATT_Frontend` |
| **Backend Uptime** | FastAPI Python Service on Port 8000| **>= 99.5%** | Service Down / HTTP 503 | Restart service via NSSM: `nssm restart ATT_Backend` |
| **API Response Time** | 95th Percentile Latency across endpoints| **< 200 ms** | p95 > 500 ms | Check database pool contention or memory leaks |
| **HTTP Error Rate** | Percentage of HTTP 5xx Server Errors | **< 0.5%** | > 1.0% over 5 mins | Inspect `backend/logs/` for unhandled exceptions |
| **Authentication Failures**| Rate of HTTP 401 Unauthorized responses| Normal: < 5% | > 20% spike in 10 mins| Potential brute-force; inspect originating IPs in logs |
| **Generation Latency** | Engine wall-clock synthesis time | **< 5.0 Seconds** | Generation > 15s | Inspect CPU throttling or unresolvable hard constraints |
| **Automated Backup** | Daily backup snapshot generation | **100% Daily** | Snapshot Missing at 02:30 AM | Execute manual backup; check disk space on Drive D: |
| **Disk Storage** | Free SSD space on Drive D: | **>= 5 GB Free** | Free Space < 2 GB | Prune backups older than 30 days via `backup_db.ps1` |

---

## 3. Operations Checklists & Cadence

### 3.1 Daily Operations Checklist (08:30 AM Daily)
```
[ ] 1. Verify Frontend Liveness: Open https://att.amrita.edu in browser (or curl localhost:3000).
[ ] 2. Verify Backend Readiness: curl http://127.0.0.1:8000/ready (Status must report "ready").
[ ] 3. Verify Daily Backup: Confirm att_sqlite_YYYYMMDD_020000.db exists in D:\ATT\backups\.
[ ] 4. Inspect Error Logs: Check last 100 lines of backend logs for HTTP 500 occurrences.
[ ] 5. Check Disk Free Space: Ensure minimum 5 GB free space on Drive D:\.
```

### 3.2 Weekly System Review (Monday 09:00 AM)
```
[ ] 1. Review 7-day uptime metrics and API response latency percentiles.
[ ] 2. Inspect conflict resolution logs in /dashboard/conflicts.
[ ] 3. Review pending faculty leave applications and verify substitute coverage.
[ ] 4. Verify Task Scheduler history for ATT2_Database_Daily_Backup.
[ ] 5. Review user feedback entries logged during pilot usage.
```

### 3.3 Monthly Access & Security Audit (First Business Day of Month)
```
[ ] 1. Review active user accounts in profiles table; deactivate departed faculty or graduated students.
[ ] 2. Audit super_admin and admin privilege assignments.
[ ] 3. Execute isolated database restore drill into test database.
[ ] 4. Review institutional SSL certificate validity (renew if < 30 days remaining).
[ ] 5. Archive monthly audit logs into long-term encrypted backup.
```

---

## 4. Log Analysis & Observability Commands

To monitor application traffic and diagnose faults in real-time on the server:

```powershell
# 1. Tail live backend access logs
Get-Content -Path "D:\ATT\backend\logs\access.log" -Wait -Tail 30

# 2. Filter for HTTP 500 server errors
Get-Content -Path "D:\ATT\backend\logs\access.log" | Select-String "-> 500"

# 3. Filter for authentication rejections
Get-Content -Path "D:\ATT\backend\logs\access.log" | Select-String "-> 401"

# 4. Check active process memory utilization
Get-Process -Name "python", "node" | Format-Table Id, ProcessName, WorkingSet64, CPU
```
