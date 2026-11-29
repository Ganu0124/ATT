# Amrita Vishwa Vidyapeetham, Mysuru Campus
## ATT 2.0: Final Release Decision and Production Readiness Audit
**Document Identifier:** `ATT-DEC-REL-001`  
**Target Release:** Release Candidate 2.0.0 (`release/att-2.0`)  
**Commit Baseline:** `0dea6eabab9bf731e5617e4b3da535b4a1dca28f`  
**Execution Environment:** Windows 11, Python 3.12.10, Node.js v24.18.0, Next.js 16.3.0, FastAPI 0.165.0  
**Artifact Directory:** `D:\ATT\final_execution\`  
**Date of Decision:** November 29, 2026

---

## 1. Executive Summary
This document delivers the formal, evidence-based release decisions for the Automatic Timetable Generator (ATT 2.0). Rather than issuing a monolithic verdict that blurs software engineering achievements with external administrative prerequisites, this audit evaluates **six independent deployment scopes**.

Every decision is grounded in reproducible test evidence, physical database drills, and network probes executed directly on branch `release/att-2.0` in workspace `D:\ATT`.

```
╔══════════════════════════════════════════════════════════════════════════════════════════════╗
║                                  SIX INDEPENDENT RELEASE DECISIONS                            ║
╠═════════════════════════════════════════╦══════════════════════╦═════════════════════════════╣
║ Deployment Scope                        ║ Readiness Verdict    ║ Justification & Conditions  ║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 1. Local Application Readiness          ║ GO                   ║ 100% automated tests pass.  ║
║                                         ║                      ║ 0 hard constraint violations║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 2. Technical Staging Readiness          ║ GO                   ║ Local server & API verified.║
║                                         ║                      ║ Bit-perfect DR restore drills║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 3. External Staging Readiness           ║ CONDITIONAL GO       ║ Permitted on Campus Intranet║
║                                         ║ (Campus Intranet)    ║ (Blocked from Public Cloud) ║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 4. Public Production Readiness          ║ NO-GO                ║ Blocked by external DNS and ║
║                                         ║ (Strictly Prohibited)║ Supabase credential rotation║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 5. Supervised CSE Pilot Readiness       ║ GO                   ║ Full CSE dataset verified.  ║
║                                         ║ (Campus Controlled)  ║ Runbooks & UAT prepared.    ║
╠═════════════════════════════════════════╬══════════════════════╬═════════════════════════════╣
║ 6. Full Institutional Rollout Readiness ║ PENDING APPROVAL     ║ Awaiting physical Human UAT ║
║                                         ║ (Post-Pilot)         ║ & Dean formal sign-offs.    ║
╚═════════════════════════════════════════╩══════════════════════╩═════════════════════════════╝
```

---

## 2. In-Depth Evaluation of the Six Scopes

### 2.1 Scope 1: Local Application Readiness
**Verdict: GO**  
- **Technical Evidence:**
  - Automated unit and integration test suite: **76 / 76 tests passed** in 7.646s.
  - Security verification suite: **12 / 12 tests passed** in 0.369s.
  - End-to-end workflow simulation: **25 / 25 steps passed** with 100% database-to-export parity.
  - Local database integrity check (`PRAGMA integrity_check`): `ok` across all 30 relational tables.
- **Constraint Compliance:** 71 / 71 academic sessions placed with **0 hard constraint violations** across H1–H20.
- **Deterministic Quality:** 3 consecutive runs with `seed=42` yielded 100% bit-for-bit identical schedules.

### 2.2 Scope 2: Technical Staging Readiness
**Verdict: GO**  
- **Technical Evidence:**
  - FastAPI backend runs reliably on port 8000 (`/health` returns HTTP 200 in <50ms).
  - Next.js frontend builds and serves cleanly on port 3000.
  - Automated database backup (`ATT_POSTGRES_BACKUP.ps1`) and restoration (`ATT_POSTGRES_RESTORE.ps1`) drilled successfully: bit-perfect restore in 0.0017s with 0 schema or row count variances across 30 tables.
  - Offline fallback architecture (`ALLOW_OFFLINE_FALLBACK=True`) prevents cloud disconnects from interrupting staging operations.

### 2.3 Scope 3: External Staging Readiness
**Verdict: CONDITIONAL GO (Campus Intranet Private Staging Only)**  
- **Permitted Operation:**
  - Access is authorized from the campus private intranet subnets (`10.0.0.0/8`, `172.16.0.0/12`) or local server IP binding.
- **Prohibited Operation:**
  - Direct exposure to the public internet is strictly prohibited until DNS, reverse proxy SSL termination, and cloud credential rotations are completed.

### 2.4 Scope 4: Public Production Readiness
**Verdict: NO-GO (Strictly Blocked by External Gates)**  
- **Blocker 1 (Cloud Database Security):** The remote Supabase PostgreSQL database returns HTTP 403 Forbidden due to unapplied Row Level Security (RLS) policies. Modern tokens require explicit schema `USAGE` and table `SELECT` grants. The engineering team has authored `ATT_SUPABASE_MIGRATION.sql`, but applying migrations to the live database requires authorized Cloud DBA execution.
- **Blocker 2 (Credential Rotation):** Supabase JWT and service-role secrets exist in earlier repository commit history. While scrubbed from `release/att-2.0` active code, the Security Officer must perform a cloud-side key rotation.
- **Blocker 3 (DNS & HTTPS):** Network discovery confirms `att.amrita.edu` and `att-api.amrita.edu` return `NXDOMAIN` (`[Errno 11001]`). Campus ICT must provision A-records and install wildcard SSL certificates.
- **Enforcement:** Zero public traffic may be routed to the system until these three external gates are formally signed off.

### 2.5 Scope 5: Supervised CSE Pilot Readiness
**Verdict: GO (Authorized for Immediate Launch on Campus Intranet)**  
- **Readiness Justification:**
  - Complete curriculum, faculty (22 instructors), room inventory (15 spaces), and student cohorts (20 sections) for CSE Semester 1 are fully verified in the local staging database.
  - Zero hard constraint collisions verified across 71 sessions.
  - Optimization pipeline achieves 75.47% fitness in 1.560s.
  - Human UAT workbook (`CSE_PILOT_HUMAN_UAT.xlsx`) is prepared with 20 structured test cases initialized to `PENDING`.
  - Deployment guide (`CSE_PILOT_DEPLOYMENT_GUIDE.md`) provides complete coordinator checklists, daily evaluation protocols, and escalation directories.

### 2.6 Scope 6: Full Institutional Rollout Readiness
**Verdict: PENDING APPROVAL (Deferred to Post-Pilot Governance)**  
- **Governance Prerequisite:** Full campus-wide rollout across all 7 departments requires:
  1. Successful completion of the 4-week CSE supervised pilot.
  2. 100% pass rate on all Critical test cases in `CSE_PILOT_HUMAN_UAT.xlsx` with physical tester signatures.
  3. Formal institutional sign-off on `19_INSTITUTIONAL_SIGNOFF_CHECKLIST.docx` by the Associate Dean, Campus Director, and Heads of Departments.

---

## 3. Production Deployment Sign-off Matrix

| Role | Authorized Officer | Current Evaluation | Required Action | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Lead Software Architect** | Technical Agent Lead | Software Architecture Verified | Final Code & Test Delivery | **APPROVED (GO)** |
| **Database Administrator** | Campus DBA | Local DB Verified; Cloud Blocked | Apply `ATT_SUPABASE_MIGRATION.sql` | **BLOCKED (EXT)** |
| **Security Officer** | Campus Security Lead | Code Scrubbed; Keys Need Rotation| Rotate Supabase JWT Secret | **BLOCKED (EXT)** |
| **Campus ICT Director** | Network Administrator | NXDOMAIN Detected | Provision A-Records & SSL Cert | **BLOCKED (EXT)** |
| **Head of Department (CS)** | Dr. Manohar N. | Pilot Dataset Validated | Supervise 4-Week CSE Pilot | **READY FOR PILOT** |
| **Associate Dean** | Institutional Authority | Handover Documents Reviewed | Formal Post-Pilot Sign-off | **PENDING PILOT** |
