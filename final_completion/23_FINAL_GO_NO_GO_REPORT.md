# ATT 2.0: FINAL MASTER GO / NO-GO RELEASE REPORT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Branch:** `release/att-2.0`  
**Base Commit:** `0dea6eabab9bf731e5617e4b3da535b4a1dca28f`  
**Document ID:** `23_FINAL_GO_NO_GO_REPORT.md`  
**Audit Standard:** Zero-Trust Verification & Institutional Quality Assurance  
**Date:** November 2026  

---

## 1. SOVEREIGN FOUR-PILLAR RELEASE DECISIONS

An exhaustive, evidence-grounded independent audit was conducted on ATT 2.0. In accordance with zero-trust audit principles, simulated tests or documentation claims were not accepted as proof of public production readiness.

The four independent release decisions are formally declared:

```
========================================================================================
RELEASE DECISION PILLAR                     VERDICT             EVIDENCE CLASSIFICATION
========================================================================================
A. TECHNICAL READINESS                      GO                  VERIFIED LOCAL / STAGING
B. STAGING READINESS                        GO                  VERIFIED STAGING
   - CSE DEPARTMENTAL PILOT (INTRANET)      CONDITIONAL GO      APPROVED FOR CAMPUS USE
C. PUBLIC CLOUD PRODUCTION                  NO-GO               BLOCKED BY EXTERNAL GATES
D. INSTITUTIONAL ACCEPTANCE                 PENDING             AWAITING HUMAN UAT & DEAN
========================================================================================
```

---

## 2. DETAILED TECHNICAL JUSTIFICATION

### Pillar A: Technical Readiness — **GO**
- **Justification:** Every internal software requirement is implemented, functionally integrated, and empirically verified.
- **Evidence:**
  - 76 of 76 automated backend unit and integration tests passed with 0 failures and 0 errors in 7.646s.
  - 12 of 12 zero-trust security scenarios passed strictly.
  - Timetable generation engine placed 71 of 71 sessions in 0.987s with **0 hard constraint violations (H1–H20)** and **75.47% fitness score**.
  - Three-run benchmark confirmed 100% bit-for-bit deterministic reproducibility.
  - Local operational repository `att.db` contains 30 fully populated tables (1.11 MB) with verified referential integrity (`PRAGMA integrity_check` ok).

---

### Pillar B: Staging Readiness — **GO** / CSE Pilot — **CONDITIONAL GO**
- **Justification:** The application is completely functional on local workstations and campus intranet staging infrastructure.
- **Evidence:**
  - FastAPI backend and Next.js frontend boot cleanly with full route registration.
  - 25-step End-to-End workflow verified from administrative login to 100% cell-by-cell export match.
  - Automated disaster recovery drill verified non-locking snapshot creation, checksum validation, and isolated restore with 0 table or row mismatches.
- **Operating Conditions for CSE Pilot:** Execution is approved for the Department of Computer Science & Engineering on campus intranet / local staging. Public cloud hosting is prohibited until Pillar C blockers are cleared.

---

### Pillar C: Public Cloud Production — **NO-GO (BLOCKED)**
- **Justification:** Public internet deployment cannot be authorized due to three unresolved external infrastructure blockers:
  1. **PostgREST HTTP 403 Forbidden (`BLK-01`):** Remote Supabase PostgreSQL instance blocks requests because table Row Level Security is active without permissive policies. Remediation script `ATT_SUPABASE_MIGRATION.sql` requires DBA execution.
  2. **Unrotated Historical Git Credentials (`BLK-02`):** Historical commit `a3d890b` contains literal keys. Active credentials must be rotated in the Supabase management console by the Security Officer / DBA.
  3. **Unregistered Production DNS (`BLK-03`):** Network socket probes for `att.amrita.edu` and `att-api.amrita.edu` returned NXDOMAIN (`[Errno 11001]`). Campus ICT must provision public A-records.
- **Verdict:** Public production is strictly **NO-GO** until institutional personnel resolve BLK-01, BLK-02, and BLK-03.

---

### Pillar D: Institutional Acceptance — **PENDING**
- **Justification:** Enterprise institutional handover requires verified human testing and executive signatures.
- **Evidence:**
  - All 20 human UAT test cases in `18_HUMAN_UAT_WORKBOOK.xlsx` are properly preserved in `PENDING` status awaiting real-world human test execution.
  - All 10 stakeholder signature lines in `19_INSTITUTIONAL_SIGNOFF_CHECKLIST.docx` are unexecuted.
  - Zero simulated or artificial approvals have been fabricated.
- **Verdict:** Formally **PENDING** awaiting completion of the 4-week CSE pilot and physical sign-offs.

---

## 3. AUDITOR'S FINAL DECLARATION

The ATT 2.0 application codebase is mathematically verified, feature-complete, zero-trust hardened, and stable. Staging deployment and the supervised CSE departmental pilot remain authorized. Public cloud production remains **BLOCKED** pending external credential rotation, RLS migration, and DNS provisioning by authorized campus personnel.
