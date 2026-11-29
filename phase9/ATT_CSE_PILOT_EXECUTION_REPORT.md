# ATT 2.0: SUPERVISED CSE PILOT EXECUTION & READINESS REPORT
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Execution Phase:** Phase 9 (CSE Departmental Pilot Gate)  
**Date:** November 2026  
**Auditor:** Academic Operations & Pilot Implementation Lead  

---

## 1. Executive Summary

This report establishes the operational execution framework for the 4-week supervised pilot of ATT 2.0 within the Department of Computer Science & Engineering (CSE) at Amrita Vishwa Vidyapeetham, Mysuru Campus.

The pilot encompasses **3 academic programs, 6 active semesters, 10 student sections, 22 faculty members, 15 campus facilities, and 71 weekly class sessions**.

### Pre-Activation Governance Policy
In strict compliance with institutional authority:
- This document outlines the verified execution plan and readiness posture.
- **The live pilot will NOT be activated** until the Academic Dean and CSE Head of Department formally sign the [Institutional Handover Checklist](file:///D:/ATT/handover/ATT_INSTITUTIONAL_HANDOVER_CHECKLIST.md).

---

## 2. Pilot Scope & Cohort Breakdown

```mermaid
graph LR
    Dept["Department of Computer Science & Engineering"] --> BCA["BCA (Semesters 1, 3, 5)"]
    Dept --> MCA["MCA (Semesters 1, 3)"]
    Dept --> BTech["B.Tech CSE (Semesters 1, 3, 5)"]
    
    BCA --> SecBCA["Sections A & B (~90 Students)"]
    MCA --> SecMCA["Sections A & B (~60 Students)"]
    BTech --> SecBTech["Sections A, B, C (~180 Students)"]
```

- **Total Students Impacted:** ~330 Enrolled Students.
- **Total Faculty Involved:** 22 Instructors (Assistant Professors, Associate Professors, Professors).
- **Facilities Booked:** 10 Standard Lecture Halls, 3 Computer Laboratories (Lab 1, Lab 2, Lab 3), 2 Seminar Halls.
- **Weekly Schedule Density:** 71 Scheduled Instructional Sessions (Theory Lectures, Tutorials, Practical Labs).

---

## 3. Four-Week Operational Timeline

```mermaid
gantt
    title Supervised CSE Pilot Operational Timeline
    dateFormat  YYYY-MM-DD
    section Week 1: Setup & UAT
    Supabase RLS & Credential Rotation        :p1_1, 2026-12-01, 2d
    Master Academic Data Sign-off             :p1_2, after p1_1, 2d
    Human UAT Execution (20 Test Cases)       :p1_3, after p1_2, 2d
    Administrator Training Workshop (2h)      :p1_4, after p1_3, 1d
    section Week 2: Generation & Review
    Automated Timetable Generation (Seed=42)  :p2_1, 2026-12-08, 1d
    HOD Constraint & Workload Review          :p2_2, after p2_1, 2d
    Faculty Preview & Preference Review       :p2_3, after p2_2, 2d
    section Week 3: Controlled Publishing
    HOD Formal Timetable Publication          :p3_1, 2026-12-15, 1d
    Student Live Portal Access & Notifications:p3_2, after p3_1, 2d
    Live Class Attendance & Room Adherence    :p3_3, after p3_2, 3d
    section Week 4: Evaluation & Sign-off
    Pilot Evaluation Scorecard Completion     :p4_1, 2026-12-22, 2d
    Defect Triage & Resolution                :p4_2, after p4_1, 2d
    Dean & HOD Handover Sign-Off              :p4_3, after p4_2, 1d
```

### Detailed Operational Milestones
- **Week 1 (Preparation, Setup & Initial UAT):**
  - Verify Caddy reverse proxy routing.
  - Complete Human UAT on staging (`ATT_UAT_TEST_CASES.xlsx`).
  - Conduct Tier 1 Administrator Training (2 Hours).
  - Obtain formal baseline sign-off on curriculum and room limits from CSE HOD.
- **Week 2 (Algorithmic Generation, HOD Review & Faculty Feedback):**
  - Execute automated timetable generation for 71 sessions.
  - HOD evaluates hard constraint compliance (0 violations) and soft score (target >= 70%).
  - Faculty preview personal weekly grids and submit conflict flags or preference notes.
  - Minor manual adjustments performed in `/dashboard/editor` with locked session flags.
- **Week 3 (Controlled Publication & Classroom Adherence):**
  - HOD formally publishes schedule (`status = 'published'`).
  - Broadcast notification dispatched to all CSE students.
  - Monitor daily class attendance and room transitions under real-world conditions.
  - Log any classroom equipment or capacity discrepancies.
- **Week 4 (Evaluation, Defect Resolution & Institutional Handover):**
  - Triage reported bugs and user experience observations.
  - Populate the Pilot Evaluation Workbook (`ATT_CSE_PILOT_EVALUATION.xlsx`).
  - Present the Pilot Evaluation Summary to the Academic Dean for full campus launch sign-off.

---

## 4. Operational Readiness Status

```
┌────────────────────────────────────────────────────────────────────────┐
│                   CSE PILOT READINESS EVALUATION                       │
├────────────────────────────────────────────────────────────────────────┤
│  Algorithmic Solver:     READY (71/71 placed, 0 hard violations)       │
│  Conflict Repair:        READY (7/7 scenarios resolved in 1.84s)       │
│  Frontend Presentation:  READY (33 routes, mobile responsive)          │
│  User Documentation:     READY (Admin, HOD, Faculty, Student guides)   │
│  Human UAT Suite:        STAGED (20 test cases initialized to PENDING) │
│  Institutional Approval: PENDING (Awaiting Dean & HOD Signatures)      │
└────────────────────────────────────────────────────────────────────────┘
```
