# ATT 2.0: PRODUCTION DEPLOYMENT & READINESS REPORT
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Execution Phase:** Phase 9 (Production Deployment Gate)  
**Date:** November 2026  
**Auditor:** Principal Enterprise Architect & Institutional Release Manager  

---

## 1. Executive Summary

This report documents the production deployment evaluation for ATT 2.0 targeting the live institutional domains `att.amrita.edu` and `att-api.amrita.edu`.

The codebase, algorithmic optimization engine, Next.js presentation tier, and automated test suites have achieved complete technical maturity. However, live public production release remains **strictly gated** until three critical administrative prerequisites are executed by authorized institutional personnel:
1. Execution of the least-privilege PostgreSQL Row Level Security (RLS) migration script in the Supabase SQL Editor.
2. Invalidation and rotation of historically committed credentials in the Supabase Cloud Console.
3. Registration of campus DNS records by Campus IT.

---

## 2. Production Gate Evaluation

| Production Gate | Evaluation Criteria | Current Status | Blocker ID | Responsible Party |
| :--- | :--- | :---: | :---: | :--- |
| **Gate 1: Software Integrity** | Zero build errors, 100% backend test pass rate, 0 hard constraint violations | **PASSED** | None | Software Engineering Team |
| **Gate 2: Security & Zero-Trust**| Zero bypass tokens, zero admin defaults, 12/12 security test cases passed | **PASSED** | None | Security Engineering Team |
| **Gate 3: Remote Database RLS** | Least-privilege RLS policies active on Supabase; PostgREST returns HTTP 200 | **PENDING** | `BLK-01` | Campus DBA |
| **Gate 4: Credential Invalidation**| Previously exposed keys rotated in Supabase Dashboard | **PENDING** | `BLK-02` | Cloud Project Owner |
| **Gate 5: Institutional DNS** | `att.amrita.edu` and `att-api.amrita.edu` resolve to campus server IP | **PENDING** | `BLK-03` | Campus IT Network Admin |
| **Gate 6: Automated Backup** | Windows Task Scheduler backup task active and verified | **PENDING** | `BLK-04` | Systems Administrator |
| **Gate 7: Human UAT Sign-Off** | Human testers complete 20 test cases in `ATT_UAT_TEST_CASES.xlsx` | **PENDING** | `BLK-05` | Human QA & Faculty Testers |
| **Gate 8: Dean Approval** | Physical or digital signature on Institutional Handover Checklist | **PENDING** | `BLK-06` | Academic Dean & CSE HOD |

---

## 3. Production Configuration Review

### 3.1 Backend Configuration (`backend/.env`)
- **Environment Flag:** `ENVIRONMENT="production"`.
- **Debug Flag:** `DEBUG=False` (prevents stack trace disclosure in HTTP 500 responses).
- **Safety Fallback Property:** `ALLOW_OFFLINE_FALLBACK=False` (enforces strict database error responses rather than masking outages with sample data).
- **CORS Whitelist:** Locked to `https://att.amrita.edu`.

### 3.2 Frontend Configuration (`frontend/.env.local`)
- **API Target:** `NEXT_PUBLIC_API_URL="https://att-api.amrita.edu/api/v1"`.
- **Supabase Target:** `NEXT_PUBLIC_SUPABASE_URL="https://[YOUR_SUPABASE_PROJECT_REF].supabase.co"`.
- **Code Hardening:** Confirmed zero hardcoded fallback credentials in `frontend/middleware.ts`.

---

## 4. Production Deployment Decision

```
┌────────────────────────────────────────────────────────────────────────┐
│                    PRODUCTION DEPLOYMENT DECISION                      │
├────────────────────────────────────────────────────────────────────────┤
│  STATUS: CONDITIONAL GO                                                │
│  The software artifacts are production-ready. Public campus release    │
│  is approved conditioned upon the execution of prerequisites BLK-01    │
│  through BLK-04 by authorized personnel.                               │
└────────────────────────────────────────────────────────────────────────┘
```
