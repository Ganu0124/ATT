# ATT 2.0: ROLE-BASED DASHBOARD ARCHITECTURE & DOCUMENTATION
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Architectural Routing & Dynamic Adaptation
ATT 2.0 implements role-based dashboard rendering through an intelligent adaptive router in `frontend/app/dashboard/page.tsx`:
- When a user navigates to `/dashboard`, the router checks `user.role` from the Zustand `useAuthStore`.
- The router mounts the dedicated role interface seamlessly while allowing administrative users to preview other roles using the live Role Switcher dropdown.

```typescript
// Role Mapping
super_admin  -> <SuperAdminDashboard />  (/dashboard/super-admin)
admin        -> <AdminDashboard />       (/dashboard)
hod          -> <HODDashboard />         (/dashboard/hod)
faculty      -> <FacultyDashboard />     (/dashboard/faculty)
student      -> <StudentDashboard />     (/dashboard/student)
```

---

### 2. Dashboard Specifications by Role

#### 1. Super Admin Dashboard (`app/dashboard/super-admin/page.tsx`)
- **Audience:** Campus Director, Dean of Engineering, Chief Systems Administrator.
- **Key Modules:**
  - Campus-wide KPI Summary: Faculty Count, Enrolled Students, Active Sections, Conflict-Free Schedules, Audit Trail Volume.
  - Multi-Department Lifecycle Matrix: Current status of CSE, ECE, AI & DS, and Sciences timetables.
  - System Security & Health: Supabase connection integrity, API latency, engine solver uptime.
  - System-wide Audit Trail: Instant review of create, delete, and publish operations across all entities.

#### 2. Admin Dashboard (`app/dashboard/page.tsx` default)
- **Audience:** Academic Dean, Timetable Committee Convener.
- **Key Modules:**
  - Operational KPIs: Pending Approvals, Total Rooms, Utilization Percent, Conflict Count.
  - Quick Generation Gate: Single-click AI Timetable Generator launcher.
  - Infrastructure Health: Classrooms vs. Laboratory occupancy monitoring.
  - Entity Shortcuts: Direct links to Faculty, Rooms, Subjects, Sections, Calendar, and Programs.

#### 3. Head of Department (HOD) Dashboard (`app/dashboard/hod/page.tsx`)
- **Audience:** Department Heads (e.g., Computer Science & Engineering).
- **Key Modules:**
  - Department Faculty Workload Matrix: Real-time tracking of individual teacher hours against the 18 hrs/wk standard.
  - Curriculum Subject Allotment: Credit-based class distribution (Theory vs. Lab practicals).
  - Department Section Schedules: Class rosters and daily period allocations.
  - Formal Approval Gate: Review timetable drafts submitted by the scheduling committee, with Approve and Reject (with required rationale) actions.

#### 4. Faculty Dashboard (`app/dashboard/faculty/page.tsx`)
- **Audience:** Professors, Associate Professors, Assistant Professors, Lab Instructors.
- **Key Modules:**
  - Personal Teaching Schedule: Clean day-by-day weekly breakdown showing subject, classroom/lab, section, and period times.
  - Workload Compliance Gauge: Weekly assigned contact hours against individual contract caps.
  - Continuous Period Safeguard: Visual alert confirming no faculty member has 4 consecutive periods (H4 verified).
  - Quick Leave Application: Instant leave submission modal linked to HOD approval workflow.

#### 5. Student Dashboard (`app/dashboard/student/page.tsx`)
- **Audience:** Undergraduates and Postgraduates (B.Tech, M.Tech, MCA, B.Sc).
- **Key Modules:**
  - Cohort Section Schedule: Instant view of the student's assigned class section timetable.
  - Lab Practical Highlights: Visual distinction for 2-hour continuous laboratory sessions.
  - Campus Classroom Locator: Room and floor details for every lecture to prevent between-class transit delays.
  - Instant PDF Download: Direct export of the official weekly schedule formatted for mobile and print.

---

### 3. Role Permission Matrix (RBAC)

| Capability / Screen | Super Admin | Admin | HOD | Faculty | Student |
|---|:---:|:---:|:---:|:---:|:---:|
| Generate Timetable (CSP/GA) | ✅ | ✅ | ❌ | ❌ | ❌ |
| Drag & Drop Interactive Editor | ✅ | ✅ | ❌ | ❌ | ❌ |
| Run Phase 4 Auto-Repair | ✅ | ✅ | ❌ | ❌ | ❌ |
| Submit for Approval | ✅ | ✅ | ❌ | ❌ | ❌ |
| Approve Timetable Version | ✅ | ✅ | ✅ | ❌ | ❌ |
| Publish Official Timetable | ✅ | ✅ | ❌ | ❌ | ❌ |
| Manage Faculty & Rooms | ✅ | ✅ | ❌ | ❌ | ❌ |
| View Personal Schedule | ✅ | ✅ | ✅ | ✅ | ❌ |
| View Section Timetable | ✅ | ✅ | ✅ | ✅ | ✅ |
| Export Official PDF / Excel | ✅ | ✅ | ✅ | ✅ | ✅ |
