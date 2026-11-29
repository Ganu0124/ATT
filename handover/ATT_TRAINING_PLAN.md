# ATT 2.0: INSTITUTIONAL TRAINING CURRICULUM & WORKSHOP PLAN
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Audience:** Administrators, HODs, Coordinators, Faculty, Students  
**File Location:** `D:\ATT\handover\ATT_TRAINING_PLAN.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Overview & Training Architecture

To ensure smooth institutional adoption and change management, ATT 2.0 provides a structured, multi-tier training curriculum tailored to each user role.

```
┌────────────────────────────────────────────────────────────────────────┐
│                      ATT 2.0 TRAINING TIERS                            │
├────────────────────────────────────────────────────────────────────────┤
│  TIER 1: Administrator Operations Intensive (120 Minutes / 2 Hours)    │
│  TIER 2: HOD & Academic Coordinator Masterclass (90 Minutes)           │
│  TIER 3: Faculty Practical Workshop (45 Minutes)                       │
│  TIER 4: Student Orientation & Portal Walkthrough (30 Minutes)         │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Tier 1: Administrator Operations Intensive (2 Hours)

- **Target Audience:** Systems Administrators, Academic Registry Timetable Officers.
- **Duration:** 120 Minutes (2.0 Hours).
- **Prerequisites:** Administrative portal login credentials; laptop with modern browser.

### 2.1 Learning Objectives
1. Master end-to-end master data configuration (Departments, Programs, Faculty, Rooms, Sections).
2. Successfully execute automated timetable generation and interpret solver telemetry.
3. Diagnose hard constraint conflicts and execute minimal-perturbation automated repairs.
4. Perform manual slot adjustments via the drag-and-drop editor and manage version lifecycles.

### 2.2 Session Outline & Topics
- **00:00 – 00:25:** Master Entity Setup: Creating Sections, Room seating limits, and Equipment flags.
- **00:25 – 00:50:** Curricular Mapping: Course credits, Lab hour blocks, and Faculty teaching assignments.
- **00:50 – 01:15:** The AI Engine: Solver modes (FULL vs REPAIR), Seed determinism, and Execution profiling.
- **01:15 – 01:40:** Interactive Grid Editing: Dnd-Kit controls, Collision highlighting, and Session locking.
- **01:40 – 02:00:** Production Governance: Lifecycle transitions, Exporting PDF/Excel, and Audit log inspection.

### 2.3 Demonstration Steps
1. The instructor logs into `/dashboard/admin`.
2. Adds a new computer lab (`Lab 3`, capacity 40, equipment: `Projector`, `Networked PCs`).
3. Launches timetable generation for Semester 1; points out MRV node exploration in terminal logs.
4. Intentionally creates a room collision by moving Session 3 into an occupied slot; demonstrates instant validator alert.
5. Clicks **Auto-Repair**; demonstrates how the repair engine clears the collision while preserving locked sessions.

### 2.4 Practical Exercise
- **Task:** Each administrator must log into their training account, import 10 new subject offerings, execute a generation run, lock Session 1, inject a faculty collision, and successfully resolve it using the automated repair tool.

### 2.5 Assessment Questions
1. *What happens to a timetable version's fitness score if exactly one hard constraint is violated?*  
   (Answer: Fitness score drops to 0.0, and the validator rejects approval).
2. *Why must practical laboratory courses be configured with consecutive period flags?*  
   (Answer: To satisfy Hard Constraint H14 ensuring 2 continuous post-lunch teaching hours).

---

## 3. Tier 2: HOD & Coordinator Masterclass (90 Minutes)

- **Target Audience:** Heads of Department, Program Chairs, Timetable Coordinators.
- **Duration:** 90 Minutes (1.5 Hours).
- **Prerequisites:** HOD credentials; familiarity with departmental course offerings.

### 3.1 Learning Objectives
1. Understand the 20 Hard Constraints (H1–H20) and 14 Soft Constraints (S1–S14).
2. Confidently evaluate submitted timetable drafts against institutional workload benchmarks.
3. Effectively utilize the approval and rejection lifecycle (including mandatory feedback logging).
4. Monitor faculty teaching load distribution and classroom utilization efficiency.

### 3.2 Session Outline & Topics
- **00:00 – 00:20:** Academic Quality Metrics: Soft constraint fitness curves and penalty weightings.
- **00:20 – 00:45:** Version Inspection: Multi-version side-by-side comparison and change diffing.
- **00:45 – 01:10:** The Approval Protocol: State machine enforcement (`submitted` -> `approved` -> `published`).
- **01:10 – 01:30:** Departmental Reporting: Workload balance review, PDF master grid export, and accreditation data.

### 3.3 Practical Exercise
- **Task:** Review a submitted draft timetable, identify a simulated faculty overload (> 18h), execute a formal rejection with mandatory feedback, inspect the admin's revised submission, and execute formal publication.

---

## 4. Tier 3: Faculty Practical Workshop (45 Minutes)

- **Target Audience:** Professors, Associate Professors, Assistant Professors, Lab Instructors.
- **Duration:** 45 Minutes.
- **Prerequisites:** Faculty institutional email and portal access.

### 4.1 Learning Objectives
1. Access and navigate the personalized Faculty Dashboard (`/dashboard/faculty`).
2. Verify personal weekly teaching load against the 18-hour institutional cap.
3. Submit availability preferences and online leave applications.
4. Export personal schedule to PDF and synchronize with personal smartphone calendars.

### 4.2 Session Outline & Topics
- **00:00 – 00:15:** Login, dashboard navigation, and weekly class grid inspection.
- **00:15 – 00:30:** Classroom navigation, equipment drawer review, and reporting timetable issues.
- **00:30 – 00:45:** Submitting leave applications (`/dashboard/leaves`), notification management, and PDF export.

---

## 5. Tier 4: Student Orientation & Portal Walkthrough (30 Minutes)

- **Target Audience:** Enrolled Students (BCA, MCA, B.Tech CSE).
- **Duration:** 30 Minutes.
- **Prerequisites:** Student portal login.

### 5.1 Learning Objectives
1. Locate and view your section's active weekly class schedule.
2. Identify lecture hall numbers, building locations, and instructor designations.
3. Download offline PDF class timetables and monitor real-time room adjustment alerts.
4. Understand student privacy and read-only boundaries.

### 5.2 Session Outline & Topics
- **00:00 – 00:15:** Accessing `/dashboard/student`, reading the timetable grid, identifying break times.
- **00:15 – 00:30:** Mobile device navigation, downloading printable PDF schedules, and checking notification alerts.
