# ATT 2.0: PRODUCTION DEPLOYMENT FINAL CHECKLIST
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `DEPLOYMENT_FINAL_CHECKLIST.md`  
**Target Environments:** Staging (Intranet) & Production (Cloud)  
**Standard:** Enterprise Production Readiness & Zero-Downtime Deployment  
**Date:** November 2026  

---

## 1. PRE-DEPLOYMENT VERIFICATION CHECKLIST

| Verification Category | Operational Requirement | Observed Status | Release Verdict |
| :--- | :--- | :--- | :---: |
| **Frontend Production Build** | Next.js 16.3 static type check and production asset compilation | 0 TypeScript errors; 33 routes verified | **PASS (VERIFIED)** |
| **Backend API Health** | FastAPI health endpoints (`/health`, `/healthz`, `/ready`, `/live`) | 100% responsive in < 2.5ms | **PASS (VERIFIED)** |
| **Environment Configuration**| `.env` parameters present; `.gitignore` exclusion confirmed | `.env` untracked in Git; zero leaks | **PASS (VERIFIED)** |
| **Database Connection** | Local operational persistence (`att.db`) active | 30 tables populated; integrity ok | **PASS (VERIFIED)** |
| **CORS Policy** | Allowed origins set to `https://att.amrita.edu` and intranet | Properly restricted | **PASS (VERIFIED)** |
| **Reverse Proxy Templates** | Caddyfile and Nginx configuration templates staged | Syntactically verified | **PASS (VERIFIED)** |
| **DNS Zone Resolution** | `att.amrita.edu` and `att-api.amrita.edu` resolving to public IP | NXDOMAIN (`[Errno 11001]`) | **FAIL (BLOCKED)** |
| **Automatic HTTPS (TLS 1.3)**| Let's Encrypt / ZeroSSL ACME certificate issuance | Blocked by missing DNS A-records | **FAIL (BLOCKED)** |
| **Border Firewall** | TCP Port 80 and TCP Port 443 forwarded to edge proxy | Awaiting ICT firewall opening | **FAIL (BLOCKED)** |
| **Task Scheduler Backup** | Automated daily database backup registered in OS | 0 tasks registered in Task Scheduler | **FAIL (PENDING)** |

---

## 2. DEPLOYMENT ROLLBACK RUNBOOK

If any post-deployment incident or regression occurs:
1. **Halt Application Traffic:** `pm2 stop att-backend att-frontend` (or stop service).
2. **Revert Release Branch:** `git checkout release/att-2.0` (commit `0dea6eabab9bf731e5617e4b3da535b4a1dca28f`).
3. **Roll Back Database Schema:** Run `ATT_SUPABASE_ROLLBACK.sql` in Supabase SQL Editor.
4. **Restore Database Replica:** `powershell -File D:\ATT\ATT_POSTGRES_RESTORE.ps1`.
5. **Restart Services:** `pm2 start all` (or start service).

---

## 3. DEPLOYMENT DECISION SUMMARY

- **Staging / Campus Intranet:** **GO (Fully Certified for CSE Pilot)**
- **Public Cloud Production:** **NO-GO / BLOCKED (Awaiting ICT DNS & Supabase Gates)**
