# ATT 2.0: HUMAN USER ACCEPTANCE TESTING (UAT) READINESS REPORT
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Execution Phase:** Phase 9 (Human UAT Preparation Gate)  
**Date:** November 2026  
**Auditor:** Quality Engineering & User Experience Acceptance Specialist  

---

## 1. Executive Summary & Zero-Fabrication Mandate

In accordance with Phase 9 audit rules and institutional governance standards:
1. **Human Execution Policy:** Software agents must **never** impersonate human institutional testers. User Acceptance Testing requires genuine human execution by real university stakeholders (Super Admin, Timetable Administrator, Head of Department, Teaching Faculty, and Students).
2. **Zero-Fabrication Compliance:** No test case in this report or in the official UAT workbook has been falsely marked as "Passed". All 20 test cases are initialized to **PENDING**.
3. **Execution Readiness:** The human UAT workbook [D:\ATT\handover\ATT_UAT_TEST_CASES.xlsx](file:///D:/ATT/handover/ATT_UAT_TEST_CASES.xlsx) and the procedural guide [D:\ATT\handover\ATT_UAT_TEST_PLAN.md](file:///D:/ATT/handover/ATT_UAT_TEST_PLAN.md) are fully prepared and staged for live execution.

---

## 2. UAT Test Suite Structure (20 Test Cases)

The UAT workbook is partitioned into 6 dedicated worksheets covering all institutional user personas:

| Worksheet | Target User Role | Test Range | Total Cases | Key Features Evaluated | Initial Status |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `Overview` | Summary Dashboard | - | - | Overall UAT progress and governance rules | **READY** |
| `Super_Admin`| Institutional Super Admin | `UAT-SA-01` to `UAT-SA-03` | 3 | Authentication, system audit logs, manual disaster backup | **PENDING** |
| `Admin` | Timetable Administrator | `UAT-ADM-01` to `UAT-ADM-05` | 5 | Master data setup, AI generation, Dnd-Kit editor, HOD submission | **PENDING** |
| `HOD` | Department Head / Chair | `UAT-HOD-01` to `UAT-HOD-05` | 5 | Dashboard review, constraint evaluation, rejection feedback, publishing | **PENDING** |
| `Faculty` | Teaching Faculty | `UAT-FAC-01` to `UAT-FAC-05` | 5 | Personal schedule, classroom drawer, leave application, PDF export, RBAC | **PENDING** |
| `Student` | Enrolled Student Cohort | `UAT-STU-01` to `UAT-STU-04` | 4 | Section class grid, PDF download, break protections, logout session clearing | **PENDING** |

---

## 3. Human Execution Protocol

During Pilot Week 1, designated testers must execute the test cases on their personal workstations or mobile devices:

1. **Preconditions Check:** Ensure the staging server (`http://localhost:3000` or `https://staging-att.amrita.edu`) is accessible.
2. **Step Execution:** Follow the numbered test steps outlined in column `E` of the workbook.
3. **Observation Recording:** Enter the exact observed application behavior in column `G` (`Actual Result`).
4. **Verdict Assignment:** Mark column `H` (`Status`) as:
   - `PASSED` — Behavior matches expected result exactly.
   - `FAILED` — Behavior deviates from expected result or raises an unexpected error.
   - `BLOCKED` — Test cannot be performed due to an upstream dependency.
5. **Evidence Attachment:** Record screenshot filenames or error logs in column `I`.
6. **Sign-Off:** Tester enters their full name and date in columns `J` and `K`.

---

## 4. Defect Triage & Resolution Workflow

If a human tester flags a test case as `FAILED`:
1. The tester enters a defect entry in the **Defect Tracking Log** worksheet of `ATT_CSE_PILOT_EVALUATION.xlsx`.
2. The Defect Triage Committee assigns severity:
   - **P1 (Blocker):** Immediate software patch required within 4 hours.
   - **P2 (High):** Curricular or constraint imbalance resolved via interactive editor within 24 hours.
   - **P3 (Medium/Low):** Cosmetic or wording defect scheduled for next release.
3. Once patched, the human tester re-executes the test case and signs off on closure.

---

## 5. UAT Sign-Off Gate

**Production Acceptance Condition:**  
Full production release requires **100% execution** of all 20 test cases with **0 unresolved P1 or P2 defects** and formal sign-off by the designated UAT Lead.
