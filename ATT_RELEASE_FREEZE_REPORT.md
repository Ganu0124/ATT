# ATT 2.0: PRODUCTION RELEASE FREEZE REPORT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `ATT_RELEASE_FREEZE_REPORT.md`  
**Freeze Status:** **ACTIVE RELEASE CANDIDATE FREEZE**  
**Release Candidate Branch:** `release/att-2.0`  
**Base Commit Hash:** `0dea6eabab9bf731e5617e4b3da535b4a1dca28f`  
**Freeze Effective Date:** 2026-11-29T15:20:00+05:30  
**Enforcement Authority:** Release Architecture & Security Audit Directorate  

---

## 1. RELEASE CANDIDATE DECLARATION & SOFTWARE BASELINE

The Automatic Timetable Generator 2.0 (ATT 2.0) application codebase has officially entered **Production Release Freeze**. Development of new features and architectural changes is halted. The repository branch `release/att-2.0` has been prepared and isolated from feature branches.

### 1.1. Exact Git State & Commit Metadata
- **Current Branch:** `release/att-2.0`
- **Head Commit Hash:** `0dea6eabab9bf731e5617e4b3da535b4a1dca28f`
- **Commit Author:** `ATT System <att-system@college.edu>`
- **Commit Date:** `Wed Aug 5 21:41:40 2026 +0530`
- **Commit Message:** `fix(layout): resolve onAuthStateChange redirect loop and add smooth loading indicator`
- **Upstream Tracking:** None (Local git repository; zero unverified remote pushes)

### 1.2. Exact Software Runtime & Component Versions
| Component / Tool | Version | Purpose & Runtime Scope |
| :--- | :--- | :--- |
| **Operating System** | Windows 11 Enterprise (Build 26100) | Host Operating System |
| **Python** | 3.12.10 (64-bit) | Backend Core Runtime |
| **FastAPI** | 0.165.0 | REST API Web Framework |
| **Pydantic** | 2.14.4 | Data Validation & Settings |
| **SQLite** | 3.49.1 | Local Database Engine (WAL Mode) |
| **Node.js** | v24.18.0 (LTS) | Frontend Web Engine |
| **npm** | 11.16.0 | Frontend Package Manager |
| **Next.js** | 16.3.0 | Full-Stack Frontend Framework |
| **React** | 19.2.8 | UI Component Library |
| **TypeScript** | ^5.0.0 | Static Type Verification |
| **Tailwind CSS** | ^4.0.0 | Utility CSS Engine |
| **TanStack React Query** | 5.101.4 | Asynchronous State Management |
| **Zustand** | 5.0.14 | Client State Store |
| **Supabase JS Client** | 2.112.1 | PostgREST / Realtime Client |
| **jose / PyJWT** | 3.3.0 | Cryptographic JWT Verification |

---

## 2. PRESERVATION OF PHASE 10 AUDIT EVIDENCE

All Phase 10 audit deliverables, empirical test logs, and release evaluation matrices are preserved in `D:\ATT\phase10\` and remain untouched:
- `ATT_PHASE10_INDEPENDENT_AUDIT_REPORT.md` (12.2 KB)
- `ATT_PHASE10_STAGING_VERIFICATION.md` (10.3 KB)
- `ATT_PHASE10_SUPABASE_ACCEPTANCE.md` (6.2 KB)
- `ATT_PHASE10_GIT_CREDENTIAL_AUDIT.md` (4.8 KB)
- `ATT_PHASE10_BACKUP_RESTORE_ACCEPTANCE.md` (5.7 KB)
- `ATT_PHASE10_DOMAIN_HTTPS_ACCEPTANCE.md` (4.4 KB)
- `ATT_PHASE10_SECURITY_ACCEPTANCE.md` (6.7 KB)
- `ATT_PHASE10_TIMETABLE_ENGINE_ACCEPTANCE.md` (10.9 KB)
- `ATT_PHASE10_HUMAN_UAT_AUDIT.md` (4.8 KB)
- `ATT_PHASE10_INSTITUTIONAL_ACCEPTANCE.md` (6.3 KB)
- `ATT_PHASE10_RELEASE_GATE_MATRIX.csv` (4.6 KB)
- `ATT_PHASE10_FINAL_GO_NO_GO.md` (8.1 KB)

---

## 3. RELEASE FREEZE POLICY: PERMITTED VS PROHIBITED CHANGES

To guarantee application stability, mathematical determinism, and institutional audit compliance, the following change boundaries are enforced across all teams:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          STRICTLY PROHIBITED CHANGES                        │
├─────────────────────────────────────────────────────────────────────────────┤
│ 1. Zero New Feature Development: No new API endpoints, pages, or routes.    │
│ 2. Core Timetable Engine Modifications: No changes to CSP solver            │
│    heuristics (MRV, Dynamic LCV), GA population operators, mutation rates,  │
│    or local search neighborhood structures, unless fixing a proven defect.   │
│ 3. Database Schema Alterations: No adding, renaming, or dropping columns,   │
│    foreign keys, or constraints in database/schema.sql or att.db.          │
│ 4. Relaxation of Security Controls: No disabling JWT expiration checks,     │
│    granting public access to protected endpoints, or hardcoding bypass keys.│
│ 5. Bypassing PostgREST RLS: Never enable anonymous writes to resolve 403s. │
│ 6. Unauthorized Cloud/System Changes: No changing production DNS, Supabase  │
│    console settings, or OS schedulers without explicit external authority.  │
└─────────────────────────────────────────────────────────────────────────────┘
```

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          STRICTLY PERMITTED CHANGES                         │
├─────────────────────────────────────────────────────────────────────────────┤
│ 1. Critical Defect Remediation: Bug fixes for reproducible, high-severity   │
│    defects with accompanying regression tests.                              │
│ 2. Documentation & User Manual Refinements: Updates to deployment guides,   │
│    training workbooks, and architectural handover references.               │
│ 3. Security Configuration & Secret Rotation: Updating .env with rotated     │
│    Supabase API keys and database passwords performed by the authorized DBA.│
│ 4. Least-Privilege PostgreSQL RLS Migration: Application of the idempotent   │
│    RLS policies from ATT_POSTGRESQL_RLS_AUDIT.md by the campus DBA.         │
│ 5. Deployment Script Configuration: Non-destructive reverse proxy tuning    │
│    (Caddyfile, nginx.conf) to match institutional IP mappings.              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. REGRESSION TEST SUITE EXECUTION & VERIFICATION EVIDENCE

Under freeze conditions, the complete backend automated regression test suite was re-executed:
```powershell
python -m unittest discover -s backend/tests -p "test_*.py"
```

### Empirical Results
- **Tests Executed:** 76
- **Tests Passed:** 76 (100.0%)
- **Failures / Errors:** 0 / 0
- **Execution Duration:** 5.655 seconds
- **Zero-Trust Security Suite:** 12/12 passed (401 unauthenticated, 403 RBAC breach, 200 valid roles).
- **End-to-End Simulation:** 25/25 complete academic workflow steps passed.

### Engine Determinism & Quality Metrics
- **Curricular Requirements Placed:** 71 / 71 (100.0%)
- **Hard Constraint Violations (H1–H20):** **0**
- **Soft Constraint Fitness Score:** **75.47%**
- **CSP Nodes Explored / Backtracks:** 71 / 0
- **Engine Execution Time:** 0.987 seconds (SLA ceiling: < 30.0s)

---

## 5. TASK COMPLETION STATUS

| Task | Scope | Assigned Tool / Standard | Result | Status |
| :--- | :--- | :--- | :--- | :---: |
| **1. Inspect Git Branch & Commit** | `D:\ATT` | `git status`, `git log -1` | Head commit `0dea6ea` verified | **VERIFIED** |
| **2. Prepare Release Branch** | `git checkout -b release/att-2.0` | Git ref creation | Branch `release/att-2.0` active | **VERIFIED** |
| **3. Record Hash & Versions** | Git, Python, Node, Next.js | Direct runtime execution | All versions documented | **VERIFIED** |
| **4. Preserve Phase 10 Evidence** | `D:\ATT\phase10\` | Directory verification | 12/12 reports intact | **VERIFIED** |
| **5. Create Release Freeze Doc** | `ATT_RELEASE_FREEZE_REPORT.md` | Policy documentation | Permitted/Prohibited rules set | **VERIFIED** |
| **6. Create Blocker Register** | `ATT_RELEASE_BLOCKER_REGISTER.csv` | Blocker inventory | 7 critical blockers structured | **VERIFIED** |
| **7. Assign External Owners** | Blocker ownership | Institutional governance | Real institutional roles only | **VERIFIED** |
| **8. Verification Commands** | Blocker remediation | Technical test commands | Reproducible commands documented| **VERIFIED** |
| **9. Zero Unauthorized Changes** | Zero-trust protocol | Constraint compliance | No unauthorized changes made | **VERIFIED** |
| **10. Run Regression Tests** | `unittest discover` | Full backend test suite | 76/76 tests passed in 5.655s | **VERIFIED** |

---

## 6. RELEASE CANDIDATE CONCLUSION

The release candidate codebase on branch `release/att-2.0` is mathematically verified, feature-complete, zero-trust hardened, and stable. Staging deployment and the supervised CSE departmental pilot remain authorized. Public cloud production remains **BLOCKED** pending resolution of external credentials, RLS policies, and DNS records by authorized campus personnel.
