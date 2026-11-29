# ATT 2.0: Institutional Hard Constraints Specification (H1 – H20)
## Amrita Vishwa Vidyapeetham, Mysuru Campus
**Project Path:** `D:\ATT`  
**Phase:** 3 of 7 — Intelligent Timetable Generation Engine  
**Enforcement Level:** Mandatory (Zero-Tolerance)  

---

### 1. Overview

In academic timetable scheduling, **Hard Constraints** represent strict physical, institutional, and contractual requirements that must be satisfied completely. Any schedule containing even a single hard constraint violation is considered invalid and cannot be published.

The ATT 2.0 engine formalizes, enforces, and audits **20 distinct institutional Hard Constraints (H1–H20)**.

---

### 2. Comprehensive Hard Constraints Matrix

| ID | Constraint Name | Violation Code | Formal Mathematical Definition | Real Campus Application |
|---|---|---|---|---|
| **H1** | No Faculty Double Booking | `H1_FACULTY_DOUBLE_BOOKING` | $\forall f \in F, \forall d \in D, \forall t \in T: \sum_{a \in A_{f,d,t}} 1 \le 1$ | A faculty member cannot teach in two classrooms at the same time period. |
| **H2** | No Section Double Booking | `H2_SECTION_DOUBLE_BOOKING` | $\forall s \in S, \forall d \in D, \forall t \in T: \sum_{a \in A_{s,d,t}^{non-elective}} 1 \le 1$ | A section cannot attend two classes simultaneously (except parallel electives). |
| **H3** | No Room Double Booking | `H3_ROOM_DOUBLE_BOOKING` | $\forall r \in R, \forall d \in D, \forall t \in T: \sum_{a \in A_{r,d,t}} 1 \le 1$ | A physical room or lab cannot host multiple sessions in the same period. |
| **H4** | Faculty Availability | `H4_FACULTY_UNAVAILABLE` | $a \in A_{f,d,t} \implies t \in \text{Avail}(f, d)$ | Faculty can only be scheduled during their designated active availability slots. |
| **H5** | Faculty Leave Enforcement | `H5_FACULTY_ON_LEAVE` | $a \in A_{f,d,t} \implies (d, t) \notin \text{Leaves}(f)$ | Faculty on approved institutional leave cannot be assigned teaching sessions. |
| **H6** | Room Capacity Compliance | `H6_ROOM_CAPACITY_EXCEEDED` | $\forall a \in A: \text{Capacity}(a.room) \ge \text{Strength}(a.section)$ | Classrooms assigned must have sufficient seating for the enrolled section strength. |
| **H7** | Room Type Compatibility | `H7_INVALID_ROOM_TYPE` | $a.is\_lab \implies a.room.type = \text{'laboratory'}$ | Theory classes must be in classrooms/seminar halls; practicals in laboratories. |
| **H8** | Lab Equipment & Facility Match | `H8_LAB_FACILITY_MISMATCH` | $subj.req\_facility \in a.room.facilities$ | Computer science labs must have PCs; media subjects require multimedia suites. |
| **H9** | Subject Weekly Hours Fulfilment | `H9_SUBJECT_HOURS_MISMATCH` | $\sum_{d,t} a_{subj, sec} = \text{CurriculumHours}(subj)$ | Every subject must be scheduled for exactly its prescribed weekly credits/hours. |
| **H10** | Laboratory 2-Hour Continuous Block | `H10_LAB_CONTINUITY_VIOLATION` | $a_{lab, 1}.day = a_{lab, 2}.day \land a_{lab, 2}.t = a_{lab, 1}.t + 1 \land a_{lab, 1}.r = a_{lab, 2}.r$ | Laboratory practicals must be scheduled in 2 contiguous periods without interruption. |
| **H11** | College Working Hours Compliance | `H11_WORKING_HOURS_VIOLATION` | $a.t \in T_{active} \land a.day \in D_{working}$ | Sessions must fall within official college operating hours (09:00 to 16:00). |
| **H12** | Break Period Protection | `H12_BREAK_PERIOD_CONFLICT` | $\forall a \in A: a.slot.is\_break = \text{False}$ | No academic sessions can be scheduled during designated tea or lunch intervals. |
| **H13** | Faculty Max Weekly Workload | `H13_WORKLOAD_EXCEEDED` | $\forall f \in F: \sum_{d,t} a_{f} \le \text{MaxHours}(f)$ | Faculty total teaching hours cannot exceed institutional workload limits (e.g. 18 hrs). |
| **H14** | Valid Subject Assignment | `H14_INVALID_ASSIGNMENT` | $(subj, f, s) \in \text{ApprovedAssignments}$ | Sessions can only be scheduled for verified, active curriculum assignments. |
| **H15** | Elective Group Parallel Scheduling | `H15_ELECTIVE_CONFLICT` | $e_1, e_2 \in E_{grp} \implies e_1.day = e_2.day \land e_1.t = e_2.t$ | Electives within the same elective group must run simultaneously in parallel rooms. |
| **H16** | Valid Day & Time Slot Bounds | `H16_INVALID_TIME_SLOT` | $a.day \in \{\text{Mon}\dots\text{Sat}\} \land a.t \in \{1\dots 8\}$ | Days and slots must exist in the active academic calendar. |
| **H17** | No Duplicate Subject Sessions in Slot | `H17_DUPLICATE_SESSION` | $|\{a \in A_{s, subj, d, t}\}| \le 1$ | The same subject cannot be scheduled multiple times for a section in one slot. |
| **H18** | Room Maintenance & Inactive Room Protection | `H18_ROOM_INACTIVE` | $\forall a \in A: a.room.is\_active = \text{True}$ | Inactive rooms or spaces under renovation/maintenance cannot be allocated. |
| **H19** | Departmental Room Preference / Restriction | `H19_DEPT_RESTRICTION_VIOLATION` | $r.dept\_id = s.dept\_id \lor r.is\_shared$ | Department-exclusive laboratories cannot be co-opted by unrelated departments. |
| **H20** | Institutional Calendar & Holiday Restrictions | `H20_CALENDAR_RESTRICTION` | $a.date \notin \text{Holidays}$ | Academic sessions cannot be assigned to institutional blackout dates or holidays. |

---

### 3. Implementation Details

In `backend/app/services/timetable_engine/hard_constraints.py`:
- Fast incremental checks (`_is_consistent`) execute in $\mathcal{O}(1)$ time using hash sets during CSP search.
- The independent audit function `check_all(assignments)` performs an $\mathcal{O}(N)$ scan over all assignments and outputs structured `ConstraintViolation` records detailing the violation code, message, entity type, entity ID, day, time slot, and conflicting assignment IDs.
