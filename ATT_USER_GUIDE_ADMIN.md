# ATT 2.0: USER GUIDE — ADMIN
## Timetable Committee & Academic Operations Manual
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Target Role:** `admin`  
**Primary URL:** `https://att.amrita.edu/dashboard/admin` (Local: `http://localhost:3000/dashboard/admin`)  
**Date:** November 29, 2026

---

## 1. Overview & Authorized Responsibilities

The **Admin** role is designated for the Timetable Committee Chair, Academic Deans, and Campus Scheduling Coordinators. Admins are empowered to manage curriculum records, room inventories, faculty allocations, trigger AI timetable generation, adjust sessions in the Interactive Editor, resolve conflicts using Auto-Repair, submit draft schedules for HOD review, and publish approved timetables.

---

## 2. Login Procedure

1. Open your browser and navigate to `https://att.amrita.edu/login`.
2. Enter your institutional email address (e.g. `dean.academic@my.amrita.edu` or `timetable@amrita.edu`).
3. Enter your password and click **Sign In**.
4. You will be redirected to the Admin Operations Hub at `/dashboard/admin`.

---

## 3. Dashboard Overview & Key Controls

The Admin Dashboard provides access to core scheduling operations:

- **Timetable Operations Card:** Generate new schedules, inspect draft versions, and view publication statuses.
- **Academic Entities Hub:** Manage Classrooms (`/dashboard/admin/rooms`), Faculty Allocations (`/dashboard/admin/faculty`), Sections (`/dashboard/admin/sections`), Subjects (`/dashboard/admin/subjects`), and Programs (`/dashboard/admin/programs`).
- **Conflict Center Alert Banner:** Highlights real-time scheduling collisions requiring committee attention.

---

## 4. Step-by-Step Operational Instructions

### Task 1: Generating a New Master Timetable
1. Navigate to **Master Timetable** (`/dashboard/timetable`).
2. Click the purple **Generate Timetable** button in the top action bar.
3. In the configuration modal:
   - **Academic Year:** Select `2026-27`.
   - **Semester:** Select `1` (Autumn) or `2` (Spring).
   - **Mode:** Select `FULL` for campus-wide scheduling, or `DEPARTMENT` for single-department generation.
   - **Room Tier:** Select `VERIFIED` to restrict scheduling to the 56 physical campus rooms.
   - **Optimization Switches:** Ensure *Dynamic LCV*, *Adaptive GA*, and *Local Search* toggles are enabled.
   - **Seed:** Leave set to `42` (or click randomize).
4. Click **Execute Generation**.
5. The system displays a real-time progress indicator while executing CSP placement, GA mutation, and Local Search refinement.
6. Upon completion (< 5 seconds), the modal displays the placement summary (e.g. `Placed 71/71 sessions, 0 hard violations, Fitness: 75.47%`).
7. Click **Save Draft Version** to persist the timetable.

### Task 2: Modifying Sessions in the Interactive Editor
1. From the navigation sidebar, select **Interactive Editor** (`/dashboard/editor`).
2. Select the draft timetable version from the version dropdown.
3. The editor renders the interactive timetable grid:
   - **Moving a Session:** Click and drag an assignment card to a new slot. Valid target cells highlight in green; prohibited slots (e.g. break times) highlight in red.
   - **Locking a Session:** Click the small padlock icon on any assignment card. When locked (`is_locked = True`), the session is pinned to that day, slot, and room during any subsequent auto-repair or partial regeneration runs.

### Task 3: Resolving Clashes with 1-Click Auto-Repair
1. If manual edits cause a collision, a red alert banner appears: `Violation detected: H3 Room Double Booking`.
2. Click the red alert button: **Resolve Clashes**.
3. Select **Auto-Repair (Minimal Perturbation)**.
4. The solver isolates the conflicting sessions, keeps all valid and locked sessions pinned, and reallocates the broken session to an open compliant slot in under 2 seconds.
5. Review the repaired schedule and click **Accept Repair**.

### Task 4: Submitting Draft for HOD Approval
1. Once the timetable has 0 hard violations, navigate to **Approvals Queue** (`/dashboard/approvals`).
2. Select the draft version and click **Submit for Approval**.
3. Enter remarks for the departmental heads (e.g. *"Semester 1 Computer Science Master Timetable ready for review"*).
4. The status transitions to `submitted`. The department HOD is automatically notified.

### Task 5: Publishing an Approved Timetable
1. When the HOD approves the schedule, the status displays `approved`.
2. As Admin, click the green **Publish Timetable** button.
3. Confirm publication in the dialog.
4. The status transitions to `published`. All live drag-and-drop mutations are locked, and the schedule becomes visible to all faculty and students.

---

## 5. Common Errors & Troubleshooting

| Error Symptom | Probable Cause | Recommended Solution |
|---|---|---|
| **"Generation failed: 0 placements found"** | Incompatible subject hours or insufficient rooms. | Check room availability; ensure `hours_per_week` in subjects matches available time slots. |
| **"Cannot move session: Timetable is published"** | Timetable is in read-only published state. | Create a new draft revision or archive the published version before modifying. |
| **"Rejection reason is required"** | Attempted to reject without providing feedback. | Enter a non-empty explanation string in the rejection modal. |

---

## 6. Logout Procedure

Click on your profile avatar in the top-right header and select **Sign Out**.
