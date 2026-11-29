# ATT 2.0: CAMPUS ROLLOUT PLAN & INSTITUTIONAL ADOPTION ROADMAP
## 6-Stage Controlled Deployment, Data Verification Checklist, and Governance Runbook
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Phase:** 7 of 7 (Stage K Campus Rollout Preparation)  
**Campus Location:** Bogadi Road, Mysuru, Karnataka 570026  
**Date:** November 29, 2026  
**Status:** APPROVED FOR STAGED INSTITUTIONAL ROLLOUT

---

## 1. Executive Summary & Rollout Philosophy

The rollout of the Automatic Timetable Generator (ATT 2.0) across Amrita Vishwa Vidyapeetham, Mysuru Campus follows a **phased, gated adoption methodology**. Rather than deploying university-wide in a single risky cutover, the rollout advances through six controlled stages with explicit quality gates at each milestone.

### Critical Institutional Boundary:
**No real student or faculty accounts will be created, and no official email broadcasts will be dispatched, until each prerequisite stage has received explicit sign-off from the Timetable Committee and Campus Administration.**

---

## 2. Institutional Data Segregation & Categorization

To guarantee that simulated test data is never conflated with official academic records:

| Dataset Category | Source File | Status | Authorized Environment |
|---|---|:---:|---|
| **Verified Institutional Baseline** | `amrita_mysuru_testing_dataset/03_infrastructure/rooms.csv` (56 rooms) | **VERIFIED** | **Staging & Production** |
| **Verified Laboratories** | `amrita_mysuru_testing_dataset/03_infrastructure/labs.csv` (14 labs) | **VERIFIED** | **Staging & Production** |
| **Academic Benchmark Inventory** | `campus_room_inventory.csv` (77 spaces) | **BENCHMARK** | Staging / Capacity Planning Only |
| **Synthetic Scaling Dataset** | `amrita_mysuru_testing_dataset/08_synthetic/` (55 rooms) | **SYNTHETIC** | Performance Benchmarking Only (PROHIBITED in Prod) |
| **Local Offline Seed Dataset** | `supabase_sample_data/` (15 rooms) | **SEED** | Development & Offline Fallback Only |

---

## 3. Institutional Data Validation Checklist

Prior to initiating Stage 2 (Admin Testing), the Timetable Committee Chair must verify the following checklist:

```
[ ] 1. Departments Confirmed: Computer Science & Engineering, Electronics, Mechanical, Sciences, Management.
[ ] 2. Academic Programs Confirmed: B.Tech, M.Tech, BCA, MCA, Int. M.Sc.
[ ] 3. Academic Calendar & Term Dates: Autumn 2026-27 start, end, and examination dates.
[ ] 4. Physical Classrooms (56 Spaces): Room numbers (LH-101 to LH-308), seat capacities, projector availability.
[ ] 5. Specialized Laboratories (14 Labs): Computer Lab 1–4, Multimedia Lab, IoT Lab workstation counts.
[ ] 6. Faculty Workload Matrix: Verified maximum contact hours (18h standard) and qualified subject codes.
[ ] 7. Curriculum Subject Catalog: Correct hours per week, theory vs lab classification, core vs elective tags.
[ ] 8. Mandatory Break Slots: Morning Tea Break (10:50–11:00) and Lunch Break (13:00–13:50) locked.
[ ] 9. Saturday Half-Day Policy: 08:50 to 13:00 instruction only; afternoon sessions strictly barred.
[ ] 10. Student Section Strengths: Confirmed enrolled student count $\le$ assigned room capacity.
```

---

## 4. The 6-Stage Controlled Rollout Roadmap

```mermaid
graph TD
    S1["Stage 1: Internal Technical Validation (COMPLETED)"] --> S2["Stage 2: Timetable Committee & Admin Pilot (2 Weeks)"]
    S2 --> S3["Stage 3: HOD Departmental Review Gate (1 Week)"]
    S3 --> S4["Stage 4: Faculty Schedule & Availability Pilot (1 Week)"]
    S4 --> S5["Stage 5: Student Representative Review (3 Days)"]
    S5 --> S6["Stage 6: Campus-Wide Official Term Launch"]
```

### Stage 1: Internal Technical Validation (STATUS: COMPLETED)
- **Scope:** Full test suite execution (60 backend tests, 28-step staging workflow, Next.js build).
- **Outcome:** 100% pass rate achieved; zero hard constraint violations; zero build errors.

### Stage 2: Admin & Timetable Committee Pilot (Duration: 2 Weeks)
- **Target Users:** Timetable Committee Chair, Academic Deans, and Campus Scheduler.
- **Activities:**
  - Ingest verified curriculum and room inventory.
  - Run pilot generation for Semester 1 (CSE, BCA, MCA).
  - Test the Interactive Editor and Auto-Repair solver.
- **Success Criteria:** Zero unresolved scheduling clashes; all section workloads satisfied.

### Stage 3: HOD Departmental Review Gate (Duration: 1 Week)
- **Target Users:** Heads of Department (CSE, ECE, MECH, Mathematics).
- **Activities:**
  - Log in to `/dashboard/hod`.
  - Review department faculty workload allocations (ensuring $\le 18$h/week).
  - Execute formal approval or submit structured rejection feedback.
- **Success Criteria:** Formal approval recorded in `timetable_versions` by all participating HODs.

### Stage 4: Faculty Pilot & Availability Alignment (Duration: 1 Week)
- **Target Users:** Departmental faculty members (Professors, Associate/Assistant Professors).
- **Activities:**
  - Access personal schedules on `/dashboard/faculty`.
  - Verify approved leave schedules and designated unavailable periods.
- **Success Criteria:** 100% confirmation of personal teaching schedules; zero double-booking reports.

### Stage 5: Student Representative Review (Duration: 3 Days)
- **Target Users:** Student Class Representatives (CRs) across sections.
- **Activities:**
  - Review section schedules on `/dashboard/student`.
  - Test PDF timetable download and classroom locator.
- **Success Criteria:** Confirm break protection compliance and zero classroom room overcrowding.

### Stage 6: Campus-Wide Official Launch
- **Activities:**
  - Administrator marks master timetable version as `published`.
  - Official A4 landscape PDFs posted to campus noticeboards and digital signage.
  - Student and faculty dashboards display live active term schedules.

---

## 5. Rollout Governance Sign-Off

The rollout roadmap ensures safety, stakeholder consensus, and zero academic disruption.
