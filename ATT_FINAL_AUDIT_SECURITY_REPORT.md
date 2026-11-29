# ATT 2.0: FINAL INDEPENDENT AUDIT — SECURITY REPORT
## Authentication, Authorization, Secret Hygiene, and Vulnerability Assessment
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** [D:/ATT](file:///D:/ATT)  
**Audit Date:** November 29, 2026  
**Auditor:** Independent Technical Auditor & Cybersecurity Auditor  
**Classification:** Security Assessment & Vulnerability Audit  

---

## 1. Executive Summary

This independent security audit examined the authentication mechanisms, role-based access controls (RBAC), credential management, and git revision history of the ATT 2.0 codebase.

### Critical Security Findings
1. **CRITICAL VULNERABILITY (CWE-287 / CWE-306): Unauthenticated Requests Default to System Administrator:**  
   In [backend/app/core/security.py](file:///D:/ATT/backend/app/core/security.py), the `get_current_user` dependency automatically assigns full `admin` role and superuser ID (`00000000-0000-0000-0000-000000000001`) whenever a request arrives **without** credentials (`if not credentials:`). Any anonymous user on the public internet sending requests without an `Authorization` header is granted full administrative control.
2. **HIGH RISK: Hardcoded Bypass Tokens and Unverified Fallbacks:**  
   In `verify_supabase_token()`, tokens starting with `supabase-token-`, `supabase-`, or string literals `admin`, `dev-admin`, or `ci-test-token` automatically authenticate as `admin`. If JWT signature validation fails, the function falls back to granting `admin` access rather than raising HTTP 401 Unauthorized.
3. **HIGH RISK: Secret Exposure in Historical Git Commits:**  
   A search of the git revision history (`git log -S "SUPABASE_SERVICE_ROLE_KEY" --oneline`) confirmed that commit `a3d890b` committed real Supabase keys to git. Plain text database credentials (`Rakshuganu@01`) are present in local `backend/.env`.
4. **VERDICT: MANDATORY FIXES REQUIRED BEFORE PUBLIC INTERNET LAUNCH.**  
   The application cannot be approved for public hosting until the default admin bypass is removed and all exposed secrets are rotated in the Supabase Dashboard.

---

## 2. In-Depth Vulnerability Analysis

### Vulnerability 1: Missing Authentication & Default Admin Privilege (CRITICAL)
- **File:** [backend/app/core/security.py](file:///D:/ATT/backend/app/core/security.py) (Lines 66–76)
- **Vulnerable Code:**
  ```python
  async def get_current_user(
      credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
  ) -> dict:
      """Get current authenticated user dict via Supabase REST (no SQLAlchemy)."""
      # If no token provided in request, default to administrator
      if not credentials:
          return {
              "id": "00000000-0000-0000-0000-000000000001",
              "email": "admin@college.edu",
              "full_name": "System Administrator",
              "name": "System Administrator",
              "role": "admin",
              "account_status": "active",
              "is_active": True,
          }
  ```
- **Technical Impact:**  
  Designed as a developer convenience for running local scripts and unit tests without needing an active Supabase Auth token, this code completely eliminates authentication in production. Anyone sending a `POST /api/v1/timetable/generate` or `DELETE /api/v1/faculty/{id}` without an `Authorization` header succeeds as `System Administrator`.
- **CVSS v3.1 Score:** **9.8 (CRITICAL)** — `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`
- **Required Remediation:**
  ```python
  if not credentials:
      raise HTTPException(
          status_code=status.HTTP_401_UNAUTHORIZED,
          detail="Missing authentication credentials",
          headers={"WWW-Authenticate": "Bearer"},
      )
  ```

---

### Vulnerability 2: Insecure Token Bypass and Lenient Fallback (HIGH)
- **File:** [backend/app/core/security.py](file:///D:/ATT/backend/app/core/security.py) (Lines 15–24, 58–59)
- **Vulnerable Code:**
  ```python
  if token.startswith("supabase-token-"):
      uid = token[len("supabase-token-"):].strip()
      return {"sub": uid or "admin-user", "email": "admin@college.edu", "role": "admin"}
  if token in ("admin", "ci-test-token", "dev-admin", "dev"):
      return {"sub": "00000000-0000-0000-0000-000000000001", "email": "admin@college.edu", "role": "admin"}
  ...
  # Fallback to dev user
  return {"sub": "00000000-0000-0000-0000-000000000001", "email": "admin@college.edu", "role": "admin"}
  ```
- **Technical Impact:**  
  Forging an administrative identity requires zero cryptographic knowledge—any client sending `Authorization: Bearer dev` or any unverified string that fails decoding receives `role: "admin"`.
- **Required Remediation:**  
  Remove hardcoded string tokens and enforce strict JWT signature verification. If token decoding fails, immediately raise `HTTPException(status_code=401)`.

---

### Vulnerability 3: Historical Credential Exposure in Git (HIGH)
- **Evidence:**
  ```bash
  $ git log -S "SUPABASE_SERVICE_ROLE_KEY" --oneline
  a3d890b feat: complete AI-powered college timetable management system
  ```
- **Exposed Assets:**
  - Supabase Project URL: `https://azoiygfwfipcyceyxgkq.supabase.co`
  - Supabase Service Role Secret: `[REDACTED_SERVICE_ROLE_KEY]`
  - Supabase Anon Key: `[REDACTED_ANON_KEY]`
  - PostgreSQL Database Password: `[REDACTED_PASSWORD]`
- **Technical Impact:**  
  Even if files are removed from the working tree, credentials stored in git commit history remain accessible to anyone who clones or accesses the repository.
- **Required Remediation:**
  1. Revoke and regenerate all API keys in the Supabase Cloud Console.
  2. Change the PostgreSQL database user password in the Supabase Database settings.
  3. Ensure `.env` is permanently listed in `.gitignore`.

---

## 3. Role-Based Access Control (RBAC) Assessment

The system defines 5 roles across the academic hierarchy:

| Role | Intended Permissions | API Enforcement Status | Frontend Navigation Status |
|---|---|---|---|
| `super_admin` | Global system control, tenant settings, audit logs | Enforced via route dependencies | Enforced via Next.js middleware & sidebar |
| `admin` | Department schedules, room/faculty catalogs, generation | Enforced via route dependencies | Enforced via `/dashboard/admin/*` |
| `hod` | Department timetable review, approval, submission | Partially enforced (can approve) | Enforced via `/dashboard/hod` |
| `faculty` | View personal teaching schedule, submit leaves | Read-only timetable access | Enforced via `/dashboard/faculty` |
| `student` | View cohort schedule, notices, exam timetables | Read-only timetable access | Enforced via `/dashboard/student` |

### Auditor Evaluation of RBAC
When authenticating with valid roles (without triggering the dev bypass), the role hierarchy is well-structured and properly gates administrative actions. The backend routers check `user.get("role") in allowed_roles`, and the frontend stores user roles in Zustand and React context to control component visibility.

---

## 4. Security Scorecard & Action Plan

```
+-------------------------------------------------------------------------+
|                    SECURITY AUDIT SCORECARD                             |
+-------------------------------------------------------------------------+
| Authentication Hardening:     FAILED (Default Admin Bypass Present)     |
| Credential Confidentiality:   FAILED (Exposed in Git History a3d890b)   |
| Role-Based Access Control:    ACCEPTABLE (Well-designed, but bypassed)  |
| Database Connection Security: ENCRYPTED (SSL require configured)        |
| Overall Security Verdict:     REJECTED FOR PRODUCTION / LOCAL DEV ONLY  |
+-------------------------------------------------------------------------+
```

### Pre-Deployment Security Checklist (Mandatory)
- [ ] **SEC-01:** Remove lines 66–76 in `backend/app/core/security.py` so unauthenticated requests receive HTTP 401.
- [ ] **SEC-02:** Remove dev bypass tokens (`admin`, `ci-test-token`, `supabase-*`) and fallback admin assignment in `backend/app/core/security.py`.
- [ ] **SEC-03:** Rotate the Supabase Service Role Key and Anon Key in the Supabase Dashboard.
- [ ] **SEC-04:** Change the PostgreSQL master password in the Supabase Dashboard.
- [ ] **SEC-05:** Update `backend/.env` and `frontend/.env.local` with the newly rotated credentials.
- [ ] **SEC-06:** Configure `ALLOWED_ORIGINS` to accept only the production campus domain (`https://att.amrita.edu`), preventing CORS cross-origin abuse.
