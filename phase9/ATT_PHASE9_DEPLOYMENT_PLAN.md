# ATT 2.0: PHASE 9 MASTER DEPLOYMENT PLAN
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Execution Phase:** Phase 9 (Controlled Deployment, Human UAT, and Institutional CSE Pilot)  
**Date:** November 2026  
**Auditor & Lead Architect:** Enterprise Infrastructure & Quality Assurance Group  

---

## 1. Executive Mission & Strategic Scope

The mission of Phase 9 is to transition ATT 2.0 from a validated development baseline into an institutionally supervised, securely deployed, and operationally monitored pilot for the Department of Computer Science & Engineering (CSE) at Amrita Vishwa Vidyapeetham, Mysuru Campus.

Phase 9 strictly adheres to a zero-feature-creep policy: no unnecessary new features are developed. All operational energy is focused exclusively on environment separation, security acceptance, database activation, reverse proxy routing, backup automation, human user acceptance testing, administrator training, and supervised 4-week pilot performance tracking.

---

## 2. Multi-Tier Environment Architecture

To protect production academic integrity and satisfy institutional compliance, the system is architected across three strictly separated tiers:

```mermaid
graph TD
    subgraph Development [Development Environment]
        DevFront["Next.js Dev Server (localhost:3000)"]
        DevBack["FastAPI Backend (localhost:8000)"]
        DevDB["Local SQLite / Synthetic Datasets"]
    end

    subgraph Staging [Staging Environment]
        StageFront["Staging Frontend (localhost:3000 / staging-att)"]
        StageBack["Staging API (localhost:8000 / staging-att-api)"]
        StageDB["Isolated Test DB / Staging Supabase Project"]
        StageUAT["Human UAT Test Suite (20 Test Cases)"]
    end

    subgraph Production [Production Environment]
        ProdCaddy["Caddy Reverse Proxy (att.amrita.edu)"]
        ProdFront["Next.js Production Node Service (Port 3000)"]
        ProdBack["FastAPI Production Service (Port 8000)"]
        ProdDB["Supabase PostgreSQL 15 (RLS Least Privilege)"]
        ProdDR["Automated Daily Backups (02:00 AM)"]
    end

    Development -.->|Code Quality Gate| Staging
    Staging -.->|Human UAT & Dean Approval Gate| Production
```

### Environment Specification Matrix

| Parameter | Development | Staging | Production |
| :--- | :--- | :--- | :--- |
| **Purpose** | Local coding, unit tests, fast feedback | Integration testing, human UAT, pilot review | Institutional live academic operations |
| **Frontend Host** | `http://localhost:3000` | `http://localhost:3000` or `staging-att.amrita.edu` | `https://att.amrita.edu` |
| **Backend Host** | `http://localhost:8000` | `http://localhost:8000` or `staging-att-api.amrita.edu` | `https://att-api.amrita.edu` |
| **Database** | SQLite (`att.db`) | Isolated test database / Staging schema | Production Supabase PostgreSQL (RLS Enforced) |
| **Data Scope** | Synthetic test data | Verified CSE pilot dataset | Official institutional records |
| **Auth Mode** | Cryptographic HS256 JWT | Cryptographic HS256 JWT | Cryptographic HS256 JWT |
| **Fallback Mode** | Sample fallback permitted | Explicit staging data | **Strict production mode** (Fallback Refused) |
| **Access Control** | Open to developers | UAT testers, HOD, Coordinators | Campus-wide role-based access |

---

## 3. Deployment Phases & Milestones

The deployment plan executes across 10 sequential stages:

```
[Stage 1: Environment & Config Verification]
       │
       ▼
[Stage 2: Staging Host Deployment & Health Probes]
       │
       ▼
[Stage 3: Supabase Database Activation & RLS Enforcement]
       │
       ▼
[Stage 4: Security Acceptance & Role-Gated Testing]
       │
       ▼
[Stage 5: Domain, TLS & Reverse Proxy Verification]
       │
       ▼
[Stage 6: Automated Backup & Restore Drill Verification]
       │
       ▼
[Stage 7: Human User Acceptance Testing (UAT)]
       │
       ▼
[Stage 8: Stakeholder Training & Attendance Tracking]
       │
       ▼
[Stage 9: Supervised 4-Week CSE Departmental Pilot]
       │
       ▼
[Stage 10: Institutional Acceptance & Final Handover]
```

---

## 4. Acceptance Gate Criteria

Before advancing across operational gates, the following objective criteria must be satisfied:

### Gate 1: Staging Readiness Gate
- [x] Backend test suite passes 100% (76/76 unit, integration, and security tests).
- [x] Next.js frontend production build compiles with 0 errors (33 static pages).
- [x] Liveness (`/health`) and readiness (`/ready`) endpoints respond with HTTP 200.
- [x] Strict production safety property verified: sample data fallback refused with HTTP 503 upon remote database query failure.

### Gate 2: Database & Security Activation Gate
- [ ] Supabase project administrator rotates exposed credentials (service key and database password).
- [ ] Database administrator executes least-privilege RLS migration script in Supabase SQL Editor.
- [ ] Direct PostgREST query on `departments` returns HTTP 200 (not 403 Forbidden).
- [x] Automated security test suite verifies 12/12 zero-trust scenarios in < 0.5s.

### Gate 3: Operations & Infrastructure Gate
- [ ] Campus IT creates DNS A-records for `att.amrita.edu` and `att-api.amrita.edu`.
- [ ] Caddy / Nginx reverse proxy terminates valid institutional TLS certificates.
- [ ] Windows Task Scheduler daily backup task registered and verified (`schtasks /query`).
- [x] Database restore drill verified in isolated test database with 100% table match.

### Gate 4: Pilot Activation Gate
- [ ] Human UAT executed across all 5 roles (20 test cases in `ATT_UAT_TEST_CASES.xlsx`).
- [ ] Zero Critical (P1) or High (P2) defects unresolved in defect register.
- [ ] Supervised training completed for Administrators (2h) and HOD/Coordinators (90m).
- [ ] Academic Dean and CSE HOD sign the Institutional Handover Checklist.
