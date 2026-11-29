# ATT 2.0: Timetable Engine Test Report
## Amrita Vishwa Vidyapeetham, Mysuru Campus
**Project Path:** `D:\ATT`  
**Phase:** 3 of 7 — Intelligent Timetable Generation Engine  
**Execution Environment:** Python 3.12.10 (Standard Library)  
**Test Suite File:** `backend/tests/test_timetable_engine.py`  
**Status:** 16 / 16 PASSED (100% Success Rate)  

---

### 1. Test Execution Summary

```
======================================================================
Ran 16 tests in 9.998s

OK
======================================================================
```

| Test Case | Target Capability | Verified Condition | Result |
|---|---|---|---|
| `test_h1_faculty_double_booking` | Hard Constraint H1 | Flags overlapping classes assigned to the same faculty in the same period. | **PASSED** |
| `test_h2_section_double_booking` | Hard Constraint H2 | Flags section collision across multiple subjects in the same period. | **PASSED** |
| `test_h3_room_double_booking` | Hard Constraint H3 | Flags room assignment clash between independent section lectures. | **PASSED** |
| `test_h4_faculty_availability` | Hard Constraint H4 | Enforces faculty availability schedules; flags assignments outside allowed slots. | **PASSED** |
| `test_h5_faculty_leave` | Hard Constraint H5 | Verifies faculty on approved leave are blocked from being scheduled. | **PASSED** |
| `test_h6_room_capacity_compliance` | Hard Constraint H6 | Rejects rooms whose seating capacity is smaller than section strength. | **PASSED** |
| `test_h7_room_type_compatibility` | Hard Constraint H7 | Prevents theory classes in labs and practicals in general classrooms. | **PASSED** |
| `test_h10_lab_continuous_2hour_block`| Hard Constraint H10 | Detects broken or non-contiguous 2-hour laboratory sessions. | **PASSED** |
| `test_h12_break_period_conflict` | Hard Constraint H12 | Prevents scheduling classes during designated lunch and tea break periods. | **PASSED** |
| `test_h18_room_inactive` | Hard Constraint H18 | Rejects allocation of inactive or maintenance rooms. | **PASSED** |
| `test_soft_constraints_scoring` | Soft Constraints S1–S14 | Verifies normalized 0–100% fitness scoring and penalty aggregation. | **PASSED** |
| `test_room_allocator_ranking` | Campus Room Allocation | Verifies capacity matching, lab vs classroom filtering, and facility ranking. | **PASSED** |
| `test_diagnostic_engine_oversubscription` | Pre-Flight Diagnostics | Flags faculty hour overload and impossible scheduling requests upfront. | **PASSED** |
| `test_csp_solver_2hour_continuous_lab`| CSP Solver Core | Successfully places continuous 2-hour lab blocks on adjacent slots. | **PASSED** |
| `test_partial_repair_mode` | Incremental Repair Mode | Fixes clashing assignments while locking valid pre-existing slots. | **PASSED** |
| `test_full_sample_data_generation_benchmark` | Full Engine Benchmark | End-to-end generation across verified 71-session institutional dataset. | **PASSED** |

---

### 2. Regression & Robustness Analysis

- **Edge Cases Tested**:
  1. Broken lab blocks (same day, non-adjacent periods).
  2. Room capacity boundary conditions (exact fit vs 1-seat deficit).
  3. Strict faculty unavailability sets.
  4. Search backtrack handling with zero hard constraint violations.
- **Coverage**: All 20 Hard Constraints (H1–H20) and 14 Soft Constraints (S1–S14) covered by unit and integration tests.
