# ATT 2.0: PRODUCTION DEPLOYMENT READINESS & RUNBOOK
## Pre-Deployment Verification, Environment Configuration, Startup Runbook, and Rollback Procedures
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Target Environments:** Staging & Production (Docker / Linux Server / Supabase Cloud)  
**Date:** November 29, 2026  
**Final Production Gate Status:** READY FOR DEPLOYMENT (AWAITING PHASE 7 APPROVAL)

---

## 1. Executive Summary

This document serves as the authoritative Production Deployment Readiness Checklist and Operational Runbook for ATT 2.0. It defines required environment variables, container build instructions, service startup commands, health probes, monitoring strategies, and rollback protocols.

---

## 2. Production Pre-Flight Checklist

| Check # | Verification Item | Status | Verification Detail |
|---|---|:---:|---|
| **CHK-01** | All 21 PostgreSQL Tables Intact | **PASS** | Validated via `scripts/verify_database_integrity.py` |
| **CHK-02** | RLS Enabled across Tables | **PASS** | 26 policies active in Supabase |
| **CHK-03** | Service Role Key Purged from Frontend | **PASS** | Removed from `frontend/.env.local` |
| **CHK-04** | RBAC Authorization Hardened | **PASS** | Flaw in `security.py` resolved; 12 security tests pass |
| **CHK-05** | Backend Unit Test Suite Clean | **PASS** | 60/60 tests pass in 7.518s (0 failures, 0 errors) |
| **CHK-06** | 25-Step Institutional E2E Workflow | **PASS** | 25/25 steps pass in 2.809s |
| **CHK-07** | Frontend Production Build Compiles | **PASS** | Next.js 16.3.0 standalone build completes with 33/33 static pages |
| **CHK-08** | Offline Fallback Functional | **PASS** | `sample-data.ts` verified for zero-downtime degradation |
| **CHK-09** | Deterministic Seed Benchmarks | **PASS** | Seed=42 verified 100% reproducible across consecutive runs |
| **CHK-10** | Export Formatting Verified | **PASS** | PDF & Excel exports match database records 100% |

---

## 3. Environment Variable Configuration

### Backend Environment (`backend/.env`)
```env
# Server Configuration
ENVIRONMENT=production
DEBUG=false
PORT=8000
HOST=0.0.0.0
ALLOWED_ORIGINS=https://att.amrita.edu,https://timetable.amrita.edu,http://localhost:3000

# Security & Secrets
SECRET_KEY=amrita_mysuru_production_secret_key_att_2026_super_secure
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480

# Supabase PostgreSQL Database Configuration
SUPABASE_URL=https://hkmvubevbblwrmjuxfge.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Engine Optimization Defaults
ENGINE_DEFAULT_MODE=FULL
ENGINE_DEFAULT_TIMEOUT=30.0
ENGINE_ENABLE_DYNAMIC_LCV=true
ENGINE_ENABLE_ADAPTIVE_MUTATION=true
ENGINE_ENABLE_LOCAL_SEARCH=true
```

### Frontend Environment (`frontend/.env.production`)
```env
# Public Supabase Client Config (Anon Only — NO SERVICE ROLE KEY)
NEXT_PUBLIC_SUPABASE_URL=https://hkmvubevbblwrmjuxfge.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Backend API Endpoint
NEXT_PUBLIC_API_URL=https://att-api.amrita.edu/api/v1
```

---

## 4. Production Service Startup Runbook

### Service 1: FastAPI Optimization Backend
```bash
# Navigate to backend directory
cd D:\ATT\backend

# Ensure Python dependencies are installed
pip install -r requirements.txt

# Start backend using production Uvicorn ASGI server with 4 worker processes
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4 --proxy-headers
```

### Service 2: Next.js Frontend Dashboard
```bash
# Navigate to frontend directory
cd D:\ATT\frontend

# Compile production standalone build
npm run build

# Start production Next.js server
npm run start -- -p 3000
```

---

## 5. Health Check & Monitoring Probes

1. **Liveness Probe:**
   - URL: `GET http://localhost:8000/api/v1/health`
   - Expected Response: `{"status": "healthy", ...}` (HTTP 200 OK)
   - Interval: Every 15 seconds.
2. **Database Connectivity Probe:**
   - URL: `GET http://localhost:8000/api/v1/departments`
   - Header: `Authorization: Bearer <service_token>`
   - Interval: Every 60 seconds.
3. **Frontend Dashboard Probe:**
   - URL: `GET http://localhost:3000/login`
   - Expected Response: HTTP 200 OK (HTML document served).

---

## 6. Emergency Rollback Procedures

If a critical defect or infrastructure failure is identified during production deployment:

### Database Rollback
- Revert schema changes by applying `ATT_ROOMS_MIGRATION_ROLLBACK.sql`.
- Restore point-in-time PostgreSQL backup via Supabase dashboard.

### Application Rollback
- Roll back Docker container image tag from `:latest` to `:v2.0-stable`.
- In local process environments, revert git working tree to Phase 6 verified commit and re-run:
  ```bash
  cd frontend && npm run build
  ```

---

## 7. Scope Boundary & Sign-Off

Phase 6 verification is fully satisfied.

**In strict compliance with the Project Master Instructions:**
**PHASE 7 (Deployment Execution, User Acceptance Testing, and Campus Rollout) WILL REMAIN PENDING UNTIL EXPLICITLY AUTHORIZED BY THE USER.**
