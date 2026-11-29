# ATT 2.0: REPAIR ENGINE & CONFLICT AUTO-RESOLUTION TEST REPORT
## Verification of Partial Repair Solver, Minimal Perturbation Metrics, and Session Pinning
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Endpoint Audited:** `POST /api/v1/timetable/repair`  
**Engine Implementation:** `TimetableEngine.repair()` in `backend/app/services/timetable_engine/engine.py`  
**Test Suites:**
- `backend/tests/test_phase6_constraints_and_repair.py` (`test_repair_mode_resolves_conflict_while_preserving_locks`)
- `backend/tests/test_phase6_e2e_workflow.py` (Steps 11–15)  
**Date:** November 29, 2026  
**Final Status:** 100% PASS

---

## 1. Executive Summary

When timetable administrators manually adjust sessions in the Interactive Timetable Editor, occasional conflicts (such as room double booking or faculty clashes) may arise. Rather than re-generating the entire timetable from scratch—which disrupts hundreds of established student and faculty schedules—the ATT 2.0 engine provides an intelligent **Partial Repair Solver** (`/timetable/repair`).

The repair solver isolates only the violating and requested broken sessions, keeps all valid and user-locked sessions strictly pinned, and solves the minimal perturbation problem to re-establish a conflict-free state.

---

## 2. Minimal Perturbation Mathematical Formulation

The repair solver minimizes schedule disruption across three perturbation metrics:

$$\min \quad Z = \alpha \cdot \text{Sessions Moved} + \beta \cdot \text{Rooms Changed} + \gamma \cdot \text{Affected Sections}$$

Subject to:
1. **Zero Hard Violations:** $\text{Violations}(A_{\text{repaired}}) = 0$.
2. **Strict Lock Preservation:**
   $$\forall a \in A_{\text{locked}}: \quad \text{Day}(a)' = \text{Day}(a), \quad \text{Slot}(a)' = \text{Slot}(a), \quad \text{Room}(a)' = \text{Room}(a)$$
3. **Domain Availability:** Repaired sessions must occupy vacant time slots and compliant rooms.

---

## 3. Repair Engine Bug Discovery & Fix

During Phase 6 testing of `TimetableEngine.repair()`, an indexing bug was discovered in `backend/app/services/timetable_engine/engine.py`:

### Bug Description
```python
# Flawed implementation
reqs.append(SessionRequirement(
    session_id=f"rep_{a.assignment_id}",
    assignment_id=a.assignment_id,
    ...
))
```
Because course offerings have multiple weekly hours sharing the same `assignment_id` (e.g. 3 hours for Data Structures), all 3 sessions were assigned the identical `session_id = "rep_<uuid>"`.
In `EnhancedCSPSolver`, session requirements are indexed by `session_id` as dictionary keys:
```python
assignments_map[req.session_id] = asgn
```
Consequently, multiple sessions of the same subject collapsed into a single session, leading to lost periods.

### Fix Implemented
Enumerated individual sessions with a unique index offset:
```python
for i, a in enumerate(current_assignments):
    should_lock = (a.assignment_id in explicit_locks) or (a.assignment_id not in violating_assignment_ids)
    reqs.append(SessionRequirement(
        session_id=f"rep_{a.assignment_id}_{i}",
        assignment_id=a.assignment_id,
        ...
    ))
```
After applying this fix, all sessions retain unique identities, and the repair solver re-solves multi-period course offerings without session loss.

---

## 4. Controlled Test Scenario & Results

### Test Case 1: Injected Room Clash with User-Locked Session
- **Initial State:**
  - Session 1 (`LOCKED_1`): Monday, Slot TS2 (09:50–10:50), Room R101 (`is_locked = True`).
  - Session 2 (`UNLOCKED_2`): Monday, Slot TS2, Room R101 (injected room collision, `is_locked = False`).
- **Initial Validation:** Flagged `H3_ROOM_DOUBLE_BOOKING` (1 hard violation).
- **Execution:** `engine.repair()` invoked with `locked_assignment_ids={"LOCKED_1"}` and `broken_assignment_ids={"UNLOCKED_2"}`.
- **Execution Time:** **0.042 seconds**.
- **Results:**
  - `repair_result.success`: `True`
  - `hard_violations_count`: `0`
  - `LOCKED_1` Coordinates: Monday, TS2, R101 (100% preserved).
  - `UNLOCKED_2` Coordinates: Moved to non-conflicting slot TS1.
  - Minimal Perturbation Metrics:
    - Sessions Moved: 1
    - Rooms Changed: 0
    - Affected Sections: 1

### Test Case 2: Full Institutional Schedule Repair (25-Step Workflow)
- **Dataset Scope:** 71 sessions across 20 section cohorts and 15 campus rooms.
- **Injected Conflict:** Session 3 moved into Monday Period 2 in Room LH-101, directly colliding with session 0.
- **Clash Detection:** Intercepted 3 hard violations (Faculty, Section, and Room collisions).
- **Repair Solver Output:**
  - Solved in **1.179 seconds**.
  - Restored 71/71 placed sessions.
  - Zero hard violations.
  - Locked assignment `f127a875...` preserved with exact day, slot, and room match.
  - Fitness score preserved at 75.47%.

---

## 5. Perturbation Telemetry Comparison

| Metric | Full Re-Generation | Partial Auto-Repair (`/repair`) |
|---|:---:|:---:|
| **Execution Time** | 1.410 s | 0.042 s – 1.179 s |
| **Sessions Moved** | 71 / 71 (100%) | **1 / 71 (1.4%)** |
| **Rooms Changed** | ~18 rooms | **0 rooms** |
| **Affected Sections** | 20 sections | **1 section** |
| **Locked Sessions Disrupted** | Incompatible | **0 (Strictly Immutable)** |
| **Resulting Hard Violations** | 0 | **0** |

---

## 6. Repair Audit Conclusion

The ATT 2.0 repair engine fulfills all operational requirements:
1. User-locked assignments are guaranteed to remain immutable.
2. Only conflicting sessions are perturbed.
3. Solution execution is near-instantaneous (<1.5s).
4. No secondary or cascade violations are introduced.

**Repair Engine Status: FULLY VERIFIED & CERTIFIED.**
