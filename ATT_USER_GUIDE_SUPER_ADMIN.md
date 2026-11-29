# ATT 2.0: USER GUIDE — SUPER ADMIN
## Campus IT Administrator & University Executive Operations Manual
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Target Role:** `super_admin`  
**Primary URL:** `https://att.amrita.edu/dashboard/super-admin` (Local: `http://localhost:3000/dashboard/super-admin`)  
**Date:** November 29, 2026

---

## 1. Overview & Authorized Responsibilities

The **Super Admin** role holds university-wide administrative privileges across all campuses, faculties, departments, and academic years. Super Admins supervise system health, inspect administrative audit trails, manage global tenant settings, and override standard departmental access controls when necessary.

---

## 2. Login Procedure

1. Open your web browser (Chrome, Firefox, Edge, or Safari) and navigate to `https://att.amrita.edu/login`.
2. Enter your institutional email address (e.g. `registrar@amrita.edu` or `itadmin@my.amrita.edu`).
3. Enter your secure password.
4. Click the blue **Sign In** button.
5. Upon successful authentication, the system detects your `super_admin` role and automatically redirects you to the Super Admin Control Hub at `/dashboard/super-admin`.

---

## 3. Dashboard Overview & Key Controls

The Super Admin dashboard is structured into four primary operational panes:

### A. Campus KPI Metric Cards
- **Total Departments:** Active academic departments (e.g. Computer Science, Electronics, Mechanical, Sciences).
- **Total Active Faculty:** Registered teaching staff across all faculties.
- **Campus Room Inventory:** Total instructional rooms, lecture halls, and specialized laboratories.
- **Published Timetables:** Total active master schedules in production.

### B. Quick Navigation Bar
- **System Audit Log (`/dashboard/admin/audit`):** Complete chronological telemetry of all administrative actions.
- **Master Infrastructure (`/dashboard/admin/rooms`):** Campus-wide room tier inspection (Verified, Benchmark, Synthetic).
- **Cross-Department Schedule Viewer (`/dashboard/timetable`):** Global schedule viewer with multi-department filtering.

### C. System Health Telemetry Widget
- Displays API responsiveness, database connection pool status, and memory consumption.

---

## 4. Step-by-Step Operational Instructions

### Task 1: Inspecting Administrative Audit Logs
1. From the sidebar or dashboard quick links, click **Audit Logs** (`/dashboard/admin/audit`).
2. The audit log displays an immutable history of events:
   - **Timestamp:** UTC / IST timestamp of action.
   - **User ID / Email:** Administrator who executed the action.
   - **Action Type:** e.g. `CREATE_TIMETABLE`, `PUBLISH_TIMETABLE`, `MODIFY_SESSION`, `APPROVE_VERSION`.
   - **Entity Details:** Affected section, room, or faculty ID.
   - **Request ID:** Correlation identifier for error tracing.
3. Use the search filter to query actions performed by a specific user or within a specific date range.

### Task 2: Reviewing Cross-Department Schedules
1. Navigate to **Master Timetable** (`/dashboard/timetable`).
2. In the top filter bar, click the **Department** dropdown.
3. Select any campus department (e.g. *Electronics and Communication Engineering*).
4. The grid updates dynamically, rendering all weekly lecture sessions, break slots, and assigned lecture halls.

---

## 5. Common Errors & Troubleshooting

| Error Symptom | Probable Cause | Recommended Solution |
|---|---|---|
| **"403 Forbidden: Insufficient permissions"** | Authenticated as standard `faculty` or `student`. | Verify that your account profile in Supabase `profiles` table has `role = 'super_admin'`. |
| **"Database connection degraded" badge** | Temporary network interruption between backend and Supabase. | Inspect backend logs via `GET /ready`. The frontend will automatically serve cached sample data. |
| **"Unable to load audit logs"** | Excessive date range query. | Use the date range filter to restrict search to the past 7 days. |

---

## 6. Logout Procedure

1. In the top-right corner of the application header, click on your user avatar.
2. In the dropdown menu, select **Sign Out**.
3. The application purges your session token from local storage and redirects you securely to `/login`.
