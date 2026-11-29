# ATT 2.0: Institutional Soft Constraints Specification (S1 – S14)
## Amrita Vishwa Vidyapeetham, Mysuru Campus
**Project Path:** `D:\ATT`  
**Phase:** 3 of 7 — Intelligent Timetable Generation Engine  
**Enforcement Level:** Optimization Heuristics (Weighted Penalty Scoring)  

---

### 1. Overview

While Hard Constraints guarantee timetable feasibility, **Soft Constraints** define the pedagogical quality, ergonomics, student comfort, and operational efficiency of the timetable. 

The ATT 2.0 engine implements **14 Soft Constraints (S1–S14)** with configurable institutional weights. The engine calculates an objective penalty sum and maps it into a normalized **0.0 to 100.0% Fitness Score**.

---

### 2. Comprehensive Soft Constraints Matrix

| ID | Constraint Name | Weight | Objective & Evaluation Rule | Pedagogical & Ergonomic Impact |
|---|---|---|---|---|
| **S1** | Faculty Max Consecutive Classes | 15.0 | Penalize when a faculty member is scheduled to teach more than 3 consecutive periods without a rest break or free period. | Prevents faculty burnout and voice fatigue. |
| **S2** | Faculty Daily Workload Balance | 10.0 | Penalize high variance in faculty daily hours (e.g., 6 hours on Monday and 0 hours on Tuesday). Ideal: 2–3 hours/day. | Ensures steady, balanced teaching workload across the week. |
| **S3** | Student Daily Subject Distribution | 15.0 | Spread multi-hour theoretical subjects across multiple distinct days (e.g., 3-hour subject on Mon, Wed, Fri) rather than clumping. | Promotes retention and spaced learning; avoids student cognitive overload. |
| **S4** | Student Idle Time / Gap Minimization | 15.0 | Penalize empty gaps (windows) between classes on a student's daily schedule. Classes should be contiguous. | Avoids students waiting idly between lectures without structured activities. |
| **S5** | Core Theory Morning Slot Preference | 8.0 | Prioritize difficult theoretical subjects (Algorithms, Mathematics, Operating Systems) in morning periods 1–3. | Aligns with peak cognitive alertness and student concentration. |
| **S6** | Laboratory Afternoon Slot Preference | 8.0 | Prioritize practical laboratory sessions in afternoon blocks (Periods 4–5 or 5–6) or dedicated morning lab blocks. | Laboratories are hands-on, practical sessions suited for afternoon work. |
| **S7** | Faculty Slot & Day Preference | 5.0 | Reward assigning sessions during faculty preferred days or periods of the day. | Improves faculty satisfaction, research time, and institutional morale. |
| **S8** | Section Home Room Consistency | 8.0 | Maximize scheduling of a section's theory classes in its designated "home" classroom; penalize classroom hopping. | Eliminates unnecessary movement of large student batches between periods. |
| **S9** | Floor Transition Minimization | 5.0 | Penalize vertical floor jumps between adjacent periods within Block 1 (e.g. Ground Floor to 3rd Floor). | Reduces stair congestion and delays between consecutive lectures. |
| **S10** | Section Daily Workload Uniformity | 10.0 | Distribute weekly section hours uniformly (e.g. 5–6 hours/day rather than 7 hours one day and 2 hours the next). | Maintains consistent student attendance and study habits. |
| **S11** | Weekend/Saturday Workload Minimization | 5.0 | Keep Saturday academic schedules lighter (half-day or fewer periods) where curriculum allows. | Provides students and faculty adequate weekend preparation time. |
| **S12** | Room Capacity Utilization Fit | 6.0 | Penalize allocating large auditoriums/seminar halls (capacity 100+) to small sections (30 students) when 60-seat rooms are free. | Conserves large venues for large classes and optimizes campus footprint. |
| **S13** | Faculty Campus Travel Minimization | 5.0 | Minimize travel distance between facilities for faculty across consecutive periods. | Ensures timely class commencement across Block 1 campus wings. |
| **S14** | Distribution of Difficult Subjects | 5.0 | Avoid placing multiple heavy/difficult core subjects back-to-back on the same afternoon. | Balances daily intellectual demands on students. |

---

### 3. Mathematical Fitness Function

The aggregate soft penalty function is defined as:
$$\text{TotalWeightedPenalty} = \sum_{k=1}^{14} \text{Penalty}(S_k) \times \frac{\text{Weight}(S_k)}{10.0}$$

The normalized fitness score $F \in [0.0, 100.0]$ is calculated as:
$$F = \max\left(0.0, \min\left(100.0, 100.0 - \frac{\text{TotalWeightedPenalty}}{1.5 \times |A|} \times 20.0\right)\right)$$
where $|A|$ is the number of scheduled session assignments.

A schedule with **zero hard violations** and **F > 80.0%** represents an optimal institutional timetable suitable for immediate publication.
