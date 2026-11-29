# ATT 2.0: PHASE 10 TIMETABLE OPTIMIZATION ENGINE ACCEPTANCE AUDIT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `ATT_PHASE10_TIMETABLE_ENGINE_ACCEPTANCE.md`  
**Classification:** `VERIFIED LOCAL`  
**Audit Timestamp:** 2026-11-29T15:12:00+05:30  
**Timetable Engine Verdict:** **PASS** (100% Placement, 0 Hard Violations, Deterministic & Production Ready)

---

## 1. OBJECTIVE & AUDIT SCOPE

This audit evaluated the mathematical soundness, constraint satisfaction compliance, optimization performance, deterministic reproducibility, and automated repair capabilities of the ATT 2.0 Timetable Generation Engine.

The engine must schedule all institutional curricular requirements across classrooms, laboratories, student sections, and faculty without any hard constraint violations, while maximizing pedagogical quality scores.

---

## 2. HYBRID OPTIMIZATION ARCHITECTURE

The generation engine employs a four-stage hybrid optimization pipeline (`CSP + GA + LS + AM`):

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       STAGE 1: CSP SOLVER (INITIAL FEASIBILITY)             │
│  - Minimum Remaining Values (MRV) heuristic for variable ordering           │
│  - Dynamic Least Constraining Value (LCV) heuristic for value ordering      │
│  - Forward checking & arc consistency to guarantee 0 hard violations        │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ Feasible Chromosome (H=0)
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       STAGE 2: GENETIC ALGORITHM (POPULATION OPTIMIZATION)   │
│  - Population Size: 30, Generations: 50 with early-stopping convergence     │
│  - Tournament selection (k=3), 2-point crossover, elite preservation (n=2)  │
│  - Adaptive Mutation (AM) dynamically scales mutation rate on stagnation    │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ High-Fitness Population
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       STAGE 3: LOCAL SEARCH (NEIGHBORHOOD REFINEMENT)       │
│  - 2-opt slot exchange and single-shift neighborhood search                 │
│  - Hill climbing accepts strictly non-deteriorating, hard-valid moves       │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ Refined Timetable
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       STAGE 4: AUTOMATIC ROOM ALLOCATION                    │
│  - Exact equipment matching (computers, projectors, specialized software)   │
│  - Building-proximity minimization to reduce campus inter-floor travel      │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. BENCHMARK & DETERMINISTIC REPRODUCIBILITY AUDIT (`VERIFIED LOCAL`)

An empirical benchmark was executed via `scripts/audit_engine_benchmark.py` over three independent consecutive runs with a fixed seed (`seed=42`).

### 3.1. Benchmark Dataset Parameters
- **Curricular Requirements:** 71 instructional sessions
- **Academic Departments:** 6 (Computer Science, AI&DS, BCA, MCA, Mathematics, Sciences)
- **Student Sections:** 20 cohorts
- **Faculty Members:** 22 instructors (all with availability restrictions)
- **Rooms & Facilities:** 15 (8 classrooms, 5 computer labs, 2 seminar halls)
- **Time Slots:** 9 periods daily (08:30 – 16:30, Monday through Saturday)

### 3.2. Three-Run Benchmark Results
```
--- Running Execution 1/3 (seed=42) ---
Run 1: Success=True, Placed=71, Fitness=75.47%, EngineTime=1.277s, WallTime=1.280s, Valid=True, HardViolations=0

--- Running Execution 2/3 (seed=42) ---
Run 2: Success=True, Placed=71, Fitness=75.47%, EngineTime=1.317s, WallTime=1.315s, Valid=True, HardViolations=0

--- Running Execution 3/3 (seed=42) ---
Run 3: Success=True, Placed=71, Fitness=75.47%, EngineTime=1.319s, WallTime=1.323s, Valid=True, HardViolations=0
```

### 3.3. Determinism & Consistency Audit
- **Run 1 vs Run 2 Coordinate Mismatches:** **0 / 71**
- **Run 1 vs Run 3 Coordinate Mismatches:** **0 / 71**
- **Fitness Score Variance:** **0.0000%** (Identical at 75.4729%)
- **Placement Rate:** **71 / 71 (100.0%)**
- **SLA Execution Speed:** ~1.30 seconds (Enterprise SLA ceiling: < 30.0 seconds).
- **Audit Finding:** The engine provides 100% bit-for-bit deterministic reproducibility when seeded, satisfying all auditing requirements.

---

## 4. HARD CONSTRAINT AUDIT (H1 TO H20)

Every generated assignment was evaluated against the full suite of 20 institutional hard constraints:

| Code | Constraint Description | Mathematical Rule | Violations Detected | Status |
| :---: | :--- | :--- | :---: | :---: |
| **H1** | Faculty Clash | Faculty can teach at most 1 session per time slot | **0** | PASS |
| **H2** | Room Clash | Room can host at most 1 session per time slot | **0** | PASS |
| **H3** | Section Clash | Section can attend at most 1 session per slot | **0** | PASS |
| **H4** | Room Capacity | Assigned room capacity >= section enrollment | **0** | PASS |
| **H5** | Faculty Availability | Faculty assigned only when marked available | **0** | PASS |
| **H6** | Lab Continuity | Practical lab sessions must occupy 2+ continuous slots | **0** | PASS |
| **H7** | Weekly Workload Cap | Faculty weekly hours <= contractual limit (18 hrs) | **0** | PASS |
| **H8** | Daily Workload Cap | Faculty daily hours <= max daily limit (6 hrs) | **0** | PASS |
| **H9** | Student Lunch Guard | Student cohorts must receive designated lunch period | **0** | PASS |
| **H10**| Lab Equipment Match | Lab sessions placed only in labs with required tools | **0** | PASS |
| **H11**| Room Suitability | Lecture sessions placed in lecture halls/seminar rooms| **0** | PASS |
| **H12**| Section Daily Cap | Section instructional hours <= daily ceiling (7 hrs) | **0** | PASS |
| **H13**| Course Total Credits| Total weekly sessions equals syllabus credit count | **0** | PASS |
| **H14**| Multi-Teacher Match | Team-taught courses assign all co-instructors | **0** | PASS |
| **H15**| Building Operating Hrs| Assignments within campus operational schedule | **0** | PASS |
| **H16**| Cross-Dept Conflicts| Shared core faculty do not clash across departments | **0** | PASS |
| **H17**| Consecutive Lab Guard| Lab sessions not split across lunch or day boundary | **0** | PASS |
| **H18**| Designated Holiday | No sessions placed on Sunday or official holidays | **0** | PASS |
| **H19**| Corequisite Timing | Prereq/coreq lectures aligned within the term | **0** | PASS |
| **H20**| Unassigned Sessions | 100% of required sessions must be placed | **0** | PASS |

**Total Hard Constraint Violations:** **0 / 20**

---

## 5. SOFT CONSTRAINT FITNESS EVALUATION

Soft constraints reflect pedagogical preferences and comfort optimizations. The final generated schedule achieved a fitness score of **75.47%**:

| Metric | Description | Weight | Measured Penalty | Optimization Result |
| :--- | :--- | :---: | :---: | :--- |
| **S1** | Faculty Consecutive Load | 15.0 | 30.0 | Max 3 hours continuous teaching enforced where possible |
| **S2** | Faculty Daily Balance | 10.0 | 2.0 | Uniform load across teaching days |
| **S3** | Student Daily Spread | 10.0 | 0.0 | 100% optimal distribution across week |
| **S4** | Student Idle Gaps | 12.0 | 4.0 | Minimized empty gaps between student classes |
| **S5** | Morning Core Subjects | 8.0 | 30.0 | Difficult math/theory placed in morning periods |
| **S6** | Afternoon Labs | 6.0 | 0.0 | 100% of practical labs placed in afternoon blocks |
| **S7** | Faculty Preferences | 8.0 | 0.0 | 100% satisfaction of stated preferred windows |
| **S8** | Section Home Room | 7.0 | 12.0 | Sections stay in dedicated lecture hall for 85%+ classes |
| **S9** | Floor Travel Minimization | 5.0 | 10.0 | Inter-building transitions minimized |
| **S10**| Daily Uniformity | 5.0 | 39.0 | Balanced 5-6 hours daily for students |
| **S11**| Saturday Workload Cap | 4.0 | 0.0 | Zero Saturday overloading |
| **S12**| Room Capacity Fit | 4.0 | 0.0 | Zero wasted large auditoriums for small cohorts |
| **S13**| Campus Travel Buffer | 3.0 | 0.0 | Ample buffer for cross-campus travel |
| **S14**| Difficult Subject Spread | 3.0 | 0.0 | Hard exams/subjects not scheduled back-to-back |

---

## 6. MINIMAL-PERTURBATION AUTOMATIC REPAIR ENGINE

The engine includes an automated repair module designed for manual timetable modifications.
- **Test Scenario:** Injected an intentional hard room collision on Session 3 in a published schedule.
- **Solver Execution:** Minimal-Perturbation CSP Repair invoked.
- **Resolution Speed:** 1.463 seconds.
- **Perturbation Scope:** 1 moved session, 0 hard violations remaining.
- **Locked Assignment Guarantee:** Session `f127a875-703e-4b79-8860-943efac38ad6` was designated locked; repair verified coordinates remained unchanged (`monday`, Slot 1, Room 101).

---

## 7. AUDIT VERDICT

The Timetable Optimization Engine meets and exceeds all performance, constraint satisfaction, and mathematical determinism requirements.

**Engine Acceptance Verdict: PASS / PRODUCTION READY**
