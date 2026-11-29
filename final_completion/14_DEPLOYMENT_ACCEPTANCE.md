# ATT 2.0: PRODUCTION DEPLOYMENT & INFRASTRUCTURE ACCEPTANCE REPORT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `14_DEPLOYMENT_ACCEPTANCE.md`  
**Environments Audited:** Local Development, Campus Intranet Staging, Public Production  
**Audit Standard:** Zero-Downtime Deployment, Infrastructure Health & DNS Routing  
**Date:** November 2026  

---

## 1. ENVIRONMENT CONFIGURATION MATRIX

ATT 2.0 defines three discrete operational environments with strict parameter segregation:

| Parameter | Local Development | Campus Intranet Staging | Public Cloud Production |
| :--- | :--- | :--- | :--- |
| **Hosting Node** | Local Developer Machine | Campus Dedicated Staging VM | Institutional Border Edge Server |
| **Backend Port** | `127.0.0.1:8000` | `10.x.x.x:8000` (Intranet) | `127.0.0.1:8000` (Behind Proxy) |
| **Frontend Port** | `localhost:3000` | `10.x.x.x:3000` (Intranet) | `127.0.0.1:3000` (Behind Proxy) |
| **Database** | Local SQLite (`att.db`) | Local SQLite (`att.db`) | Supabase Managed PostgreSQL |
| **Domain / Host**| `localhost` | `staging-att.amrita.edu` | `att.amrita.edu` & `att-api.amrita.edu` |
| **TLS / SSL** | None (HTTP) | Internal Self-Signed / Intranet | Automatic Let's Encrypt TLS 1.3 |
| **CORS Origins** | `http://localhost:3000` | `http://10.x.x.x:3000` | `https://att.amrita.edu` |
| **Offline Fallback**| `ALLOW_OFFLINE_FALLBACK=True` | `ALLOW_OFFLINE_FALLBACK=True` | `ALLOW_OFFLINE_FALLBACK=False` (Strict Fail) |
| **Deployment State**| **VERIFIED & OPERATIONAL** | **VERIFIED & CERTIFIED (GO)** | **BLOCKED (NO-GO)** |

---

## 2. PRODUCTION DOMAIN & DNS READINESS AUDIT

Network socket probes were executed against the institutional production domain endpoints:
```python
import socket
socket.gethostbyname("att.amrita.edu")
socket.gethostbyname("att-api.amrita.edu")
```
- **Probe Result:** `ERROR: [Errno 11001] getaddrinfo failed` (NXDOMAIN).
- **Finding:** Subdomains `att.amrita.edu` and `att-api.amrita.edu` are not yet provisioned in the campus authoritative DNS zone.
- **Impact on Public Release:** Automated ACME certificate generation cannot complete without valid public A-records.
- **Verdict for Public Cloud:** **NO-GO / BLOCKED BY EXTERNAL AUTHORIZATION**

---

## 3. REVERSE PROXY & HEALTH PROBE CONFIGURATION

The deployment configurations staged in `21_DEPLOYMENT_AND_HANDOVER/` provide complete reverse proxy specifications:
1. **Frontend Proxy (`att.amrita.edu`):** Routes traffic to port 3000. Injects HTTP security headers (`X-Frame-Options DENY`, `X-Content-Type-Options nosniff`, `Strict-Transport-Security "max-age=31536000; includeSubDomains"`).
2. **Backend API Proxy (`att-api.amrita.edu`):** Routes traffic to port 8000. Configures request size limits and Gzip compression.
3. **Health Check Probes:**
   - `/health`: Application metadata (`status: ok`).
   - `/healthz`: Database persistence status.
   - `/ready`: Engine and cache readiness.
   - `/live`: Process uptime and liveness.

---

## 4. PROCESS SUPERVISION & ZERO-DOWNTIME ROLLBACK

- **Process Supervisor:** PM2 / Windows Service Wrapper (NSSM) configured for automatic process restart on system reboot or unexpected fault.
- **Rollback Runbook:** If a post-deployment defect occurs:
  1. Revert Git release branch: `git checkout release/att-2.0` (commit `0dea6eabab9bf731e5617e4b3da535b4a1dca28f`).
  2. Restore database replica: `powershell -File D:\ATT\ATT_POSTGRES_RESTORE.ps1`.
  3. Execute rollback SQL: Run `ATT_SUPABASE_ROLLBACK.sql` in Supabase SQL editor.
  4. Restart services: `pm2 restart all` / `Restart-Service ATT_Backend`.

---

## 5. DEPLOYMENT ACCEPTANCE VERDICT

- **Staging Deployment Decision:** **GO (Certified for Intranet CSE Pilot)**
- **Public Production Deployment Decision:** **NO-GO (Blocked by DNS BLK-03 & Supabase BLK-01/02)**
