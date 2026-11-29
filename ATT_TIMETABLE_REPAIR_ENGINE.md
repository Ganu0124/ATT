# ATT 2.0: Timetable Regeneration and Partial Repair Engine
## Amrita Vishwa Vidyapeetham, Mysuru Campus

**Document ID:** `ATT-DOC-P4-007`  
**Phase:** 4 of 7  
**Module:** `backend/app/services/timetable_engine/engine.py`  
**Author:** Senior Systems Architect & Resilience Engineer  

---

### 1. Motivation and Operational Context

In active university operations, timetables are dynamic documents subject to frequent real-world disruptions:
- A faculty member takes emergency medical leave.
- A physical computer laboratory experiences power maintenance.
- A department chair requests that a specific flagship course be locked to Monday Period 1.

Re-running full timetable generation from scratch destroys the entire campus schedule, changing every student's and professor's weekly routine. **Full regeneration causes campus-wide confusion.**

What academic administrators require is **Partial Repair**: fixing only the broken or colliding sessions while strictly preserving all other existing assignments with minimal perturbation.

---

### 2. Timetable Repair Architecture

The `TimetableEngine.repair()` method provides an intelligent, non-destructive repair workflow:

```python
def repair(
    self,
    current_assignments: List[Assignment],
    config: Optional[GenerationConfig] = None,
    rooms: Optional[Any] = None,
    time_slots: Optional[Any] = None,
    faculties: Optional[Any] = None,
    sections: Optional[Any] = None,
    subjects: Optional[Any] = None,
    locked_assignment_ids: Optional[Set[str]] = None,
    broken_assignment_ids: Optional[Set[str]] = None,
    custom_data: Optional[Any] = None,
) -> GenerationResult:
```

---

### 3. Step-by-Step Repair Workflow

```
       [Current Timetable Entries]
                   │
                   ▼
     [Independent Audit Validation]
                   │
     ┌─────────────┴─────────────┐
     ▼                           ▼
[Locked Assignment Check]   [Conflict Detection]
  Is locked set feasible?     Identify H1-H20 violations
  (Self-collision test)       & broken_assignment_ids
     │                           │
     ▼                           ▼
[Lock Valid Assignments]    [Release Broken Assignments]
  Lock days, slots, rooms     Convert to unassigned CSP variables
     │                           │
     └─────────────┬─────────────┘
                   ▼
     [CSP Backtracking Search]
       (Solves ONLY unassigned sessions)
                   │
                   ▼
     [Minimal Perturbation Audit]
       Calculates:
       - sessions_moved
       - rooms_changed
       - affected_sections_count
                   │
                   ▼
       [Repaired Timetable Result]
```

#### Step 1: Locked Set Feasibility Pre-Check
Before attempting repair, the validator verifies that the user-specified locked assignments do not contain mutual collisions (e.g., locking two classes for the same professor at Monday 09:00). If infeasible, the engine immediately halts with a descriptive diagnostic: `"LOCKED ASSIGNMENTS INFEASIBLE"`.

#### Step 2: Invariant Locking
All assignments not flagged as broken or conflicting are marked with `is_locked = True`. Their $(day, time\_slot\_id, room\_id)$ values are locked into the CSP initial state.

#### Step 3: Targeted Re-Solving
Only the released conflicting variables are solved using MRV backtracking search, finding the nearest conflict-free slots without touching locked assignments.

---

### 4. Minimal Perturbation Metrics

The engine measures the ripple effect of the repair using three standardized indicators in `OptimizationMetrics`:

| Perturbation Metric | Description |
|---------------------|-------------|
| `sessions_moved` | Count of sessions whose $(day, slot)$ changed between baseline and repaired timetable. |
| `rooms_changed` | Count of sessions whose physical classroom changed while keeping the same slot. |
| `affected_sections_count` | Number of distinct student sections whose weekly schedules were modified. |
| `repair_perturbation_count` | Total cumulative change count: $\text{sessions\_moved} + \text{rooms\_changed}$. |

---

### 5. Verified Test Evidence

In `backend/tests/test_phase4_advanced.py`:
- `test_partial_repair_preserves_locked_assignments`:
  - Verified assignment `S_1` locked to `(monday, TS_1, R_C1)` remained exactly unchanged after repair.
  - Conflicting assignment `S_2` was successfully moved to a free slot.
  - Reported perturbation metrics: `sessions_moved = 1`, `rooms_changed = 0`, `affected_sections = 1`.
- `test_infeasible_locked_assignments_detected`:
  - Verified that two locked assignments sharing the same professor at the same slot were caught and flagged before solver execution.
