# ATT 2.0: Phase 4 API Documentation
## Amrita Vishwa Vidyapeetham, Mysuru Campus

**Document ID:** `ATT-DOC-P4-009`  
**Phase:** 4 of 7  
**Module:** `backend/app/api/v1/timetable.py`  
**Author:** Senior Backend & API Architect  

---

### 1. Executive Summary

Phase 4 expands the Timetable API with:
1. Implementation of the missing **`/timetable/repair`** endpoint (resolving Phase 3 Audit Defect A).
2. Advanced configuration parameters in **`/timetable/generate`** (Dynamic LCV, Adaptive Mutation, Local Search iterations, and room tier filtering).
3. Rich telemetry payloads returning `pipeline` and complete `OptimizationMetrics` objects.
4. Role-based security enforcement using existing `require_admin` and `get_current_user` dependencies.

---

### 2. API Endpoints Reference

#### 2.1 Generate Timetable (`POST /api/v1/timetable/generate`)
Generates a complete institutional timetable using the configurable hybrid pipeline.

- **Authentication:** Admin only (`require_admin`).
- **Request Body (`GenerateRequest`):**

```json
{
  "academic_year": "2026-27",
  "semester": 1,
  "department_id": null,
  "population_size": 50,
  "generations": 150,
  "enable_ga_optimization": true,
  "enable_dynamic_lcv": true,
  "enable_adaptive_mutation": true,
  "enable_local_search": true,
  "local_search_iterations": 100,
  "early_stopping_patience": 20,
  "filter_room_tier": "VERIFIED",
  "seed": 42,
  "timeout_seconds": 45.0
}
```

- **Response (`200 OK`):**

```json
{
  "success": true,
  "version_id": "a3f5b721-1234-4567-89ab-cdef01234567",
  "fitness_score": 75.47,
  "pipeline": "CSP+GA+LS+AM",
  "metrics": {
    "hard_violations_count": 0,
    "soft_fitness_score": 75.47,
    "room_utilization_percent": 11.27,
    "faculty_workload_variance": 3.076,
    "section_gap_score": 2,
    "faculty_gap_score": 2,
    "execution_time_seconds": 1.327,
    "population_diversity": 0.7643
  },
  "total_slots": 71,
  "nodes_explored": 71,
  "backtracks": 0,
  "execution_time_seconds": 1.327,
  "message": "Full generation complete via CSP+GA+LS+AM: 71 sessions placed (100.0% scheduled) with zero hard violations.",
  "diagnostics": [],
  "validation": {
    "is_valid": true,
    "hard_violations_count": 0,
    "fitness_score": 75.47
  }
}
```

---

#### 2.2 Partial Repair Timetable (`POST /api/v1/timetable/repair`)
Re-solves conflicted sessions in an existing timetable while preserving user-locked sessions.

- **Authentication:** Admin only (`require_admin`).
- **Request Body (`RepairRequest`):**

```json
{
  "version_id": "a3f5b721-1234-4567-89ab-cdef01234567",
  "locked_assignment_ids": [
    "entry_id_101",
    "entry_id_102"
  ],
  "broken_assignment_ids": [
    "entry_id_105"
  ],
  "enable_local_search": true,
  "timeout_seconds": 30.0
}
```

- **Response (`200 OK`):**

```json
{
  "success": true,
  "version_id": "a3f5b721-1234-4567-89ab-cdef01234567",
  "fitness_score": 75.47,
  "pipeline": "REPAIR",
  "metrics": {
    "hard_violations_count": 0,
    "soft_fitness_score": 75.47,
    "repair_perturbation_count": 1,
    "sessions_moved": 1,
    "rooms_changed": 0,
    "affected_sections_count": 1
  },
  "message": "Partial repair successful: 1 conflicting sessions repaired while preserving 70 locked sessions.",
  "diagnostics": [],
  "validation": {
    "is_valid": true,
    "hard_violations_count": 0
  }
}
```

---

#### 2.3 Independent Validation Audit (`POST /api/v1/timetable/validate`)
Audits any proposed timetable entries against H1–H20 and S1–S14 rules without mutating the database.

- **Authentication:** Authenticated user (`get_current_user`).
- **Request Body:** Accepts either `version_id` or explicit `entries` list.
- **Response:** Complete `ValidationReport` with severity, rule codes, and explanations.
