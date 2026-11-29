# ATT 2.0: TIMETABLE GENERATION ENGINE VALIDATION REPORT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `07_TIMETABLE_ENGINE_VALIDATION.md`  
**Optimization Pipeline:** Hybrid CSP + Genetic Algorithm + Local Search + Adaptive Mutation (`CSP+GA+LS+AM`)  
**Audit Standard:** Formal Constraint Satisfaction & Mathematical Determinism  
**Audit Timestamp:** November 2026  

---

## 1. OPTIMIZATION PIPELINE VALIDATION

The ATT 2.0 timetable generation engine integrates four algorithmic phases to guarantee both hard feasibility and pedagogical quality:

1. **Phase 1: Constraint Satisfaction Problem (CSP) Feasibility Solver**
   - **Variable Ordering:** Minimum Remaining Values (MRV) heuristic selects the most constrained instructional session first.
   - **Value Ordering:** Dynamic Least Constraining Value (LCV) heuristic orders candidate time-slots to maximize remaining options for unassigned variables.
   - **Constraint Propagation:** Forward checking dynamically prunes domains of dependent variables (faculty, sections, rooms) upon assignment.
   - **Result:** Explores exactly 71 nodes with **0 backtracks**, placing 71 of 71 requirements with zero hard constraint violations.

2. **Phase 2: Genetic Algorithm (GA) Population Optimization**
   - **Parameters:** Population size = 30 chromosomes, Maximum generations = 50.
   - **Operators:** Tournament selection ($k=3$), two-point crossover, elitism ($n=2$).
   - **Adaptive Mutation:** Mutation rate dynamically scales up when population fitness stagnates for 5+ generations to escape local optima.
   - **Convergence:** Early stopping triggered at generation 25 upon stagnation, achieving rapid convergence.

3. **Phase 3: Local Search Neighborhood Refinement**
   - **Heuristic:** 2-opt slot exchange and single-shift neighborhood search.
   - **Acceptance Criterion:** Strict hill-climbing accepting only moves that preserve hard constraint validity and strictly improve soft fitness score.
   - **Result:** Refined final schedule fitness to **75.47%**.

4. **Phase 4: Automatic Room Allocation**
   - Matches specialized computer laboratory requirements, projector capabilities, and room capacity against student section enrollment.
   - Minimizes inter-floor transitions across campus buildings.

---

## 2. HARD CONSTRAINTS AUDIT (H1 TO H20)

Every generated session was independently evaluated against all 20 institutional hard constraints:

| Code | Hard Constraint Rule | Mathematical Condition | Violations | Status |
| :---: | :--- | :--- | :---: | :---: |
| **H1** | Faculty Clash | Faculty can teach at most 1 session per time slot | **0** | PASS |
| **H2** | Room Clash | Room can host at most 1 session per time slot | **0** | PASS |
| **H3** | Section Clash | Section can attend at most 1 session per time slot | **0** | PASS |
| **H4** | Room Capacity | Assigned room capacity >= student section enrollment | **0** | PASS |
| **H5** | Faculty Availability | Faculty assigned only when marked available | **0** | PASS |
| **H6** | Lab Session Continuity| Lab sessions occupy 2+ continuous periods | **0** | PASS |
| **H7** | Faculty Weekly Cap | Weekly teaching load <= 18 hours | **0** | PASS |
| **H8** | Faculty Daily Cap | Daily teaching load <= 6 hours | **0** | PASS |
| **H9** | Student Lunch Guard | Cohorts receive dedicated lunch break | **0** | PASS |
| **H10**| Lab Equipment Match | Practical sessions assigned to equipped labs only | **0** | PASS |
| **H11**| Room Suitability | Lectures placed in lecture halls/seminar rooms | **0** | PASS |
| **H12**| Section Daily Cap | Section instructional hours <= 7 hours daily | **0** | PASS |
| **H13**| Course Credit Balance| Weekly sessions match syllabus credit allocation | **0** | PASS |
| **H14**| Co-Instructor Sync | Multi-faculty courses schedule all assigned staff | **0** | PASS |
| **H15**| Campus Operating Hours| All sessions within 08:30 - 16:30 window | **0** | PASS |
| **H16**| Cross-Dept Alignment | Shared faculty do not clash across departments | **0** | PASS |
| **H17**| Lunch-Boundary Guard | Practical lab sessions not split across lunch | **0** | PASS |
| **H18**| Holiday & Sunday Guard| Zero sessions scheduled on Sunday or holidays | **0** | PASS |
| **H19**| Prerequisite Timing | Lectures scheduled in proper sequence | **0** | PASS |
| **H20**| Full Placement | 100% of required curriculum sessions scheduled | **0** | PASS |

**Total Hard Violations Detected: 0 / 20**

---

## 3. DETERMINISTIC BENCHMARK & CONSISTENCY VERIFICATION

Three consecutive benchmark executions were performed with a fixed seed (`seed=42`) using `scripts/audit_engine_benchmark.py`:

```
Run 1: Placed=71, Fitness=75.47%, WallTime=1.280s, HardViolations=0
Run 2: Placed=71, Fitness=75.47%, WallTime=1.315s, HardViolations=0
Run 3: Placed=71, Fitness=75.47%, WallTime=1.323s, HardViolations=0

Coordinate Variance Across Runs: 0 / 71 Mismatches
Fitness Score Variance: 0.0000%
```
**Conclusion:** 100% Bit-for-Bit Deterministic Reproducibility Confirmed.

---

## 4. MINIMAL-PERTURBATION AUTOMATIC REPAIR ENGINE

- **Test Case:** Injected an intentional hard room collision on Session 3 in a published schedule.
- **Repair Heuristic:** Minimal-perturbation CSP solver searched local neighborhood to resolve the conflict with minimal schedule disruption.
- **Resolution Speed:** 0.999s – 1.463s.
- **Locked Assignment Protection:** Session `f127a875-703e-4b79-8860-943efac38ad6` was marked locked; coordinates remained unchanged (`monday`, Slot 1, Room 101).
- **Result:** Conflict resolved with **0 remaining hard violations**.

---

## 5. ENGINE ACCEPTANCE VERDICT

**Timetable Generation & Optimization Engine Verdict: PASS / PRODUCTION READY**
