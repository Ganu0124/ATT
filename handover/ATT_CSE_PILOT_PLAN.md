# ATT 2.0: COMPUTER SCIENCE & ENGINEERING (CSE) PILOT EXECUTION PLAN
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Target Department:** Department of Computer Science & Engineering (CSE)  
**File Location:** `D:\ATT\handover\ATT_CSE_PILOT_PLAN.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  

---

## 1. Pilot Scope & Strategic Objectives

The purpose of the CSE Operational Pilot is to validate the ATT 2.0 platform under live institutional conditions within a single, highly structured academic department prior to university-wide deployment.

### 1.1 Proposed Pilot Scope
- **Department:** Department of Computer Science & Engineering.
- **Academic Programs (3 Degree Programs):**
  1. Bachelor of Computer Applications (BCA)
  2. Master of Computer Applications (MCA)
  3. Bachelor of Technology in Computer Science & Engineering (B.Tech CSE)
- **Active Semesters:** Semesters 1, 3, and 5 (Odd Term 2026-27).
- **Cohort Scale:**
  - 10 Student Sections (approx. 450 enrolled students).
  - 22 Faculty Members (Professors, Associate Professors, Assistant Professors).
  - 15 Instructional Facilities (10 Classrooms, 3 Computer Labs, 2 Seminar Halls).
  - 71 Weekly Instructional Class Sessions.

### 1.2 Non-Scope for Initial Pilot
- Non-CSE academic departments (Commerce, Management, Physical Sciences) will remain on their existing scheduling mechanisms during this phase.
- Cross-departmental shared open electives will be coordinated manually with partner departments.

---

## 2. Stakeholder Roster & Governance Responsibilities

| Role / Title | Institutional Function | Pilot Responsibilities |
| :--- | :--- | :--- |
| **Academic Dean** | Institutional Executive Sponsor | Final operational approval and campus policy alignment. |
| **HOD - Computer Science** | Departmental Operational Lead | Curricular data verification, schedule review, and formal approval. |
| **Timetable Coordinator** | Primary System Operator | Generation parameter configuration, editor adjustments, and conflict checks. |
| **Campus IT Director** | Infrastructure & Security Lead | Server maintenance, SSL domain routing, and Task Scheduler monitoring. |
| **Faculty Representatives** | User Acceptance Reviewers | Individual timetable validation, availability verification, and workload feedback. |
| **Student Class Representatives**| Student Cohort Observers | Verification of class grid legibility and room navigation. |

---

## 3. Four-Week Pilot Schedule

```mermaid
gantt
    title ATT 2.0 CSE Operational Pilot Timeline
    dateFormat  YYYY-MM-DD
    section Week 1: Setup & Training
    Infrastructure Verification & RLS Execution :w1_1, 2026-12-01, 2d
    Academic Data Baseline Sign-off            :w1_2, after w1_1, 2d
    Administrator & Coordinator Training (2h)   :w1_3, after w1_2, 1d
    section Week 2: Generation & Review
    Timetable Generation Run (Seed=42)         :w2_1, 2026-12-08, 1d
    HOD Review & Constraint Evaluation         :w2_2, after w2_1, 2d
    Faculty Feedback & Availability Check       :w2_3, after w2_2, 2d
    section Week 3: Publication & Testing
    Formal Timetable Publication to Portal      :w3_1, 2026-12-15, 1d
    Student Live Access & Notification Delivery :w3_2, after w3_1, 2d
    Live Instructional Class Adherence Tracking :w3_3, after w3_2, 3d
    section Week 4: Evaluation & Sign-off
    Pilot Metrics Collection & KPI Evaluation  :w4_1, 2026-12-22, 2d
    Defect Triage & Resolution                 :w4_2, after w4_1, 2d
    Institutional Rollout Recommendation Report :w4_3, after w4_2, 1d
```

### Detailed Weekly Milestones
- **Week 1 (System Setup, Data Import & Admin Training):**
  - Verify Caddy reverse proxy routing for `att.amrita.edu` and `att-api.amrita.edu`.
  - Execute PostgreSQL RLS least-privilege script in Supabase.
  - Complete 2-hour Administrator Training session.
  - Obtain formal HOD sign-off on course catalog, faculty roster, and classroom seating limits.
- **Week 2 (Generation, HOD Review & Faculty Feedback):**
  - Execute automated timetable generation for 71 sessions.
  - HOD inspects hard constraint compliance (0 violations) and soft score (target >= 70%).
  - Faculty preview personal weekly grids and submit conflict flags or preference notes.
  - Minor manual adjustments performed in `/dashboard/editor` with locked session flags.
- **Week 3 (Controlled Publication & Student Access):**
  - HOD formally publishes schedule (`status = 'published'`).
  - Broadcast notification dispatched to all CSE students.
  - Monitor daily class attendance and room transitions under real-world conditions.
  - Log any classroom equipment or capacity discrepancies.
- **Week 4 (Evaluation, Defect Resolution & Institutional Handover):**
  - Triage reported bugs and user experience observations.
  - Populate the Pilot Evaluation Workbook (`ATT_CSE_PILOT_EVALUATION.xlsx`).
  - Present the Pilot Evaluation Summary to the Academic Dean for full campus launch sign-off.

---

## 4. Academic Data Verification Protocol

Before initiating the generation engine in Week 2, the Timetable Coordinator must verify:
1. **Course Credits:** Verify total weekly hours match syllabus requirements.
2. **Lab Blocks:** Verify all practical lab subjects are configured for 2 continuous hours post-lunch.
3. **Faculty Designations & Caps:** Ensure no assistant professor is assigned > 18 hours.
4. **Room Capacities:** Ensure BCA-1A (45 students) is assigned to a room with >= 50 capacity.
5. **Break Protections:** Ensure 10:50–11:10 (morning break) and 13:00–14:00 (lunch) are marked `is_break = true`.

---

## 5. Pilot Defect Tracking & Feedback Management

### 5.1 Feedback Channels
- **In-App Conflict Reporting:** Faculty and students use the **Report Issue** button directly on any session card.
- **Dedicated Helpdesk Channel:** Internal ticketing system tagged `[ATT-PILOT-CSE]`.

### 5.2 Defect Triage Criteria
- **Severity 1 (Blocker):** Physical classroom collision, teacher assigned to two simultaneous classes, or missing subject requirement.  
  *Action:* Resolve via automated conflict repair within 2 hours.
- **Severity 2 (Pedagogical):** Faculty scheduled for 4 consecutive hours or uneven daily distribution.  
  *Action:* Adjust via interactive editor and re-save draft.
- **Severity 3 (Usability/Cosmetic):** Minor label misalignment or PDF export font sizing.  
  *Action:* Log for routine maintenance release.

---

## 6. Pilot Governance & Sign-Off Condition

**Mandatory Pre-Activation Rule:**  
This pilot plan is a formal proposal. Pilot execution **MUST NOT BE ACTIVATED** until:
1. Supabase database RLS migration and credential rotation are completed.
2. Academic Dean and CSE HOD have signed the Institutional Handover Checklist.
