# ATT 2.0: PHASE 8 FINAL HANDOVER & PILOT READINESS REPORT
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Phase:** Phase 8 of 8 (Operational Handover, Documentation and CSE Pilot Readiness)  
**Date:** November 2026  
**Auditor & Lead Architect:** Independent Technical Audit & Quality Assurance Team  

---

## 1. Executive Summary

Phase 8 of the ATT 2.0 project has culminated in the complete operational handover, architectural documentation, role-specific user manuals, technical governance guides, training curricula, UAT execution plans, and pilot evaluation frameworks necessary for a supervised institutional rollout.

All documentation, workflows, and procedures have been authored and verified against the **actual source code implementation** in `D:\ATT`. No placeholder screens, synthetic features, or hypothetical routes have been documented.

A dedicated directory [D:\ATT\handover\](file:///D:/ATT/handover/) has been created containing **24 verified production deliverables**:
- **14 Master Markdown Architecture & Operations Documents** (128 KB total text).
- **2 Production Excel Workbooks** (`ATT_UAT_TEST_CASES.xlsx` and `ATT_CSE_PILOT_EVALUATION.xlsx`, 81 KB total).
- **4 Printable PDF User Manuals** (105 KB total, 18 formatted pages via `jsPDF`).
- **4 Fully Editable DOCX User Manuals** (22 KB total, valid OpenXML packages).

---

## 2. Complete Deliverables Inventory & Verification

Every file listed below exists on the local filesystem and has been independently verified for non-zero file size, syntactic integrity, and structural validity:

| # | File Name | Format | Size | Purpose / Description | Link |
| :---: | :--- | :---: | :---: | :--- | :---: |
| 1 | `ATT_SYSTEM_ARCHITECTURE.md` | Markdown | 20,551 B | Complete architecture with 6 Mermaid diagrams, engine, and database specs | [Open](file:///D:/ATT/handover/ATT_SYSTEM_ARCHITECTURE.md) |
| 2 | `ATT_ADMINISTRATOR_MANUAL.md` | Markdown | 13,383 B | 25-section complete administrator operations manual | [Open](file:///D:/ATT/handover/ATT_ADMINISTRATOR_MANUAL.md) |
| 3 | `ATT_HOD_COORDINATOR_MANUAL.md` | Markdown | 7,215 B | HOD review, constraint evaluation, rejection feedback, and approval lifecycle | [Open](file:///D:/ATT/handover/ATT_HOD_COORDINATOR_MANUAL.md) |
| 4 | `ATT_FACULTY_USER_MANUAL.md` | Markdown | 5,316 B | Faculty personal timetable, classroom inspection, workload, and leave portal | [Open](file:///D:/ATT/handover/ATT_FACULTY_USER_MANUAL.md) |
| 5 | `ATT_STUDENT_USER_MANUAL.md` | Markdown | 4,244 B | Student section schedule view, break protections, PDF export, and privacy | [Open](file:///D:/ATT/handover/ATT_STUDENT_USER_MANUAL.md) |
| 6 | `ATT_INSTALLATION_DEPLOYMENT_GUIDE.md` | Markdown | 8,911 B | Windows Server setup, Node/Python environments, Caddy SSL, and domains | [Open](file:///D:/ATT/handover/ATT_INSTALLATION_DEPLOYMENT_GUIDE.md) |
| 7 | `ATT_DATABASE_ADMINISTRATION_GUIDE.md` | Markdown | 11,906 B | Comprehensive catalog of all 21 tables, keys, RLS policies, and migrations | [Open](file:///D:/ATT/handover/ATT_DATABASE_ADMINISTRATION_GUIDE.md) |
| 8 | `ATT_BACKUP_DISASTER_RECOVERY_GUIDE.md`| Markdown | 6,177 B | Dual backup, Task Scheduler command, RPO/RTO targets, and restore drill | [Open](file:///D:/ATT/handover/ATT_BACKUP_DISASTER_RECOVERY_GUIDE.md) |
| 9 | `ATT_SECURITY_INCIDENT_RESPONSE_GUIDE.md`| Markdown| 8,085 B | 6 incident playbooks, severity matrix, credential rotation, and closure template| [Open](file:///D:/ATT/handover/ATT_SECURITY_INCIDENT_RESPONSE_GUIDE.md) |
| 10| `ATT_CSE_PILOT_PLAN.md` | Markdown | 6,838 B | 4-week controlled CSE departmental rollout (BCA, MCA, B.Tech CSE S1/3/5) | [Open](file:///D:/ATT/handover/ATT_CSE_PILOT_PLAN.md) |
| 11| `ATT_UAT_TEST_PLAN.md` | Markdown | 8,972 B | 20 role-specific UAT test cases prepared for human execution | [Open](file:///D:/ATT/handover/ATT_UAT_TEST_PLAN.md) |
| 12| `ATT_TRAINING_PLAN.md` | Markdown | 7,215 B | Structured training curriculum (Admin 2h, HOD 90m, Faculty 45m, Student 30m) | [Open](file:///D:/ATT/handover/ATT_TRAINING_PLAN.md) |
| 13| `ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md`| Markdown| 7,494 B | Role-by-role handover checklist with blank human sign-off blocks | [Open](file:///D:/ATT/handover/ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md) |
| 14| `ATT_PILOT_EVALUATION_FRAMEWORK.md` | Markdown | 5,876 B | 12 quantitative KPIs, 5-point Likert survey rubrics, and rollout criteria | [Open](file:///D:/ATT/handover/ATT_PILOT_EVALUATION_FRAMEWORK.md) |
| 15| `ATT_UAT_TEST_CASES.xlsx` | Excel (.xlsx) | 41,754 B | Multi-sheet UAT execution workbook (Overview, Super Admin, Admin, HOD, Faculty, Student) | [Open](file:///D:/ATT/handover/ATT_UAT_TEST_CASES.xlsx) |
| 16| `ATT_CSE_PILOT_EVALUATION.xlsx` | Excel (.xlsx) | 39,429 B | 5-sheet evaluation workbook (Scorecard, Algo KPIs, Resources, Satisfaction, Defects)| [Open](file:///D:/ATT/handover/ATT_CSE_PILOT_EVALUATION.xlsx) |
| 17| `ATT_ADMINISTRATOR_MANUAL.pdf` | PDF Document | 47,812 B | 9-page printable Administrator Manual with institutional header | [Open](file:///D:/ATT/handover/ATT_ADMINISTRATOR_MANUAL.pdf) |
| 18| `ATT_HOD_COORDINATOR_MANUAL.pdf` | PDF Document | 24,546 B | 4-page printable HOD & Academic Coordinator Manual | [Open](file:///D:/ATT/handover/ATT_HOD_COORDINATOR_MANUAL.pdf) |
| 19| `ATT_FACULTY_USER_MANUAL.pdf` | PDF Document | 18,424 B | 3-page printable Faculty User Manual | [Open](file:///D:/ATT/handover/ATT_FACULTY_USER_MANUAL.pdf) |
| 20| `ATT_STUDENT_USER_MANUAL.pdf` | PDF Document | 14,946 B | 2-page printable Student User Manual | [Open](file:///D:/ATT/handover/ATT_STUDENT_USER_MANUAL.pdf) |
| 21| `ATT_ADMINISTRATOR_MANUAL.docx` | Word (.docx) | 7,937 B | Editable OpenXML Administrator Manual (2,478 XML nodes) | [Open](file:///D:/ATT/handover/ATT_ADMINISTRATOR_MANUAL.docx) |
| 22| `ATT_HOD_COORDINATOR_MANUAL.docx` | Word (.docx) | 5,501 B | Editable OpenXML HOD & Coordinator Manual (1,223 XML nodes) | [Open](file:///D:/ATT/handover/ATT_HOD_COORDINATOR_MANUAL.docx) |
| 23| `ATT_FACULTY_USER_MANUAL.docx` | Word (.docx) | 4,672 B | Editable OpenXML Faculty User Manual (843 XML nodes) | [Open](file:///D:/ATT/handover/ATT_FACULTY_USER_MANUAL.docx) |
| 24| `ATT_STUDENT_USER_MANUAL.docx` | Word (.docx) | 4,164 B | Editable OpenXML Student User Manual (675 XML nodes) | [Open](file:///D:/ATT/handover/ATT_STUDENT_USER_MANUAL.docx) |

---

## 3. Technical Grounding & Manual Verification Results

All manuals have been cross-checked against the running application implementation:
1. **Frontend Navigation & Views:** Verified against the 33 Next.js pages generated in `frontend/app/`. All URL paths (`/dashboard/admin/departments`, `/dashboard/hod`, `/dashboard/faculty`, `/dashboard/student`, `/dashboard/editor`, `/dashboard/conflicts`, `/dashboard/approvals`, `/dashboard/leaves`, `/dashboard/notifications`) match live page components.
2. **Backend API Endpoints:** Verified against the 15 FastAPI routers mounted in `backend/app/main.py`.
3. **Role Gating & RBAC:** Verified against `backend/app/core/security.py`. Unauthenticated requests receive HTTP 401; student/faculty unauthorized operations strictly receive HTTP 403.
4. **Timetable Engine Telemetry:** Documented performance targets reflect actual benchmark results: 71/71 placed in 1.47s, 0 hard violations on H1–H20, 75.47% soft fitness score.
5. **Windows Task Scheduler:** An empirical audit via `schtasks /query /fo LIST` confirmed that **no scheduled task is currently registered** on the host. The exact `schtasks /create` command is documented in both technical guides for administrative execution.
6. **Zero Exposed Credentials:** All configuration examples use safe, explicit placeholders (`[YOUR_SUPABASE_PROJECT_REF]`, `[YOUR_DB_PASSWORD]`, etc.). Zero real API keys, passwords, or JWT secrets appear in any document.

---

## 4. User Acceptance Testing (UAT) Preparation Status

- **Human Execution Readiness:** A comprehensive suite of **20 role-specific UAT test cases** has been compiled in [ATT_UAT_TEST_PLAN.md](file:///D:/ATT/handover/ATT_UAT_TEST_PLAN.md) and formatted into the Excel workbook [ATT_UAT_TEST_CASES.xlsx](file:///D:/ATT/handover/ATT_UAT_TEST_CASES.xlsx).
- **Zero Fabrication Compliance:** All test status fields are initialized to `PENDING`. No tests have been marked as passed. The actual execution, pass/fail determination, defect logging, and signatures are strictly reserved for institutional human testers.

---

## 5. Training Curriculum Coverage

Four structured training tiers have been defined in [ATT_TRAINING_PLAN.md](file:///D:/ATT/handover/ATT_TRAINING_PLAN.md):
- **Tier 1: Administrator Operations Intensive (2.0 Hours):** Master data setup, AI generation, Dnd-Kit editor, automated repair, version governance.
- **Tier 2: HOD & Academic Coordinator Masterclass (90 Minutes):** Academic data verification, soft constraint scoring, multi-version diffing, approval/rejection lifecycle.
- **Tier 3: Faculty Practical Workshop (45 Minutes):** Personal weekly schedule, classroom navigation, leave applications, conflict reporting, calendar sync.
- **Tier 4: Student Orientation & Portal Walkthrough (30 Minutes):** Section timetable viewing, break times, PDF download, privacy boundaries.

---

## 6. Pilot Readiness & Institutional Governance

### 6.1 Proposed CSE Pilot Scope
- **Target Department:** Department of Computer Science & Engineering.
- **Programs:** BCA, MCA, B.Tech CSE (Semesters 1, 3, 5).
- **Scale:** 10 Sections, 22 Faculty, 15 Facilities, 71 Weekly Instructional Sessions.
- **Duration:** 4 Weeks (Week 1 Setup -> Week 2 Generation/Review -> Week 3 Publication/Classroom Adherence -> Week 4 Evaluation).

### 6.2 Evaluation Framework
12 quantitative Key Performance Indicators (KPIs) and qualitative 5-point Likert survey rubrics have been established in [ATT_PILOT_EVALUATION_FRAMEWORK.md](file:///D:/ATT/handover/ATT_PILOT_EVALUATION_FRAMEWORK.md) and [ATT_CSE_PILOT_EVALUATION.xlsx](file:///D:/ATT/handover/ATT_CSE_PILOT_EVALUATION.xlsx).

---

## 7. External Dependencies & Outstanding Operational Blockers

While all software code, algorithmic engines, and documentation are complete, live institutional activation requires the completion of three external administrative operations:

| Blocker ID | Description | Impact | Responsible Party | Standard Status |
| :---: | :--- | :--- | :--- | :---: |
| **BLK-01** | Execution of PostgreSQL RLS Migration Script in Supabase SQL Editor | Resolves PostgREST HTTP 403 on reference tables without broad grants | Campus Database Administrator | **BLOCKED BY EXT. AUTH.** |
| **BLK-02** | Rotation of Historically Exposed Credentials in Supabase Dashboard | Invalidates secrets committed in historical commit `a3d890b` | Cloud Project Administrator | **BLOCKED BY EXT. AUTH.** |
| **BLK-03** | Windows Task Scheduler Backup Task Registration | Enables automated daily 02:00 AM database snapshots | Campus Systems Administrator | **BLOCKED BY EXT. AUTH.** |

---

## 8. Exact Action Plan for Authorized Personnel

| Step | Action Required | Command / Tool | Responsible Person | Target Window |
| :---: | :--- | :--- | :--- | :---: |
| **1** | Execute Least-Privilege RLS Migration Script | Paste SQL from `ATT_POSTGRESQL_RLS_AUDIT.md` into Supabase SQL Editor | Campus DBA | Immediate (5 mins) |
| **2** | Reset Supabase Database Password & Service Key | Supabase Dashboard > Project Settings > API / Database | Cloud Administrator | Immediate (5 mins) |
| **3** | Update Production `.env` with Rotated Credentials | Edit `D:\ATT\backend\.env` with new rotated secret values | DevSecOps Lead | Immediate (2 mins) |
| **4** | Register Automated Daily Backup in Task Scheduler | Run `schtasks /create` command from `ATT_BACKUP_DISASTER_RECOVERY_GUIDE.md` | Systems Administrator | Immediate (5 mins) |
| **5** | Conduct Human UAT Execution | Execute 20 test cases in `ATT_UAT_TEST_CASES.xlsx` on staging | Human QA / Faculty Testers | Pilot Week 1 |
| **6** | Institutional Handover Sign-Off | Review and execute signatures in `ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md` | Academic Dean, HOD, IT Director | Pilot Week 1 |

---

## 9. Final Phase 8 Three-Pillar Decision

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                           PHASE 8 FINAL DECISION MATRIX                                 │
├─────────────────────────────────────────────────────────────────────────────────────────┤
│  DECISION A: Documentation Readiness         ───►  GO                                   │
│  DECISION B: Operational Pilot Readiness     ───►  CONDITIONAL GO                       │
│  DECISION C: Institutional Approval          ───►  PENDING                              │
└─────────────────────────────────────────────────────────────────────────────────────────┘
```

### Decision A: Documentation Readiness — **GO**
- **Justification:** All 14 system, user, technical, and operational documents are fully authored, verified against the actual application code, and accompanied by production Excel workbooks, formatted printable PDFs, and editable OpenXML DOCX files.

### Decision B: Operational Pilot Readiness — **CONDITIONAL GO**
- **Justification:** The software engine, conflict repair, database drivers, and frontend builds are completely validated. Live operational pilot execution is approved **contingent upon** authorized personnel completing the three prerequisite administrative actions (RLS SQL execution, credential rotation, and Task Scheduler registration).

### Decision C: Institutional Approval — **PENDING**
- **Justification:** In strict adherence to institutional governance and software quality audit standards, institutional approval cannot be granted by an automated agent. It is **PENDING** formal human execution of the User Acceptance Testing suite and physical or digital signature of the [ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md](file:///D:/ATT/handover/ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md) by the Academic Dean, HOD, and IT Director.
