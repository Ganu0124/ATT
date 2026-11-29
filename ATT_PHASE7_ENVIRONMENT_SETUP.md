# ATT 2.0: ENVIRONMENT CONFIGURATION & SECRETS MANAGEMENT
## Environment Setup for Development, Staging, and Production Tiers
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Phase:** 7 of 7 (Stage C Environment Configuration)  
**Security Standard:** Principle of Least Privilege (Zero Secret Leakage)  
**Date:** November 29, 2026

---

## 1. Overview & Security Invariants

The Automatic Timetable Generator (ATT 2.0) defines strict boundaries between Development, Staging, and Production environments.

### Core Security Invariants:
1. **Never commit real credentials** or `.env` files to git repositories.
2. **Never expose `SUPABASE_SERVICE_ROLE_KEY`** in frontend bundles, browser storage, or client-side environment files.
3. **Frontend variables are restricted** to public variables prefixed with `NEXT_PUBLIC_`.
4. **All secrets are validated during startup**; missing required variables immediately halt the backend with an informative error rather than failing silently.
5. **CORS origins are explicitly restricted** to approved staging and production origins.

---

## 2. Environment Variable Matrix

| Variable Name | Required By | Tier | Example Value | Description & Security Boundary |
|---|---|:---:|---|---|
| `NEXT_PUBLIC_SUPABASE_URL` | Frontend | All | `https://xyzcompany.supabase.co` | Public Supabase project REST & Auth endpoint |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Frontend | All | `eyJhbGciOiJIUzI1NiIsInR5c...` | Public Anonymous client key (restricted by RLS) |
| `NEXT_PUBLIC_API_URL` | Frontend | All | `https://att-api.amrita.edu/api/v1` | Public API base URL pointing to FastAPI backend |
| `SUPABASE_URL` | Backend | All | `https://xyzcompany.supabase.co` | Backend server URL for PostgREST & Auth operations |
| `SUPABASE_ANON_KEY` | Backend | All | `eyJhbGciOiJIUzI1NiIsInR5c...` | Server-side anonymous client token |
| `SUPABASE_SERVICE_ROLE_KEY` | Backend | Staging/Prod | `eyJhbGciOiJIUzI1NiIsInR5c...` | **CRITICAL SECRET**: Bypasses RLS for admin tasks |
| `DATABASE_URL` | Backend | All | `postgresql+asyncpg://...` | Asynchronous SQLAlchemy connection string |
| `SYNC_DATABASE_URL` | Backend | All | `postgresql://...` | Synchronous SQLAlchemy/Alembic connection string |
| `SECRET_KEY` | Backend | All | `random_64_character_hex_string` | Secret key for local JWT signing and session integrity |
| `ALGORITHM` | Backend | All | `HS256` | JWT cryptographic algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Backend | All | `480` | Access token lifespan (8 hours standard) |
| `ENVIRONMENT` | Backend | All | `development` / `staging` / `production`| Execution environment selector |
| `DEBUG` | Backend | All | `false` | Disables verbose debug modes in production |
| `ALLOWED_ORIGINS` | Backend | All | `https://att.amrita.edu` | Comma-separated list of approved CORS origins |
| `SMTP_HOST` | Backend | Optional | `smtp.gmail.com` | Institutional mail transfer agent hostname |
| `SMTP_PORT` | Backend | Optional | `587` | Secure SMTP port with STARTTLS |
| `SMTP_USER` | Backend | Optional | `notifications@amrita.edu` | System dispatch email address |
| `SMTP_PASSWORD` | Backend | Optional | `application_specific_password` | App password for mail relay (never institutional master) |

---

## 3. Tier-Specific Configuration Files

### 1. Development Environment (`.env.local` / `.env.development`)
- Intended for local developer workstations.
- Frontend API points to: `http://localhost:8000/api/v1`.
- Backend CORS allows: `http://localhost:3000`, `http://127.0.0.1:3000`.
- Database connects to development database or mock fallback.
- `DEBUG=true` permitted for local tracebacks.

### 2. Staging Environment (`.env.staging`)
- Intended for internal QA, HOD acceptance testing, and verification.
- Frontend API points to staging backend: `https://att-staging.amrita.edu/api/v1` or staging container port.
- Backend CORS allows: `https://att-staging.amrita.edu`.
- Database connects to dedicated staging database instance.
- Synthetic and benchmark datasets (71 sessions, 15–77 rooms) isolated from production records.
- `DEBUG=false`.

### 3. Production Environment (`.env.production`)
- Intended for campus-wide official schedule publication.
- Frontend API points to production backend: `https://att.amrita.edu/api/v1`.
- Backend CORS strictly limited to: `https://att.amrita.edu,https://timetable.amrita.edu`.
- Database connects to official Amrita Mysuru production database with verified physical infrastructure (56 verified rooms, 22 faculty, actual curriculum).
- Synthetic test data strictly prohibited.
- `DEBUG=false` enforced.

---

## 4. Credential Rotation Procedures

In the event of a compromised secret, credential expiry, or scheduled administrative rotation:

### 1. Supabase API Keys (Anon & Service Role)
1. Navigate to the Supabase Cloud Console: **Project Settings $\rightarrow$ API**.
2. Generate a new `service_role` key and `anon` key.
3. Update `backend/.env` with the new `SUPABASE_SERVICE_ROLE_KEY`.
4. Update `frontend/.env.local` with the new `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
5. Restart the backend ASGI worker processes (`uvicorn` or Docker containers).
6. Trigger a new frontend static build (`npm run build`).

### 2. JWT Signing Secret (`SECRET_KEY`)
1. Generate a cryptographically secure 256-bit random key:
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
2. Update `SECRET_KEY` in `backend/.env`.
3. Restart backend workers. Active user sessions will be prompted to re-authenticate.

### 3. PostgreSQL Database Master Password
1. In the Supabase Dashboard, navigate to **Project Settings $\rightarrow$ Database**.
2. Select **Reset Database Password**.
3. Update `DATABASE_URL` and `SYNC_DATABASE_URL` in `backend/.env`.
4. Test database connection via `GET /ready`.

---

## 5. Startup Secret Validation Script

The backend validates environment variables during the lifespan startup sequence. If a mandatory key is missing, startup is halted with a clear configuration message rather than crashing during an active user request.
