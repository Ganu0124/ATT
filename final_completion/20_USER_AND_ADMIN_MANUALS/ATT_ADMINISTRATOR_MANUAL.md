# ATT 2.0: SYSTEM ADMINISTRATOR OPERATIONS MANUAL
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Audience:** Academic Timetable Administrators, System Administrators  
**File Location:** `D:\ATT\handover\ATT_ADMINISTRATOR_MANUAL.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. System Login & Session Management

### Purpose
To authenticate securely into the ATT 2.0 administrative portal using institutional credentials and receive an encrypted JWT session.

### Required Permissions
- Role: `admin` or `super_admin`.

### Step-by-Step Procedure
1. Open a modern web browser (Google Chrome, Mozilla Firefox, or Microsoft Edge).
2. Navigate to the portal URL: `https://att.amrita.edu/login` (or local development: `http://localhost:3000/login`).
3. Enter your institutional email address (e.g., `admin@my.amrita.edu`).
4. Enter your secure password.
5. Click **Sign In**.
6. The system validates credentials, establishes a cryptographic JWT cookie, and redirects you automatically to `/dashboard/admin`.

### Expected Result
The Administrator Dashboard opens displaying real-time system metrics: Total Departments, Programs, Faculty Roster Count, Room Utilization, and the Current Timetable Status widget.

### Common Errors & Recovery
- **Error 401 Unauthorized:** Invalid password or unverified email.  
  *Recovery:* Verify credentials; if forgotten, use `/reset-password` or contact the Super Administrator.
- **Error 403 Forbidden:** Account authenticated but lacks administrative privileges.  
  *Recovery:* Contact the Institutional Super Administrator to verify role assignment in `profiles`.

---

## 2. Dashboard Navigation

### Purpose
To navigate across the academic configuration modules, timetable engine triggers, and monitoring views.

### Structure
The administrative navigation sidebar provides one-click access to:
- **Academic Setup:** Departments (`/admin/departments`), Programs (`/admin/programs`), Sections (`/admin/sections`), Subjects (`/admin/subjects`), Faculty (`/admin/faculty`), Rooms (`/admin/rooms`), Workload Assignments (`/admin/assignments`).
- **Timetable Operations:** Generator (`/timetable`), Interactive Editor (`/editor`), Conflict Manager (`/conflicts`), Approvals (`/approvals`).
- **Monitoring & System:** Analytics (`/analytics`), Leaves (`/leaves`), Audit Logs (`/admin/audit`), Notifications (`/notifications`).

---

## 3. Department Management (`/dashboard/admin/departments`)

### Purpose
To manage institutional academic departments (e.g., Department of Computer Science & Engineering, Department of Sciences).

### Procedure
1. Navigate to **Academic Setup** > **Departments**.
2. Click **Add Department**.
3. Enter:
   - Department Name (e.g., `Computer Science & Engineering`).
   - Department Code (e.g., `CSE`).
   - Campus Location (Default: `Mysuru Campus`).
4. Click **Save Department**.

### Expected Result
New department is saved to the database and appears immediately in program and faculty assignment dropdowns.

### Common Errors & Recovery
- **Duplicate Code Error:** Department code already exists.  
  *Recovery:* Department codes must be globally unique across the institution.

---

## 4. Program Management (`/dashboard/admin/programs`)

### Purpose
To define degree programs, total semester count, and graduation requirements.

### Procedure
1. Navigate to **Academic Setup** > **Programs**.
2. Click **Create Program**.
3. Select Parent Department, enter Program Name (e.g., `Bachelor of Computer Applications`), Program Code (`BCA`), and Total Semesters (`6`).
4. Click **Create**.

---

## 5. Academic Year & Semester Configuration

### Purpose
To establish the active academic calendar term (e.g., Academic Year `2026-27`, Odd Semester `1, 3, 5`).

### Procedure
1. Navigate to **Timetable Setup** > **Semester Config**.
2. Set Active Academic Year: `2026-27`.
3. Set Term Type: `ODD` (Semesters 1, 3, 5) or `EVEN` (Semesters 2, 4, 6).
4. Save configuration. All subsequent timetable generations bind strictly to this active term.

---

## 6. Faculty Management (`/dashboard/admin/faculty`)

### Purpose
To maintain the faculty directory, academic designations, and weekly teaching caps.

### Procedure
1. Navigate to **Faculty**.
2. Click **Add Faculty Member**.
3. Enter Full Name, Institutional Email, Designation (Assistant Professor, Associate Professor, Professor), Department, and Max Weekly Teaching Hours (Default: `18`).
4. Click **Save Faculty**.

---

## 7. Subject Management (`/dashboard/admin/subjects`)

### Purpose
To register course catalog details, credit values, weekly lecture hours, and laboratory flags.

### Procedure
1. Navigate to **Subjects**.
2. Click **Add Subject**.
3. Enter Subject Code (e.g., `21CSA101`), Subject Name (e.g., `Data Structures & Algorithms`), Weekly Lecture Hours (`3`), Weekly Lab Hours (`2`), Total Credits (`4`).
4. Check **Requires Computer Lab** if practical sessions need dedicated workstation rooms.
5. Click **Save Subject**.

---

## 8. Section Management (`/dashboard/admin/sections`)

### Purpose
To define student cohorts, batch capacities, and home classroom associations.

### Procedure
1. Navigate to **Sections**.
2. Click **Add Section**.
3. Select Program (e.g., `BCA`), Semester (`1`), Section Name (`Section A`), and Student Count (`45`).
4. Click **Save Section**.

---

## 9. Room & Facility Management (`/dashboard/admin/rooms`)

### Purpose
To maintain campus classrooms, computer laboratories, and lecture hall capacities.

### Procedure
1. Navigate to **Rooms**.
2. Click **Add Room**.
3. Enter Room Number (e.g., `A-101`), Building (`Main Academic Block`), Floor (`1`), Seating Capacity (`60`), Room Type (`Classroom` or `Computer Lab`).
4. Check equipment flags: `Projector`, `Audio System`, `AC`.
5. Click **Save Room**.

---

## 10. Faculty Availability Configuration

### Purpose
To set day/slot restrictions for visiting professors, adjunct faculty, or administrators with administrative duties.

### Procedure
1. Navigate to **Faculty** > Select Faculty Member > **Availability Matrix**.
2. Click on the 5-day grid to toggle slots between `Available` (Green) and `Unavailable` (Red).
3. Click **Save Availability**. The CSP solver respects these as Hard Constraint H4.

---

## 11. Faculty Leave Management (`/dashboard/leaves`)

### Purpose
To record approved faculty leave dates and trigger schedule adjustments.

### Procedure
1. Navigate to **Leaves**.
2. Review pending leave applications submitted by faculty.
3. Click **Approve** or **Reject**. Approved leaves are enforced as Hard Constraint H5.

---

## 12. Automated Timetable Generation (`/dashboard/timetable`)

### Purpose
To trigger the hybrid AI engine (CSP + GA + Local Search) to synthesize a collision-free timetable.

### Procedure
1. Navigate to **Timetable** > **Generate Schedule**.
2. Verify Active Academic Year (`2026-27`) and Semester Term.
3. Select Optimization Parameters:
   - Population Size: `50` (Default).
   - Max Generations: `150` (Default).
   - Local Search: `Enabled`.
   - Random Seed: `42` (for deterministic reproducibility).
4. Click **Start Generation**.
5. Monitor real-time engine telemetry (MRV placement, GA fitness curve, Local Search progress).

### Expected Result
Within 1.5 to 3.0 seconds, the engine places 100% of required sessions (71/71), reports 0 Hard Violations, and creates a new timetable version in `draft` status.

---

## 13. Conflict Identification (`/dashboard/conflicts`)

### Purpose
To inspect hard and soft constraint violations across any generated or manually edited timetable.

### Procedure
1. Navigate to **Conflicts**.
2. Select Timetable Version.
3. The dashboard lists all flagged collisions categorized by severity:
   - **Critical (Hard Violations):** Room collisions, faculty collisions, capacity overruns.
   - **Advisory (Soft Penalties):** Consecutive teaching > 3h, student idle gaps.

---

## 14. Automated Conflict Repair

### Purpose
To resolve conflicts automatically using minimal perturbation without disturbing the entire schedule.

### Procedure
1. On the **Conflicts** screen, click **Auto-Repair Schedule**.
2. The minimal-perturbation solver locks unaffected sessions and relocates conflicting sessions.
3. Inspect the before-and-after diff. Click **Accept Repair**.

---

## 15. Drag-and-Drop Timetable Editor (`/dashboard/editor`)

### Purpose
To make fine-grained manual adjustments to class placements.

### Procedure
1. Navigate to **Editor**.
2. Select Program, Semester, and Section.
3. Click and drag any session card to an open time slot.
4. If the target slot causes a collision, the cell highlights red and displays an explanation.
5. Click **Lock Session** to pin a specific class to its current coordinates so automated repair will not move it.
6. Click **Save Changes**.

---

## 16. Timetable Submission & Approval Workflow (`/dashboard/approvals`)

### Purpose
To advance the timetable through its formal governance lifecycle.

### Lifecycle States
`draft` -> `submitted` -> `approved` -> `published` -> `archived`

### Procedure
1. Review the finalized draft in the editor.
2. Click **Submit to HOD for Review**. The state transitions from `draft` to `submitted`.
3. The HOD receives a notification and reviews the schedule.

---

## 17. Publishing the Timetable

### Purpose
To make the approved timetable officially visible to faculty and students across the campus portal.

### Procedure
1. Navigate to **Approvals**.
2. Verify that the timetable version has been approved by the HOD (`status = 'approved'`).
3. Click **Publish Official Timetable**.
4. Confirm the prompt. The status changes to `published`. All faculty and student portals update immediately.

---

## 18. Timetable Version Management

### Purpose
To archive superseded timetables and maintain institutional historical records.

### Procedure
1. Navigate to **Timetable** > **Version History**.
2. View all past versions with timestamp, creator, and approval logs.
3. Click **Archive** on outdated versions. Archived schedules remain read-only for audit compliance.

---

## 19. Exporting Schedules to PDF (`/dashboard/timetable`)

### Purpose
To generate publication-grade PDF printouts for physical notice boards and faculty distribution.

### Procedure
1. Navigate to **Timetable** > Select Published Version.
2. Click **Export** > **Export as PDF**.
3. Select formatting options: Section Grid, Master Department Grid, or Individual Faculty Cards.
4. Click **Download PDF**. The system generates the vector PDF using `jsPDF`.

---

## 20. Exporting Schedules to Excel (`/dashboard/timetable`)

### Purpose
To download raw tabular data for academic registry and accreditation reporting.

### Procedure
1. Navigate to **Timetable** > Select Published Version.
2. Click **Export** > **Export as Excel (.xlsx)**.
3. The downloaded spreadsheet contains sheets for Master Schedule, Room Utilization, and Faculty Workload.

---

## 21. Reports and Analytics (`/dashboard/analytics`)

### Purpose
To evaluate classroom capacity utilization, laboratory idle time, and faculty teaching load equity.

### Metrics Available
- **Room Utilization Rate (%):** Hours booked vs. total weekly available periods.
- **Faculty Workload Balance:** Visual bar charts showing teaching load vs. 18h cap.
- **Peak Hour Congestion:** Heatmap of campus movement during morning and lunch transitions.

---

## 22. User Account Management

### Purpose
To provision accounts and assign roles (`super_admin`, `admin`, `hod`, `faculty`, `student`).

### Procedure
1. Navigate to **Administration** > **User Accounts**.
2. To assign an HOD: Locate faculty profile, change role dropdown from `faculty` to `hod`.
3. Click **Save User Permissions**.

---

## 23. Audit Log Inspection (`/dashboard/admin/audit`)

### Purpose
To review historical logs of all administrative actions, timetable edits, and approval events.

### Procedure
1. Navigate to **Academic Setup** > **Audit Logs**.
2. Filter by User, Date Range, or Event Type (`TIMETABLE_GENERATE`, `ENTRY_MOVE`, `VERSION_PUBLISH`).
3. View timestamp, originating IP, and modified entity IDs.

---

## 24. Notification Dispatch (`/dashboard/notifications`)

### Purpose
To broadcast schedule release announcements or classroom change notices to faculty and students.

### Procedure
1. Navigate to **Notifications** > **Compose Alert**.
2. Select Target Audience: `All Campus`, `Department: CSE`, or `Section: BCA-1A`.
3. Enter Subject and Message text.
4. Click **Send Notification**.

---

## 25. System Troubleshooting & Diagnostics

| Symptom | Probable Cause | Corrective Action |
| :--- | :--- | :--- |
| Engine fails with 0 placements | Unresolvable hard constraints (e.g., room capacity < section size) | Check Room Seating Capacity vs Section Enrollment in Section 8 & 9 |
| PostgREST returns HTTP 403 | RLS policy missing on remote Supabase instance | Have DBA run the SQL migration script from `ATT_POSTGRESQL_RLS_AUDIT.md` |
| Drag-and-drop editor shows Red | Target slot has an existing faculty or room collision | Drop into an empty slot or use **Auto-Repair** |
| Published schedule not showing on student portal | Version status is still `approved` rather than `published` | Complete Step 17 (Publish Official Timetable) |
