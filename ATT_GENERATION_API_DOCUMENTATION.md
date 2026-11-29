# ATT 2.0: Timetable Generation API Documentation
## Amrita Vishwa Vidyapeetham, Mysuru Campus
**Project Path:** `D:\ATT`  
**Phase:** 3 of 7 — Intelligent Timetable Generation Engine  
**Module:** `backend/app/api/v1/timetable.py`  

---

### 1. Overview

The ATT 2.0 Timetable API provides RESTful endpoints for autonomous timetable generation, independent validation, partial conflict repair, version history, drag-and-drop manual moves, and publication.

---

### 2. API Endpoints Reference

#### 1. Generate Timetable
- **Endpoint**: `POST /api/v1/timetable/generate`
- **Auth**: Required (`role = admin`)
- **Request Body**:
```json
{
  "academic_year": "2026-27",
  "semester": 1,
  "department_id": "optional-dept-uuid",
  "course_name": "B.Tech Computer Science & Engineering",
  "section_ids": ["sec-uuid-1", "sec-uuid-2"],
  "label": "Autumn 2026 CS Draft",
  "population_size": 50,
  "generations": 150,
  "max_continuous_faculty_classes": 3,
  "enable_ga_optimization": true,
  "timeout_seconds": 45.0
}
```
- **Response (200 OK)**:
```json
{
  "success": true,
  "version_id": "e8d7a12b-3c4d-5e6f-7a8b-9c0d1e2f3a4b",
  "fitness_score": 89.25,
  "total_slots": 71,
  "nodes_explored": 71,
  "backtracks": 0,
  "execution_time_seconds": 8.45,
  "message": "Successfully generated timetable with 71/71 slots placed, 0 hard conflicts, fitness: 89.25%",
  "diagnostics": [],
  "validation": {
    "is_valid": true,
    "total_assignments": 71,
    "placed_assignments": 71,
    "hard_violation_count": 0,
    "soft_violation_count": 1,
    "fitness_score": 89.25,
    "violations": []
  }
}
```

---

#### 2. Validate Timetable
- **Endpoint**: `POST /api/v1/timetable/validate`
- **Auth**: Authenticated user
- **Request Body**: Accepts either `version_id` or an explicit list of `entries`:
```json
{
  "version_id": "e8d7a12b-3c4d-5e6f-7a8b-9c0d1e2f3a4b"
}
```
- **Response (200 OK)**: Complete `ValidationReport` detailing validity, hard violation count, soft score, and structured violation objects.

---

#### 3. Get Version Entries (Enriched)
- **Endpoint**: `GET /api/v1/timetable/versions/{version_id}/entries`
- **Auth**: Authenticated user
- **Query Parameters**: `section_id`, `faculty_id`, `room_id`, `day`
- **Response**: List of timetable entry objects enriched with `room_code`, `room_name`, `subject_code`, `subject_name`, `faculty_name`, and `section_name`.

---

#### 4. Move Entry (Manual Drag-and-Drop)
- **Endpoint**: `PATCH /api/v1/timetable/entries/{entry_id}/move`
- **Auth**: Required (`role = admin`)
- **Request Body**:
```json
{
  "day": "tuesday",
  "time_slot_id": "ts-uuid-4",
  "room_id": "room-uuid-101"
}
```

---

#### 5. Publish Timetable Version
- **Endpoint**: `PATCH /api/v1/timetable/versions/{version_id}/publish`
- **Auth**: Required (`role = admin`)
- **Action**: Updates version status from `draft` to `published`.
