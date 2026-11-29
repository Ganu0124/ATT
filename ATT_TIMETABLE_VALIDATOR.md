# ATT 2.0: Independent Timetable Validator
## Amrita Vishwa Vidyapeetham, Mysuru Campus
**Project Path:** `D:\ATT`  
**Phase:** 3 of 7 — Intelligent Timetable Generation Engine  
**Module:** `backend/app/services/timetable_engine/validator.py`  

---

### 1. Need for an Independent Validator

In production scheduling systems, relying solely on solver-reported satisfaction is an anti-pattern:
- Heuristic engines may hide constraint relaxation or soft workarounds.
- User drag-and-drop manual adjustments on the frontend timetable grid can introduce subtle room or faculty collisions.
- Administrative schedule imports need independent certification before publishing.

The **TimetableValidator** operates as an independent audit authority. It inspects raw timetable entries without any knowledge of or reliance on internal solver state.

---

### 2. Validation Architecture

```mermaid
flowchart TD
    A[Schedule Input: Raw Assignments / Entries] --> B[TimetableValidator]
    B --> C[HardConstraintChecker]
    B --> D[SoftConstraintEvaluator]
    
    subgraph Hard Audit H1-H20
        C --> C1[Faculty Double Booking Scan]
        C --> C2[Section Double Booking Scan]
        C --> C3[Room Double Booking Scan]
        C --> C4[Faculty Availability & Leaves Scan]
        C --> C5[Room Capacity & Type Compatibility Scan]
        C --> C6[2-Hour Continuous Lab Alignment Scan]
        C --> C7[Break Period Protection Scan]
    end

    subgraph Soft Optimization Audit S1-S14
        D --> D1[Faculty Consecutive Hours]
        D --> D2[Student Idle Gaps]
        D --> D3[Home Room Consistency]
        D --> D4[Block 1 Floor Transitions]
        D --> D5[Normalized 0-100 Score]
    end

    C1 & C2 & C3 & C4 & C5 & C6 & C7 --> E[ValidationReport]
    D1 & D2 & D3 & D4 & D5 --> E
```

---

### 3. API Contract: ValidationReport

The output of `TimetableValidator.validate()` conforms to the following schema:

```json
{
  "is_valid": true,
  "total_assignments": 71,
  "placed_assignments": 71,
  "hard_violation_count": 0,
  "soft_violation_count": 2,
  "fitness_score": 88.45,
  "violations": [
    {
      "code": "S1_FACULTY_CONSECUTIVE",
      "severity": "SOFT",
      "message": "Faculty teaches 4 consecutive hours on monday",
      "entity_type": "faculty",
      "entity_id": "f_102",
      "day": "monday",
      "time_slot_id": "ts_4",
      "details": {}
    }
  ],
  "penalty_breakdown": {
    "S1_FACULTY_CONSECUTIVE": 2.0,
    "S4_STUDENT_IDLE_GAPS": 0.0,
    "S8_SECTION_HOME_ROOM": 1.5,
    "S9_FLOOR_TRANSITIONS": 1.0
  }
}
```

---

### 4. Integration with Frontend Drag-and-Drop

When an academic admin manually drags a class card on the timetable grid:
1. The frontend invokes `POST /timetable/validate` with the proposed modified entry array.
2. The validator returns `is_valid: boolean` and any identified clashes in $< 50$ milliseconds.
3. If valid, the drop is committed; if invalid, an alert dialog displays the exact reason (e.g. *"Dr. Anand is already scheduled in Room 102 during Period 3"*).
