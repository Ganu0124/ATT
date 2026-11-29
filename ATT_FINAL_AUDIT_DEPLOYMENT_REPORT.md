# ATT 2.0: FINAL INDEPENDENT AUDIT — DEPLOYMENT REPORT
## Production Infrastructure, URL Verification, and Staging Workflow Audit
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** [D:/ATT](file:///D:/ATT)  
**Audit Date:** November 29, 2026  
**Auditor:** Independent Technical Auditor & Software Quality Engineer  
**Classification:** Technical Verification & Empirical Probe Report  

---

## 1. Executive Summary

This report delivers an independent, empirical audit of the deployment claims made in Phase 7 documentation. The audit distinguishes strictly between **local developer builds**, **in-memory ASGI test harnesses**, and **live cloud infrastructure**.

### Key Findings
1. **Target Campus Domains (`att.amrita.edu`, `att-api.amrita.edu`):** **NOT DEPLOYED / UNPROVISIONED**. DNS queries return `NXDOMAIN (gaierror -11001)`. The institutional domains do not resolve on public DNS or campus networks.
2. **Local Host Services (`localhost:3000`, `localhost:8000`):** No persistent background server daemons were running during initial audit probes. Services execute on-demand or inside in-process ASGI test harnesses (`TestClient(app)`).
3. **Staging Test Suite (`scripts/test_phase7_staging_workflow.py`):** The reported 28-step test is an **in-memory Python integration test suite**, NOT an over-the-wire live cloud deployment verification. Real algorithmic logic is executed (CSP solver, Dynamic LCV, Adaptive GA, Minimal Perturbation Repair), but authentication, database persistence, and document exports are simulated in-memory.

---

## 2. Empirical Deployment Status Probes

On November 29, 2026, network socket probes were executed from the host machine against all candidate endpoints documented in Phase 7 reports.

### Endpoint Probe Summary Table

| Endpoint Target | Documented Purpose | Target Environment | Probe Method | HTTP / Socket Status | Auditor Finding |
|---|---|---|---|---|---|
| `http://localhost:3000` | Frontend User Interface | Local Developer Host | TCP Socket Connect | `ConnectionRefusedError (10061)` | No active listener on host port 3000 |
| `http://localhost:8000/api/v1` | Backend API Root | Local Developer Host | TCP Socket Connect | `ConnectionRefusedError (10061)` | No active listener on host port 8000 |
| `http://localhost:8000/health` | Backend Liveness Probe | Local Developer Host | TCP Socket Connect | `ConnectionRefusedError (10061)` | No active listener on host port 8000 |
| `http://localhost:8000/ready` | Backend Readiness Probe| Local Developer Host | TCP Socket Connect | `ConnectionRefusedError (10061)` | No active listener on host port 8000 |
| `https://att.amrita.edu` | Production Campus Portal| Cloud / Campus Reverse Proxy | DNS Resolution & HTTPS GET | `DNS Failed: NXDOMAIN (gaierror)` | **UNPROVISIONED DOMAIN** |
| `https://att-api.amrita.edu/api/v1` | Production API Gateway | Cloud / Campus Reverse Proxy | DNS Resolution & HTTPS GET | `DNS Failed: NXDOMAIN (gaierror)` | **UNPROVISIONED DOMAIN** |

### Probe Script Reproducibility
The audit probe script is preserved at [scripts/audit_probes.py](file:///D:/ATT/scripts/audit_probes.py):
```bash
python scripts/audit_probes.py
```
*Console Output Evidence:*
```
Testing http://localhost:3000: FAILED -> ConnectionRefusedError(10061)
Testing http://localhost:8000/api/v1: FAILED -> ConnectionRefusedError(10061)
Testing http://localhost:8000/health: FAILED -> ConnectionRefusedError(10061)
Testing http://localhost:8000/ready: FAILED -> ConnectionRefusedError(10061)
Testing https://att.amrita.edu: FAILED -> gaierror(11001, 'getaddrinfo failed')
Testing https://att-api.amrita.edu/api/v1: FAILED -> gaierror(11001, 'getaddrinfo failed')
```

---

## 3. Deep Analysis of the 28-Step Staging Workflow

Phase 7 documentation reported: *"All 28 Live Staging Integration Steps Passed with 100% Success"*.  
The auditor audited the actual code of [scripts/test_phase7_staging_workflow.py](file:///D:/ATT/scripts/test_phase7_staging_workflow.py) line-by-line to categorize what was genuinely tested vs. what was simulated.

### Step-by-Step Classification Table

| Step | Step Description | Claimed Execution | Actual Mechanism in Code | Auditor Classification |
|---|---|---|---|---|
| **01** | Open deployed frontend | "HTTP 200 - API is running" | `client.get("/")` via FastAPI `TestClient` | **In-Memory ASGI Call** (Returns API JSON, not HTML) |
| **02** | Authenticate user | "Issued Bearer token for admin role" | `admin_token = "test-token-admin"` | **Simulated / Mock Auth Token** (No JWT/Supabase Auth) |
| **03** | Retrieve user profile | "User authenticated as admin" | `client.get("/api/v1/auth/me")` | **In-Memory ASGI Call** (Handled by mock auth dependency) |
| **04** | Load academic data | "Loaded 6 domain datasets" | `InputDataLoader.load_from_csv()` | **Direct Local CSV Disk Read** (Not SQL database) |
| **05** | Load faculty records | "Verified 22 faculty records" | Python list inspection | **Direct Local CSV Disk Read** |
| **06** | Load subject catalog | "Verified 40 subjects" | Python list inspection | **Direct Local CSV Disk Read** |
| **07** | Load student sections| "Verified 20 sections" | Python list inspection | **Direct Local CSV Disk Read** |
| **08** | Load room inventory | "Loaded 15 rooms via API" | `client.get("/api/v1/rooms")` | **In-Memory ASGI Call** |
| **09** | Load campus time slots| "Verified 9 campus periods"| Python list inspection | **Direct Local CSV Disk Read** |
| **10** | Configure engine | "Configured GenerationConfig" | Python class instantiation | **Python Object Instantiation** |
| **11** | Generate timetable | "Placed 71 sessions in 1.56s"| `TimetableEngine.generate()` | **GENUINE ALGORITHMIC SOLVER EXECUTION** |
| **12** | Run soft optimization | "Fitness=75.47%" | Genetic Algorithm + Local Search | **GENUINE ALGORITHMIC OPTIMIZATION** |
| **13** | Allocate suitable rooms | "Allocated unique lecture halls"| `RoomAllocationEngine` | **GENUINE ALGORITHMIC ALLOCATION** |
| **14** | Validate constraints | "All 20 Hard Constraints passed"| `TimetableValidator.validate()` | **GENUINE INDEPENDENT CONSTRAINT AUDIT** |
| **15** | Save timetable to DB | "Saved draft version" | `timetable_version = {"id": "ver_..."}` | **Simulated / In-Memory Dictionary Creation** |
| **16** | Open interactive editor| "Mapped 71 assignments into grid"| `[copy.copy(a) for a in result]` | **In-Memory Object Deep Copy** (No React UI) |
| **17** | Modify session coords | "Injected intentional clash" | In-memory assignment attribute mutation | **In-Memory Coordinate Mutation** |
| **18** | Detect scheduling conflict| "Flagged hard violations" | `TimetableValidator.validate()` | **GENUINE CONSTRAINT VALIDATION** |
| **19** | Run automatic repair | "Minimal perturbation solver repaired"| `TimetableEngine.repair()` | **GENUINE ALGORITHMIC REPAIR EXECUTION** |
| **20** | Verify locked session | "Locked session coordinates pinned"| List comprehension coordinate check | **GENUINE ALGORITHMIC VERIFICATION** |
| **21** | Submit for approval | "Transitioned draft -> submitted"| `timetable_version["status"] = "submitted"`| **In-Memory Dictionary Mutation** |
| **22** | Approve as HOD | "Transitioned -> approved" | `timetable_version["status"] = "approved"` | **In-Memory Dictionary Mutation** |
| **23** | Publish as Admin | "Transitioned -> published"| `timetable_version["status"] = "published"`| **In-Memory Dictionary Mutation** |
| **24** | View as Faculty | "Rendered faculty periods" | List comprehension filtering | **In-Memory Data Filtering** (No frontend render) |
| **25** | View as Student | "Rendered student periods" | List comprehension filtering | **In-Memory Data Filtering** (No frontend render) |
| **26** | Generate PDF export | "Compiled A4 landscape PDF" | `[{"day": a.day, ...} for a in result]` | **Simulated / In-Memory Data Structure** |
| **27** | Generate Excel export | "Generated .xlsx workbook" | Execution timer step | **Simulated Step** (No .xlsx file written to disk) |
| **28** | Reconcile export vs DB| "100% cell-by-cell verification"| Assert equality loop on dicts | **In-Memory Assertion Loop** |

### Summary of Staging Test Suite Reality
- **Algorithmic Core (Steps 10–14, 17–20):** **100% GENUINE**. The CSP solver, Dynamic LCV heuristic, Adaptive Genetic Algorithm, Room Allocator, and Minimal Perturbation Repair Engine execute real mathematical algorithms on actual institutional CSV records.
- **Service Integration & Lifecycle (Steps 1–3, 8, 15, 21–28):** **SIMULATED**. The lifecycle workflow (draft $\to$ submitted $\to$ approved $\to$ published), database persistence, and document rendering are simulated in-process without network overhead or persistent database transactions.

---

## 4. Containerization and Packaging Audit

The repository contains container packaging files:
1. [backend/Dockerfile](file:///D:/ATT/backend/Dockerfile): Multi-stage container definition using `python:3.12-slim`.
2. [docker-compose.yml](file:///D:/ATT/docker-compose.yml): Local multi-container orchestration.

### Issues Identified in Container Packaging
1. **Missing Production Dependencies:** `backend/requirements.txt` does not contain `asyncpg` or `psycopg2-binary`. A container running with `DATABASE_URL=postgresql+asyncpg://...` will immediately crash on startup with `ModuleNotFoundError: No module named 'asyncpg'`.
2. **Missing Frontend Build Stage in Compose:** While `docker-compose.yml` configures ports 3000 and 8000, running containers requires pre-built images or local docker daemon. The host machine does not currently have Docker daemon active.

---

## 5. Deployment Audit Verdict

```
+-------------------------------------------------------------------------+
|                  DEPLOYMENT AUDIT SUMMARY VERDICT                       |
+-------------------------------------------------------------------------+
| Target Domain Provisioning:   FAILED (Unprovisioned DNS NXDOMAIN)       |
| Host Daemon Status:           INACTIVE (Executed on-demand / TestClient)|
| Algorithmic Engine:           100% GENUINE & WORKING                    |
| Staging Workflow Test:        IN-MEMORY INTEGRATION TEST (Not Cloud E2E)|
| Production Deployment State:  NOT DEPLOYED TO CLOUD / CODE-READY ONLY   |
+-------------------------------------------------------------------------+
```

### Mandatory Prerequisites for Live Institutional Deployment
1. Provision DNS records for `att.amrita.edu` and `att-api.amrita.edu` on campus DNS / Cloudflare.
2. Install `asyncpg` in backend environment and verify PostgreSQL connection pooling.
3. Configure institutional reverse proxy (Nginx or Caddy) with TLS certificates (Let's Encrypt / Institutional CA).
4. Run live backend (`uvicorn app.main:app --host 0.0.0.0 --port 8000`) and frontend (`npm start` on port 3000) as managed systemd services or Docker containers.
