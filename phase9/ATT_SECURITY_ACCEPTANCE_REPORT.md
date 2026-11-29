# ATT 2.0: SECURITY ACCEPTANCE & ZERO-TRUST VERIFICATION REPORT
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Execution Phase:** Phase 9 (Security Acceptance Gate)  
**Date:** November 2026  
**Auditor:** Information Security & Cryptographic Systems Specialist  

---

## 1. Executive Summary

This report documents the rigorous security acceptance testing performed on the ATT 2.0 application prior to staging and pilot release. The system was evaluated against zero-trust standards, OWASP API Security Top 10 recommendations, and institutional Role-Based Access Control (RBAC) policies.

All 12 mandated security scenarios in [backend/tests/test_final_security_verification.py](file:///D:/ATT/backend/tests/test_final_security_verification.py) were executed independently, achieving a **100% pass rate** in 0.423 seconds. 

All development bypass tokens (`test-token-*`, `admin`, `dev`, `ci-test-token`, `supabase-*`) and default administrative user fallbacks have been completely purged from the codebase. Unauthenticated requests unconditionally yield HTTP 401 Unauthorized, and unauthorized privilege escalations strictly yield HTTP 403 Forbidden.

---

## 2. Security Test Execution Matrix & Evidence

The automated test suite evaluated every user role and boundary condition:

```
======================================================================
ATT 2.0 ZERO-TRUST SECURITY VERIFICATION EXECUTION RESULTS
======================================================================
Ran 12 tests in 0.423s | Status: 100% PASSED | Failures: 0 | Errors: 0
======================================================================
```

| Test Case ID | Test Scenario Description | Target Endpoint | Executing Identity | Expected HTTP | Actual HTTP | Verdict | Evidence / Mechanism |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **SEC-01** | Missing Authorization Header | `GET /api/v1/auth/me` | None (Unauthenticated) | **401** | **401** | **PASS** | `HTTPBearer(auto_error=False)` rejects missing token |
| **SEC-02** | Empty Bearer Token | `GET /api/v1/auth/me` | Empty String (`Bearer `) | **401** | **401** | **PASS** | Token parser rejects empty or whitespace credentials |
| **SEC-03** | Malformed / Invalid JWT Signature | `GET /api/v1/auth/me` | Tampered / Fake Token | **401** | **401** | **PASS** | `jose.jwt.decode` catches `JWTError` |
| **SEC-04** | Expired JWT Session Token | `GET /api/v1/auth/me` | Token Expired > 30 mins | **401** | **401** | **PASS** | `jwt.ExpiredSignatureError` raised and caught |
| **SEC-05** | Valid Authenticated Student | `GET /api/v1/auth/me` | Valid Student JWT (`sub=std-01`)| **200** | **200** | **PASS** | Decoded payload confirms `role: student` |
| **SEC-06** | Valid Authenticated Faculty | `GET /api/v1/auth/me` | Valid Faculty JWT (`sub=fac-01`)| **200** | **200** | **PASS** | Decoded payload confirms `role: faculty` |
| **SEC-07** | Valid Authenticated HOD | `GET /api/v1/auth/me` | Valid HOD JWT (`sub=hod-01`)| **200** | **200** | **PASS** | Decoded payload confirms `role: hod` |
| **SEC-08** | Valid Authenticated Administrator | `GET /api/v1/auth/me` | Valid Admin JWT (`sub=adm-01`)| **200** | **200** | **PASS** | Decoded payload confirms `role: admin` |
| **SEC-09** | Student Privilege Escalation Attempt | `POST /api/v1/timetable/generate` | Authenticated Student | **403** | **403** | **PASS** | `require_admin` dependency blocks execution |
| **SEC-10** | Faculty Unauthorized Modification | `PATCH /api/v1/timetable/entries/e-1/move`| Authenticated Faculty | **403** | **403** | **PASS** | `require_admin` dependency blocks schedule move |
| **SEC-11** | Admin Accessing Super-Admin Route | `GET /api/v1/test/super-admin-only` | Authenticated Admin | **403** | **403** | **PASS** | `require_super_admin` enforces strict separation |
| **SEC-12** | Direct Protected Resource Scraping | `GET /api/v1/departments`, `/rooms` | None (Unauthenticated) | **401** | **401** | **PASS** | Unauthenticated direct scraping blocked |

---

## 3. Cryptographic Token & Session Verification

1. **Algorithm Lockdown:** All tokens are validated strictly using `algorithms=["HS256"]`. Algorithm substitution attacks (e.g., `none` algorithm or RS256 confusion) are rejected by `jose.jwt`.
2. **Signature Verification:** Validated against `settings.SECRET_KEY`.
3. **Session Expiry:** Access tokens carry standard `exp` claims with default 1440-minute (24-hour) expiration.
4. **Cookie Security:** In Next.js middleware, session cookies are configured with `SameSite=Lax`, `HttpOnly=True`, and `Secure=True` in production.

---

## 4. Frontend Route Protection Audit

The Next.js edge middleware in [frontend/middleware.ts](file:///D:/ATT/frontend/middleware.ts) was inspected:
- **Unauthenticated Visitors:** Any request targeting `/dashboard/*` without valid authentication cookies is immediately redirected to `/login?redirectTo=...`.
- **Authenticated Visitors on Auth Pages:** Navigating to `/login`, `/register`, or `/reset-password` while holding a valid session token automatically redirects to `/dashboard`.
- **Zero Hardcoded Secrets:** Confirmed removal of hardcoded publishable key fallbacks in `middleware.ts`. All environment variables are sourced strictly via `process.env`.

---

## 5. Security Acceptance Verdict

```
┌────────────────────────────────────────────────────────────────────────┐
│                     SECURITY ACCEPTANCE VERDICT                        │
├────────────────────────────────────────────────────────────────────────┤
│  STATUS: PASSED AND ACCEPTED FOR PILOT STAGING DEPLOYMENT              │
│  Zero development bypasses detected.                                   │
│  Zero privilege escalations detected.                                  │
│  Zero unauthenticated data leaks detected.                             │
└────────────────────────────────────────────────────────────────────────┘
```
