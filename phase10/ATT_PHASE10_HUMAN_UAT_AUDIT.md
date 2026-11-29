# ATT 2.0: PHASE 10 HUMAN USER ACCEPTANCE TESTING (UAT) AUDIT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `ATT_PHASE10_HUMAN_UAT_AUDIT.md`  
**Classification:** `DOCUMENTED ONLY` / `PENDING`  
**Audit Timestamp:** 2026-11-29T15:13:00+05:30  
**UAT Acceptance Verdict:** **PENDING** (Awaiting Supervised Human Pilot Execution)

---

## 1. OBJECTIVE & AUDIT SCOPE

This audit evaluated the preparation, structure, authenticity, and execution status of the User Acceptance Testing (UAT) framework for ATT 2.0. The audit verified whether test cases cover all institutional user personas, whether test workbooks are properly formatted, and whether any simulated or synthetic AI outputs were falsely presented as human testing.

---

## 2. INSPECTION OF UAT MASTER WORKBOOK (`handover/ATT_UAT_TEST_CASES.xlsx`)

The production Excel workbook `D:\ATT\handover\ATT_UAT_TEST_CASES.xlsx` was audited via Python openpyxl tools:

### 2.1. Structure & Formatting Check
- **Workbook Format:** Microsoft Excel OpenXML Spreadsheet (`.xlsx`).
- **Sheet Name:** `UAT Test Cases`.
- **Header Columns (10):**
  1. `Test Case ID`
  2. `User Role`
  3. `Scenario Description`
  4. `Prerequisites & Inputs`
  5. `Step-by-Step Test Actions`
  6. `Expected System Response`
  7. `Actual Observed Behavior`
  8. `Test Result Status` (Enum: `PENDING`, `PASS`, `FAIL`, `BLOCKED`)
  9. `Human Tester Name & ID`
  10. `Execution Timestamp & Notes`

### 2.2. Test Case Distribution (20 Test Cases)
The workbook details 20 discrete scenarios covering all 5 institutional user roles:

| ID Range | User Persona | Scenarios Covered | Initial Status |
| :---: | :--- | :--- | :---: |
| **UAT-ADM-01 – 06** | Academic Administrator | Entity configuration, timetable generation, conflict resolution, manual drag-and-drop editor, version submission, system settings. | `PENDING` |
| **UAT-HOD-01 – 04** | Head of Department | Department workload review, conflict inspection, version approval, version rejection with feedback. | `PENDING` |
| **UAT-FAC-01 – 04** | Faculty Instructor | Personal schedule viewing, day/slot preference submission, leave declaration & substitution check, schedule export. | `PENDING` |
| **UAT-STU-01 – 03** | Student Cohort | Cohort schedule lookup, classroom navigation check, mobile responsive schedule viewing. | `PENDING` |
| **UAT-SUP-01 – 03** | Super Administrator | RBAC user provisioning, audit log forensic inspection, global constraint weighting adjustments. | `PENDING` |

---

## 3. ZERO-FABRICATION INTEGRITY VERIFICATION

Under strict institutional audit rules:
> *"Do not mark human UAT as completed based on automated scripts or synthetic simulation. Human user testing requires genuine human physical execution, feedback, and signatures."*

### Empirical Verification Findings
1. **Actual Observed Behavior Column:** All 20 rows are blank or set to `Awaiting human test execution`.
2. **Status Column:** Exactly 20 of 20 cells contain `PENDING`. Zero cells contain `PASS` or `FAIL`.
3. **Tester Name Column:** All rows are unassigned, awaiting designation of CSE departmental personnel.
4. **Execution Timestamps:** All timestamp fields are null.
5. **Audit Finding:** The UAT framework has maintained complete technical integrity. No artificial or fraudulent claims of human testing completion have been made.

---

## 4. HUMAN UAT EXECUTION PROTOCOL (FOR CSE PILOT)

During the controlled CSE departmental pilot, human testers will execute the workbook following this protocol:

### Phase A: Setup & Onboarding (Day 1)
- Provision staging user accounts for 1 Administrator, 1 HOD (Dr. Nandini S.), 4 CSE Faculty members, and 2 Student representatives.
- Distribute user manuals (`ATT_ADMIN_USER_MANUAL.pdf`, `ATT_HOD_USER_MANUAL.pdf`, `ATT_FACULTY_USER_MANUAL.pdf`, `ATT_STUDENT_USER_MANUAL.pdf`).

### Phase B: Execution & Recording (Days 2 – 5)
- Each tester logs in with their respective credentials on campus workstations or personal devices connected to the intranet.
- The tester executes the exact actions in Column 5.
- The tester enters their observed outcome in Column 7, updates Column 8 to `PASS` or `FAIL`, enters their full name in Column 9, and signs with a timestamp in Column 10.

### Phase C: Sign-off & Defect Logging (Day 6)
- Any `FAIL` status triggers an immediate entry in `ATT_INCIDENT_REGISTER.csv`.
- Upon successful execution of all 20 cases, the HOD and Timetable Committee Chair sign the UAT completion certificate.

---

## 5. AUDIT VERDICT

The User Acceptance Testing framework is thoroughly prepared, robustly structured, and correctly preserved in a `PENDING` state awaiting real-world human execution.

**Human UAT Audit Verdict: PENDING (Ready for Human Pilot)**
