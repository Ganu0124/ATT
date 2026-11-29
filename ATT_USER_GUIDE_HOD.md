# ATT 2.0: USER GUIDE — HEAD OF DEPARTMENT (HOD)
## Departmental Schedule Review, Workload Audit & Approval Manual
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Target Role:** `hod`  
**Primary URL:** `https://att.amrita.edu/dashboard/hod` (Local: `http://localhost:3000/dashboard/hod`)  
**Date:** November 29, 2026

---

## 1. Overview & Authorized Responsibilities

The **Head of Department (HOD)** role provides academic leadership and schedule oversight for a designated academic department (e.g. Department of Computer Science & Engineering). HODs review draft timetables submitted by the Timetable Committee, monitor faculty workload compliance against the university's 18-hour weekly cap, verify laboratory allocations, approve compliant schedules, or reject schedules with structured feedback for remediation.

---

## 2. Login Procedure

1. Navigate to `https://att.amrita.edu/login`.
2. Enter your institutional faculty email (e.g. `hod.cse@my.amrita.edu` or `dr.sharma@amrita.edu`).
3. Enter your password and click **Sign In**.
4. The system validates your HOD profile and directs you to the HOD Review Hub at `/dashboard/hod`.

---

## 3. Dashboard Overview & Key Controls

The HOD Dashboard displays three primary panels:

### A. Pending Approvals Queue
- Highlights submitted timetable versions awaiting your departmental review.
- Shows total instructional hours, placed sessions, and fitness scores.

### B. Department Faculty Workload Matrix
- Lists all departmental faculty members with their weekly allocated contact hours.
- Visual status badges:
  - **Normal Load (Green):** Allocated hours $\le 16$h/week.
  - **Maximum Cap (Yellow):** Allocated hours = 17h or 18h/week.
  - **Overload Warning (Red):** Allocated hours $> 18$h/week (Violates Hard Constraint H13).

### C. Departmental Timetable Views
- Interactive weekly view filtered to all sections belonging to your department (e.g. B.Tech CSE Semester 1, 3, 5, 7).

---

## 4. Step-by-Step Operational Instructions

### Task 1: Reviewing a Submitted Timetable
1. In the pending approvals card, click **Review Version**.
2. The system loads the complete departmental schedule in the grid view.
3. Verify that:
   - All core subjects have their required weekly periods scheduled.
   - 2-hour continuous laboratory sessions are allocated to specialized computer labs without split periods.
   - Break periods (Tea Break 10:50–11:00 and Lunch Break 13:00–13:50) contain zero teaching sessions.
   - Saturday sessions do not extend beyond 13:00.

### Task 2: Auditing Faculty Workloads
1. From the sidebar, click **Faculty Workloads** or view the workload widget on `/dashboard/hod`.
2. Inspect the **Assigned Hours** column for each faculty member.
3. Confirm that no faculty member is scheduled for more than 3 consecutive teaching hours without an idle gap or break period.

### Task 3: Approving the Departmental Schedule
1. Once satisfied that the timetable satisfies all departmental requirements:
2. Click the green **Approve Timetable** button in the top action bar.
3. A confirmation dialog will summarize the approval record.
4. Click **Confirm Approval**.
5. The timetable status updates to `approved`. The Dean Academic and Timetable Committee are notified that the schedule is authorized for campus publication.

### Task 4: Rejecting a Timetable with Remediation Feedback
1. If you discover an issue (e.g. *"Dr. Margaret Hopper has two difficult subjects back-to-back on Thursday afternoon"*):
2. Click the red **Reject Schedule** button.
3. A modal prompt appears: **Reason for Rejection (Required)**.
4. Type specific, actionable instructions for the scheduling committee.
5. Click **Submit Rejection**.
6. The timetable reverts to `draft` status, and your comments are appended to the version change log.

---

## 5. Common Errors & Troubleshooting

| Error Symptom | Probable Cause | Recommended Solution |
|---|---|---|
| **"Cannot approve: Status is draft"** | Timetable committee has not yet formally submitted the version. | Request the Timetable Committee Chair to submit the draft for review. |
| **"Rejection blocked: Reason cannot be empty"** | Attempted to click submit without typing comments. | Enter at least one sentence describing the required schedule adjustments. |
| **"No department data displayed"** | Account is not linked to a `department_id`. | Contact Campus Super Admin to assign your department profile in the database. |

---

## 6. Logout Procedure

Click your profile name in the top-right header and select **Sign Out**.
