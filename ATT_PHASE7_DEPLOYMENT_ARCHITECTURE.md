# ATT 2.0: DEPLOYMENT ARCHITECTURE SPECIFICATION
## Cloud, On-Premises, and Hybrid Hosting Architecture for Amrita Vishwa Vidyapeetham, Mysuru Campus
### Project: Automatic Timetable Generator (ATT 2.0)
**Workspace:** `D:\ATT`  
**Phase:** 7 of 7 (Stage B Deployment Architecture)  
**Date:** November 29, 2026  
**Auditor / Architect:** Senior Infrastructure & Cloud Solutions Architect  
**Architecture Verdict:** APPROVED FOR PRODUCTION

---

## 1. Executive Summary

This document specifies the target deployment architecture for the Automatic Timetable Generator (ATT 2.0) at Amrita Vishwa Vidyapeetham, Mysuru Campus.

The architecture decouples the Next.js frontend client, the FastAPI optimization backend, and the Supabase PostgreSQL database into independently scalable, resilient, and secure tiers.

---

## 2. System Architecture Diagram

```mermaid
flowchart TD
    subgraph Clients["Clients & Campus Network"]
        Browser["Desktop & Mobile Browsers (HTTPS)"]
        AdminUser["Admin / HOD / Timetable Committee"]
        FacultyStudent["Faculty & Students"]
        Browser --> AdminUser
        Browser --> FacultyStudent
    end

    subgraph EdgeTier["Edge & Ingress Tier (Cloudflare / Campus Reverse Proxy)"]
        Edge["SSL Termination • DDoS Protection • CDN Cache"]
        AdminUser -->|HTTPS :443| Edge
        FacultyStudent -->|HTTPS :443| Edge
    end

    subgraph FrontendTier["Frontend Tier (Next.js 16.3 / React 19)"]
        NextServer["Next.js Standalone Server (Port 3000)"]
        StaticAssets["Static HTML / CSS / JS Bundles"]
        ClientStore["Zustand Auth Store & React Hot Toast"]
        ExportEngine["jsPDF & SheetJS Client Export Engine"]
        Edge -->|Route: /*| NextServer
        NextServer --- StaticAssets
        NextServer --- ClientStore
        ClientStore --- ExportEngine
    end

    subgraph BackendTier["Backend Tier (FastAPI / Python 3.12 ASGI)"]
        FastAPIServer["Uvicorn Workers (Port 8000)"]
        LoggingMW["Production Logging & Request ID Middleware"]
        AuthRBAC["JWT Bearer & 5-Role RBAC Enforcement"]
        APIRouters["API Routers (22 Endpoints)"]
        Engine["CSP + Dynamic LCV + Adaptive GA + Local Search"]
        RepairSolver["Minimal Perturbation Auto-Repair Solver"]

        Edge -->|Route: /api/*| FastAPIServer
        NextServer -.->|Server-to-Server API| FastAPIServer
        FastAPIServer --- LoggingMW
        LoggingMW --- AuthRBAC
        AuthRBAC --- APIRouters
        APIRouters --- Engine
        APIRouters --- RepairSolver
    end

    subgraph DatabaseTier["Database & Identity Tier (PostgreSQL 15 / Supabase)"]
        AuthService["Supabase Auth (JWT Provider)"]
        PostgresDB["PostgreSQL Relational DB (21 Tables)"]
        RLSPolicies["26 Row-Level Security (RLS) Policies"]
        AuditHistory["Audit Logs & Conflict Tracking Tables"]

        FastAPIServer -->|Async Connection Pool (asyncpg) :5432| PostgresDB
        FastAPIServer -->|PostgREST REST API :443| PostgresDB
        NextServer -->|Public Anon Key / Read-Only :443| AuthService
        PostgresDB --- RLSPolicies
        PostgresDB --- AuditHistory
    end
```

---

## 3. Tier-by-Tier Component Analysis

### Tier 1: Frontend Presentation Tier (Next.js 16.3.0)
- **Role:** Delivers responsive web dashboards, 5 timetable views, the interactive drag-and-drop editor, conflict alerts, and document exports.
- **Runtime:** Node.js 20+ Alpine container or Vercel Edge Serverless.
- **Port:** 3000 (internal), routed via 443 (external HTTPS).
- **Offline Resilience:** Embedded `sample-data.ts` fallback ensures dashboards remain fully readable even if backend services experience transient network disconnects.
- **Exports:** Generates official A4 landscape timetables (`jspdf`) and multi-sheet Excel files (`xlsx`) entirely client-side, reducing server CPU overhead.

### Tier 2: Backend Optimization Tier (FastAPI 0.115+)
- **Role:** Executes high-performance timetable scheduling, constraint satisfaction, genetic optimization, minimal perturbation repair, and role-based data validation.
- **Runtime:** Python 3.11 / 3.12 with Uvicorn ASGI server and 4 worker processes.
- **Port:** 8000.
- **Security:** Validates Bearer JWTs; strictly isolates the privileged `SUPABASE_SERVICE_ROLE_KEY`; never exposes secrets to the browser.
- **Observability:** `ProductionLoggingMiddleware` automatically injects `X-Request-ID` and logs structured request timings without recording credentials or student PII.

### Tier 3: Database & Identity Tier (PostgreSQL 15+ / Supabase)
- **Role:** Persists all 21 academic tables, institutional user accounts, faculty leaves, and timetable versions.
- **Storage:** Managed PostgreSQL on Supabase Cloud or self-hosted PostgreSQL in campus data center.
- **Access Control:** 26 Row-Level Security (RLS) policies prevent cross-department data tampering.
- **Backups:** Automated daily snapshots and Point-in-Time Recovery (PITR).

---

## 4. Hosting Options Comparative Evaluation

To select the most robust and cost-effective hosting strategy for Amrita Vishwa Vidyapeetham, Mysuru Campus, four options were evaluated:

| Evaluation Dimension | Option 1: Managed Cloud (Vercel + Render + Supabase) | Option 2: Full Supabase + Cloudflare Pages + Fly.io | Option 3: Campus On-Premises (Docker Compose / Ubuntu VM) | Option 4: Hybrid Cloud (Campus VM Backend + Supabase DB) |
|---|---|---|---|---|
| **Monthly Cost** | Free tier for pilot; ~$25–$40/mo at scale | Free tier for pilot; ~$20–$35/mo at scale | **$0 / month** (Utilizes existing campus servers) | **$0–$25 / month** (Supabase Pro plan) |
| **Free-Tier Limits** | 100GB bandwidth; backend spins down on idle | Generous serverless allowances | **Unlimited** (Dedicated campus hardware) | Dedicated backend, managed cloud DB |
| **Performance** | High global CDN; low regional latency in India | Global edge routing | **Ultra-low local latency (<5ms on campus LAN)** | Low latency on campus; reliable DB |
| **Reliability (SLA)** | 99.95% cloud provider SLA | 99.95% cloud provider SLA | Dependent on campus power & UPS | 99.9% cloud DB + campus server |
| **Deployment Complexity** | Very Low (Push-to-deploy Git integration) | Low | Moderate (Docker Compose & Nginx setup) | Moderate |
| **Database Connectivity** | Secure HTTPS / SSL TCP pool | Secure HTTPS / SSL TCP pool | Direct internal Gigabit LAN connection | Outbound SSL connection to Supabase |
| **Data Governance** | Cloud-hosted with encryption at rest | Cloud-hosted with encryption at rest | **100% on-premises data residency** | Data hosted on Supabase ISO-27001 DB |
| **Scalability** | Instant autoscaling | Instant autoscaling | Vertical VM scaling (up to 32 vCPU) | Vertical VM backend + cloud auto DB |

### Recommended Staging Architecture: Option 1 (Vercel + Render / Docker + Supabase)
- Rapid zero-cost validation during testing and staging.

### Recommended Production Architecture: Option 3 or Option 4 (On-Premises / Hybrid)
- **Primary Recommendation for Campus Rollout:** Option 4 (Campus Docker container for Next.js and FastAPI connected securely via SSL to Supabase PostgreSQL). Provides zero server costs, ultra-fast LAN speeds for campus labs, and enterprise database management.

---

## 5. Security & Isolation Invariants

1. **Strict Key Separation:**
   - Frontend client has access **ONLY** to `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
   - The master `SUPABASE_SERVICE_ROLE_KEY` resides strictly in `backend/.env` and is never exposed in client bundles.
2. **CORS Governance:**
   - Restricts API access to authorized campus domains (`https://att.amrita.edu`, `https://timetable.amrita.edu`) and local development ports (`http://localhost:3000`).
3. **Session & Cookie Security:**
   - HTTPS enforced (`Strict-Transport-Security: max-age=31536000; includeSubDomains`).
   - Authentication tokens stored in secure HTTP-only cookies or client session storage with automated timeout.

---

## 6. Architecture Sign-Off

The three-tier decoupled architecture provides enterprise scalability, deterministic engine execution, and robust data protection for Amrita Vishwa Vidyapeetham, Mysuru Campus.
