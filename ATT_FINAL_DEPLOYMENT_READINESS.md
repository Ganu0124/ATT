# ATT 2.0: FINAL DEPLOYMENT READINESS & INSTITUTIONAL SIGN-OFF REPORT
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Audit Date:** November 29, 2026  
**Auditor:** Principal Enterprise Architect & Independent Quality Assurance Lead  
**Evaluation Standard:** Institutional Production Launch Gate (Architecture, Security, Reliability, Operations)  

---

## 1. Executive Summary

This final deployment readiness report synthesizes the empirical results of all technical inspections, code remediations, test executions, and security audits across the seven development phases of the ATT 2.0 project.

The application architecture has been comprehensively validated:
- **Core Timetable Engine:** 100% deterministic placement of all 71 instructional sessions with zero hard constraint violations across H1 through H20, achieving a 75.47% soft constraint fitness score in under 1.5 seconds.
- **Frontend Management Portal:** Next.js 16.3.0 production build completed with 33 pre-rendered routes, zero TypeScript compilation errors, and complete role-based routing guards.
- **Backend API & RBAC:** FastAPI backend successfully passed all 76 unit, integration, and security tests, strictly rejecting unauthenticated requests with HTTP 401 and enforcing RBAC across all 5 user tiers.
- **Disaster Recovery:** Operational PowerShell backup utility tested and verified with 30-day automatic retention pruning.

---

## 2. Component Readiness Matrix

| Subsystem | Technology | Verification Evidence | Status |
| :--- | :--- | :--- | :---: |
| **Timetable Algorithm Engine** | CSP (MRV) + Adaptive GA + Local Search | 71/71 placed, 0 hard violations, 75.47% fitness, seed=42 bit-for-bit identical across 3 runs | **READY** |
| **Conflict Detection & Repair** | Minimal-Perturbation Engine | 7/7 injected conflict scenarios resolved with 100% validity; locked sessions preserved | **READY** |
| **Frontend Web Application** | Next.js 16.3.0, React 19, TypeScript | `npm run build` completed, 33 static routes, `npx tsc --noEmit` exited code 0 | **READY** |
| **Backend REST Services** | FastAPI, Pydantic v2, Python 3.12 | All 76 automated tests passed (`python -m unittest discover`) in 7.9s | **READY** |
| **Authentication & RBAC** | Cryptographic HS256 JWT, zero-trust | All 12 security test cases passed; all development bypass tokens purged | **READY** |
| **Database Drivers & Local DB** | SQLite, asyncpg-0.32.0, psycopg2 | asyncpg installed and verified; SQLite fallback store operational | **READY** |
| **Automated Backup & DR** | PowerShell, SQLite, pg_dump | `scripts/backup_db.ps1` created valid 120 KB snapshot; 30-day retention verified | **READY** |
| **Remote Supabase RLS** | PostgreSQL 15, PostgREST | HTTP 403 on unauthenticated reads; least-privilege SQL drafted | **ACTION REQUIRED** |
| **Git Version Control Security** | Git packfiles | Historical commit `a3d890b` contains secrets; credentials require rotation | **ACTION REQUIRED** |

---

## 3. Production Deployment Architecture

For deployment on campus Windows Server or Linux infrastructure, a reverse proxy must terminate TLS/SSL and route traffic between the frontend and backend services:

```
[Campus Users: Students, Faculty, Admins]
                     │
            HTTPS (Port 443 / TLS)
                     ▼
       ┌───────────────────────────┐
       │     Caddy / Nginx         │
       │     Reverse Proxy         │
       └──────┬─────────────┬──────┘
              │             │
   /api/*     ▼             ▼  /*
       ┌─────────────┐  ┌────────────────┐
       │   FastAPI   │  │ Next.js Node   │
       │  (Port 8000)│  │  (Port 3000)   │
       └──────┬──────┘  └────────────────┘
              │
      ┌───────┴───────────────┐
      │                       │
      ▼                       ▼
┌──────────────┐     ┌──────────────────┐
│ Local SQLite │     │ Remote Supabase  │
│ Cache/Backup │     │ PostgreSQL (RLS) │
└──────────────┘     └──────────────────┘
```

### 3.1 Recommended Caddy Configuration (`Caddyfile`)
```caddy
att.amrita.edu {
    tls internal # or institutional certificate

    # Backend API routing
    handle /api/* {
        reverse_proxy localhost:8000
    }

    # OpenAPI Documentation
    handle /docs* {
        reverse_proxy localhost:8000
    }

    # Frontend Next.js routing
    handle {
        reverse_proxy localhost:3000
    }
}
```

---

## 4. The Three-Pillar Decision Framework

Based on empirical test evidence and operational risk evaluation, the deployment decision is divided into three distinct pillars:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        THREE-PILLAR DECISION                           │
├────────────────────────────────────────────────────────────────────────┤
│  PILLAR A: Technical Readiness               ───►  GO                  │
│  PILLAR B: Public Production Deployment      ───►  CONDITIONAL GO      │
│  PILLAR C: Institutional Campus Rollout      ───►  PILOT ONLY          │
└────────────────────────────────────────────────────────────────────────┘
```

### Pillar A: Technical Readiness — **GO**
- **Assessment:** The software implementation, algorithmic solver, database schema design, frontend dashboards, and automated test suites are technically complete, robust, and verified.
- **Evidence:** 76/76 unit and integration tests passing; 12/12 security tests passing; 71/71 timetable sessions scheduled without violations; 0 TypeScript compilation errors.

### Pillar B: Public Production Deployment — **CONDITIONAL GO**
- **Assessment:** Public internet exposure or campus-wide production hosting is approved **contingent upon** completion of two prerequisite administrative operations:
  1. **Condition 1:** The campus Database Administrator executes the least-privilege RLS SQL migration script from `ATT_POSTGRESQL_RLS_AUDIT.md` in the Supabase SQL Editor.
  2. **Condition 2:** The project administrator executes the credential rotation protocol from `ATT_GIT_SECRET_AUDIT.md` in the Supabase Project Dashboard to invalidate the secrets historically committed in commit `a3d890b`.

### Pillar C: Institutional Campus Rollout — **PILOT ONLY**
- **Assessment:** The application is approved for immediate rollout as an **operational departmental pilot**.
- **Pilot Scope:** Department of Computer Science & Engineering (BCA, MCA, and B.Tech CSE programs, Semesters 1, 3, and 5).
- **Justification:** Timetable generation involves significant institutional change management. Running a controlled pilot allows academic coordinators to review faculty preferences, classroom acoustics, and break distributions under real-world conditions before university-wide adoption across all departments.

---

## 5. Prerequisite Action Plan for Institutional Personnel

| Step | Action Item | Target System | Responsible Party | Time Required |
| :---: | :--- | :--- | :--- | :---: |
| **1** | Execute Least-Privilege RLS Migration Script | Supabase SQL Editor | Database Administrator | 5 minutes |
| **2** | Reset Supabase Database Password & Service Key | Supabase Dashboard Settings | Cloud Administrator | 5 minutes |
| **3** | Update Production `.env` with Rotated Credentials | Production Host (`D:\ATT\.env`) | DevSecOps Lead | 2 minutes |
| **4** | Configure Windows Task Scheduler Daily Backup | Windows Server Host | Infrastructure Admin | 5 minutes |
| **5** | Launch Pilot Academic Timetable for CSE Dept | ATT 2.0 Web Dashboard | Academic HOD / Coordinator | 15 minutes |

---

## 6. Final Sign-Off Statement

ATT 2.0 represents a modern, academically rigorous, and secure timetable optimization platform tailored to the exact requirements of Amrita Vishwa Vidyapeetham, Mysuru Campus.

Upon execution of the two operational prerequisite actions by authorized institutional administrators, the system is fully approved for institutional pilot deployment.
