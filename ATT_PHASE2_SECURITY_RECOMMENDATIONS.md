# ATT 2.0: Security Audit & Configuration Review Report
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 9 — Security Audit & Credential Isolation  
**Status**: AUDITED & REMEDIATION PROPOSED  

---

## 1. Executive Summary

A security audit of the ATT credential architecture was conducted across the Next.js 16 frontend and FastAPI backend. The investigation specifically evaluated the presence of `SUPABASE_SERVICE_ROLE_KEY` in `frontend/.env.local` to determine actual exposure risk to client-side browsers and third parties.

---

## 2. Investigation Findings: Service-Role Key Exposure Analysis

### 2.1 Codebase Inspection Results
An exhaustive regex search across all frontend source files (`frontend/app/`, `frontend/components/`, `frontend/lib/`, `frontend/store/`, `frontend/hooks/`, `middleware.ts`, `next.config.ts`) returned **zero references** to `SUPABASE_SERVICE_ROLE_KEY` or `process.env.SUPABASE_SERVICE_ROLE_KEY`.

### 2.2 Next.js Environment Bundling Mechanics
In Next.js:
- Only environment variables explicitly prefixed with **`NEXT_PUBLIC_`** (such as `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`) are inlined by the compiler into the client JavaScript bundle.
- Variables lacking the `NEXT_PUBLIC_` prefix remain strictly server-side and are unreachable from browser DevTools, network payloads, or client DOM state.

### 2.3 Verified Exposure Status
- **Current Browser Exposure**: **NONE (0% Leaked)**. The key is not present in client-side bundles.
- **Architectural Risk**: **MEDIUM**. The presence of the master administrative key in a frontend project directory increases the likelihood of accidental exposure if a developer references it in an API route or server action that returns raw configuration data.

---

## 3. Backend Credential Usage

In the backend (`backend/app/core/supabase_client.py` and `backend/app/api/v1/search.py`):
- The FastAPI backend legitimately loads `SUPABASE_SERVICE_ROLE_KEY` from `backend/.env`.
- **Purpose**: Enables the automated AI scheduling engine to read cross-department availability, sections, and room records, and insert system timetable versions without being blocked by individual user-level Row Level Security (RLS) policies.
- **Backend Protection**: The backend runs behind FastAPI dependency injection (`get_current_user`, `require_admin`) and does not expose configuration keys through any public endpoint.

---

## 4. Remediation Recommendations

1. **Purge Service-Role Key from Frontend Environment**:
   - Delete line 4 (`SUPABASE_SERVICE_ROLE_KEY=...`) from `frontend/.env.local`.
   - The frontend should strictly depend on `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
2. **Restrict Backend CORS**:
   - Ensure `ALLOWED_ORIGINS` in `backend/.env` is strictly locked to trusted origins (e.g. `http://localhost:3000` in dev, `https://att.amrita.edu` in production).
3. **RLS Verification**:
   - Maintain `ENABLE ROW LEVEL SECURITY` on all 21 public tables.
   - Ensure public anonymous users can only perform read operations on published timetable versions.
   - Ensure mutating actions (room creation, timetable publishing, leave approvals) require authenticated JWTs with role `'admin'` or `'super_admin'`.
4. **Git Hygiene**:
   - Confirm `.gitignore` includes `.env`, `.env.local`, and `*.key`.
   - Both `backend/.env` and `frontend/.env.local` must remain excluded from git commits.
