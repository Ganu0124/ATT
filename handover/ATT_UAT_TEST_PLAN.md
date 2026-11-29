# ATT 2.0: USER ACCEPTANCE TESTING (UAT) MASTER PLAN
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Audience:** Human Quality Assurance Testers, Institutional Stakeholders  
**File Location:** `D:\ATT\handover\ATT_UAT_TEST_PLAN.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. UAT Execution Rules & Governance

1. **Human Execution Required:** The test cases defined in this plan are prepared specifically for **human execution** by institutional personnel (Super Admin, Admin, HOD, Faculty, Student).
2. **Zero Fabrication Policy:** Test results must **never** be pre-marked as "Passed" prior to actual human execution. The "Actual Result", "Pass/Fail", "Tester Signature", and "Date" columns are strictly reserved for the authorized human tester.
3. **Execution Environment:** UAT must be executed against the staging environment (`https://staging-att.amrita.edu` or verified local staging instance).

---

## 2. Role-Specific UAT Test Cases

### 2.1 Super Admin Test Cases

| Test ID | Role | Preconditions | Test Steps | Expected Result | Actual Result | Status | Tester | Date |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **UAT-SA-01** | Super Admin | User provisioned with `role: super_admin`. | 1. Navigate to `/login`.<br>2. Enter credentials.<br>3. Verify redirect. | Successfully redirected to `/dashboard/super-admin` with full system controls visible. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-SA-02** | Super Admin | Super admin logged in. | 1. Navigate to `/dashboard/admin/audit`.<br>2. Filter audit logs by event type.<br>3. Inspect payload. | Complete immutable security and activity audit logs render with timestamp, IP, and user ID. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-SA-03** | Super Admin | Super admin logged in. | 1. Navigate to System Settings.<br>2. Trigger manual backup snapshot.<br>3. Check backup status. | System executes backup routine and confirms snapshot creation in `backups/`. | _[To be filled by tester]_ | PENDING | ______ | ______ |

---

### 2.2 System Administrator Test Cases

| Test ID | Role | Preconditions | Test Steps | Expected Result | Actual Result | Status | Tester | Date |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **UAT-ADM-01** | Admin | Admin credentials active. | 1. Log in at `/login`.<br>2. Verify dashboard widgets. | Admin Dashboard renders with counts for Departments, Programs, Faculty, and Rooms. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-ADM-02** | Admin | Admin logged in. | 1. Go to `/admin/rooms`.<br>2. Click 'Add Room'.<br>3. Enter room data and submit. | New room is saved to database and appears in room inventory list. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-ADM-03** | Admin | Baseline academic data imported. | 1. Go to `/timetable`.<br>2. Set Year `2026-27`, Sem `1`.<br>3. Click 'Start Generation'. | Engine places 71/71 sessions with 0 hard violations in < 3s; creates `draft` version. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-ADM-04** | Admin | Timetable draft exists. | 1. Go to `/editor`.<br>2. Drag a session card to empty slot.<br>3. Click 'Save Changes'. | Session coordinates update; grid confirms persistence without constraint errors. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-ADM-05** | Admin | Timetable draft ready. | 1. Open draft version.<br>2. Click 'Submit to HOD for Review'. | Version status transitions from `draft` to `submitted`; HOD alert dispatched. | _[To be filled by tester]_ | PENDING | ______ | ______ |

---

### 2.3 Head of Department (HOD) Test Cases

| Test ID | Role | Preconditions | Test Steps | Expected Result | Actual Result | Status | Tester | Date |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **UAT-HOD-01** | HOD | User has `role: hod`. | 1. Log in at `/login`.<br>2. Inspect `/dashboard/hod`. | HOD Dashboard displays department metrics, pending submissions, and workload meter. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-HOD-02** | HOD | Timetable version `submitted`. | 1. Open submitted draft.<br>2. Inspect constraint breakdown.<br>3. Verify 0 hard violations. | Summary modal shows 0 hard violations, soft fitness score (target >= 70%), and workload bars. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-HOD-03** | HOD | Submission contains defect. | 1. Click 'Reject Timetable'.<br>2. Leave reason empty & submit.<br>3. Enter reason & confirm. | Empty reason is blocked with validation error; valid reason transitions state to `draft`. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-HOD-04** | HOD | Submission verified. | 1. Click 'Approve Timetable'.<br>2. Confirm dialog. | Version status transitions to `approved`. Approval timestamp and HOD User ID recorded. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-HOD-05** | HOD | Version in `approved` state. | 1. Click 'Publish Official Timetable'.<br>2. Confirm prompt. | Version status changes to `published`; public portal, student view, and faculty view update. | _[To be filled by tester]_ | PENDING | ______ | ______ |

---

### 2.4 Faculty Member Test Cases

| Test ID | Role | Preconditions | Test Steps | Expected Result | Actual Result | Status | Tester | Date |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **UAT-FAC-01** | Faculty | Faculty account active. | 1. Log in at `/login`.<br>2. Inspect `/dashboard/faculty`. | Personal weekly schedule renders; total teaching load displayed accurately against 18h cap. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-FAC-02** | Faculty | Published schedule active. | 1. Click classroom identifier on class card.<br>2. Review drawer. | Room location, building, floor, seating capacity, and audio-visual equipment details open. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-FAC-03** | Faculty | Faculty logged in. | 1. Navigate to `/dashboard/leaves`.<br>2. Submit leave request.<br>3. Verify list. | Leave application created in `pending` state; notification routed to HOD. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-FAC-04** | Faculty | Schedule active. | 1. Click 'Download PDF'.<br>2. Verify downloaded file. | High-resolution printable PDF opens with correct teacher name, days, slots, and rooms. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-FAC-05** | Faculty | Faculty attempting admin operation. | 1. Attempt navigating to `/dashboard/admin`.<br>2. Check response. | Access strictly forbidden (HTTP 403); redirected away from administrative console. | _[To be filled by tester]_ | PENDING | ______ | ______ |

---

### 2.5 Student Test Cases

| Test ID | Role | Preconditions | Test Steps | Expected Result | Actual Result | Status | Tester | Date |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **UAT-STU-01** | Student | Student account enrolled in BCA-1A. | 1. Log in at `/login`.<br>2. Inspect `/dashboard/student`. | Clean section class grid displays all lectures and labs; morning and lunch breaks clearly marked. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-STU-02** | Student | Student logged in. | 1. Click 'Download Timetable (PDF)'.<br>2. Open file. | Formatted A4 section schedule downloads with university header and full subject codes. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-STU-03** | Student | Student attempting faculty/admin access. | 1. Attempt visiting `/dashboard/faculty` or `/dashboard/admin`. | Access denied (HTTP 403); user cannot inspect faculty personal details or system settings. | _[To be filled by tester]_ | PENDING | ______ | ______ |
| **UAT-STU-04** | Student | Student logged in. | 1. Click User Menu.<br>2. Click 'Log Out'. | Session cookie cleared; redirected to public `/login` screen. Back button cannot access data. | _[To be filled by tester]_ | PENDING | ______ | ______ |

---

## 3. UAT Execution Sign-Off & Defect Summary

```
=============================================================================
ATT 2.0 USER ACCEPTANCE TESTING SIGN-OFF SUMMARY
=============================================================================
Total Test Cases:             20
Cases Passed:                 _____ / 20
Cases Failed:                 _____ / 20
Critical Defects Flagged:     _____

UAT Lead Tester Name:         _______________________________________________
Designation:                  _______________________________________________
Signature:                    _______________________________________________
Date Completed:               YYYY-MM-DD
=============================================================================
```
