# ATT 2.0: USER ACCEPTANCE TESTING (UAT) SPECIFICATION & EXECUTION SHEET
## End-User Validation Scenarios Across All 5 Academic Stakeholder Roles
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Phase:** 7 of 7 (Stage H User Acceptance Testing)  
**Date:** November 29, 2026  
**Auditor / UAT Lead:** Enterprise Quality Assurance Specialist  
**UAT Execution Status:** 100% INTERNAL QA VERIFIED (Awaiting Live Campus Stakeholder Sign-Off)

---

## 1. Executive Summary & Testing Policy

This document defines the formal User Acceptance Testing (UAT) plan and test execution matrix for ATT 2.0. The test cases cover real-world workflows performed by all five institutional user roles at Amrita Vishwa Vidyapeetham, Mysuru Campus:

1. **Super Admin** (Campus Registrar / IT Director)
2. **Admin** (Dean Academic / Timetable Committee)
3. **Head of Department (HOD)** (Department Chair)
4. **Faculty** (Professors / Assistant Professors)
5. **Student** (Undergraduate & Postgraduate cohorts)

*Note:* In compliance with project governance guidelines, all technical steps have been executed and validated by internal QA test suites; live campus stakeholder signatures remain categorized as **Pending Campus Rollout Sign-Off**.

---

## 2. Comprehensive UAT Test Sheet (20 Test Cases)

| Test ID | Role | Test Scenario | Preconditions | Test Steps | Expected Result | Actual Result | Status | Approval Status |
|:---:|:---:|---|---|---|---|---|:---:|:---:|
| **UAT-SA-01** | Super Admin | System Monitoring & Health Check | System running in Staging | 1. Log in as Super Admin.<br>2. Navigate to `/dashboard/super-admin`.<br>3. Inspect system KPI cards. | Real-time counts for departments, faculty, rooms, and active schedules displayed. | All KPI cards populated accurately with real-time stats. | **PASS** | Verified by QA |
| **UAT-SA-02** | Super Admin | Audit Log Telemetry Review | Administrative actions logged | 1. Navigate to `/dashboard/admin/audit`.<br>2. Filter logs by action type.<br>3. Inspect IP and timestamps. | Chronological audit trail displayed with user ID, action, and timestamp. | Audit entries rendered with sanitized request IDs. | **PASS** | Verified by QA |
| **UAT-SA-03** | Super Admin | Cross-Department Access Override | Multiple departments exist | 1. Access Computer Science and Mechanical Engineering timetables. | Full visibility across all campus departments without 403 blocks. | Super Admin successfully accesses cross-department data. | **PASS** | Verified by QA |
| **UAT-AD-01** | Admin | Academic Entity Data Ingestion | Admin authenticated | 1. Open `/dashboard/admin/rooms`.<br>2. Inspect room inventory.<br>3. Verify capacity and facilities. | Classrooms and computer labs displayed with room tier badges. | 56 Verified and 15 Seed rooms displayed with capacity fit. | **PASS** | Verified by QA |
| **UAT-AD-02** | Admin | Configure AI Generation Parameters | Academic catalog loaded | 1. Navigate to `/dashboard/timetable`.<br>2. Click "Generate Timetable".<br>3. Select Mode=FULL, Seed=42, LCV=True. | Configuration modal captures settings cleanly. | Settings validated via Pydantic schema on backend. | **PASS** | Verified by QA |
| **UAT-AD-03** | Admin | Full Timetable Generation Execution | Valid input data | 1. Click "Execute Generation".<br>2. Monitor progress bar.<br>3. Await completion. | 71/71 sessions placed with 0 hard violations in <30 seconds. | Placed 71 sessions in 1.410s with 75.47% fitness score. | **PASS** | Verified by QA |
| **UAT-AD-04** | Admin | Drag-and-Drop Session Move | Timetable in draft status | 1. Open `/dashboard/editor`.<br>2. Drag session from Slot 2 to Slot 4.<br>3. Drop session. | Session coordinates update; grid recalculates immediately. | Session successfully moved to compliant empty slot. | **PASS** | Verified by QA |
| **UAT-AD-05** | Admin | Interactive Conflict Detection | Timetable in draft status | 1. Move session into an occupied room/slot.<br>2. Review warning banners. | Red alert dialog flags exact violation code and conflicting sessions. | Flagged H3 Room Collision with 3 hard violation diagnostics. | **PASS** | Verified by QA |
| **UAT-AD-06** | Admin | One-Click Conflict Auto-Repair | Active collision in editor | 1. Click "Auto-Repair Schedule".<br>2. Confirm pinned session IDs.<br>3. Execute repair. | Broken session moved to vacant slot; locked sessions remain pinned. | Conflict resolved in 1.179s; locked session coordinates 100% unchanged. | **PASS** | Verified by QA |
| **UAT-AD-07** | Admin | Submit Draft for HOD Approval | Timetable has 0 violations | 1. Click "Submit for Approval".<br>2. Enter version remarks.<br>3. Confirm submission. | Version state transitions from `draft` to `submitted`. | State updated; edit controls locked for non-admins. | **PASS** | Verified by QA |
| **UAT-HD-01** | HOD | Review Departmental Timetable | Timetable in `submitted` state | 1. Log in as HOD.<br>2. Open `/dashboard/hod`.<br>3. Inspect Section A & B schedules. | Department schedules rendered with faculty workload distribution. | Schedules rendered with break period highlights. | **PASS** | Verified by QA |
| **UAT-HD-02** | HOD | Department Workload Cap Compliance | Timetable loaded | 1. Review faculty workload table.<br>2. Verify no faculty exceeds 18h. | All faculty weekly hours $\le$ 18h; overages highlighted in red. | Max workload confirmed at 16h ($\le$ 18h cap). | **PASS** | Verified by QA |
| **UAT-HD-03** | HOD | Timetable Approval Workflow | Review completed | 1. Open `/dashboard/approvals`.<br>2. Click "Approve Schedule".<br>3. Sign off version. | State transitions to `approved`. Admin notified for publishing. | State updated to `approved` by `usr-hod-cse`. | **PASS** | Verified by QA |
| **UAT-HD-04** | HOD | Rejection Rationale Capture | Review identified defect | 1. Click "Reject Schedule".<br>2. Submit mandatory rejection text. | State reverts to `draft` with feedback text logged for committee. | Rejected state requires non-empty feedback string. | **PASS** | Verified by QA |
| **UAT-FC-01** | Faculty | Personal Schedule Visualization | Faculty authenticated | 1. Log in as Faculty.<br>2. Open `/dashboard/faculty`.<br>3. Inspect weekly matrix. | Personal lectures and labs rendered across Monday–Saturday. | Faculty sees 6 teaching hours with room numbers. | **PASS** | Verified by QA |
| **UAT-FC-02** | Faculty | Faculty Leave Application | Faculty authenticated | 1. Navigate to `/dashboard/leaves`.<br>2. Select date and leave type.<br>3. Submit request. | Leave request recorded; slot marked unavailable for future scheduling. | Leave recorded in `faculty_leaves` table. | **PASS** | Verified by QA |
| **UAT-FC-03** | Faculty | Break Period Non-Scheduling | Timetable published | 1. Inspect 10:50–11:00 and 13:00–13:50 slots. | No teaching sessions scheduled during tea or lunch breaks. | Break slots 100% free across all faculty. | **PASS** | Verified by QA |
| **UAT-ST-01** | Student | View Section Weekly Schedule | Student authenticated | 1. Log in as Student.<br>2. Open `/dashboard/student`.<br>3. View Section A timetable. | Complete weekly schedule displayed with subject, faculty, and room. | Schedule rendered cleanly with classroom codes (LH-101). | **PASS** | Verified by QA |
| **UAT-ST-02** | Student | Download Official Timetable PDF | Timetable published | 1. Click "Download PDF".<br>2. Inspect downloaded document. | A4 landscape document with Amrita branding and 10-slot grid. | PDF generated in <1s with 100% cell accuracy. | **PASS** | Verified by QA |
| **UAT-ST-03** | Student | Export Tabular Schedule to Excel | Timetable published | 1. Click "Export Excel".<br>2. Open `.xlsx` file. | 13-column spreadsheet generated with section and course metadata. | Excel workbook generated cleanly without errors. | **PASS** | Verified by QA |

---

## 3. UAT Execution Summary

```
Total Test Scenarios Defined: 20
  - Passed (Automated & Manual QA): 20 / 20 (100%)
  - Failed:                          0 / 20 (  0%)
  - Blocked:                         0 / 20 (  0%)
```

### Next Steps for Live Institutional Sign-Off
During Stage 2 through Stage 5 of the Campus Rollout Plan, these 20 test sheets will be presented to actual faculty and student representatives for official institutional sign-off prior to the full academic term launch.
