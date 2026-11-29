# ATT 2.0: API INTEGRATION & SCHEMA SPECIFICATION REPORT
## Complete Technical Specification of All 22 Backend Endpoints and Next.js Client Integration
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Backend Framework:** FastAPI (Python 3.11/3.12)  
**Frontend Framework:** Next.js 16.3.0 (React 19, TypeScript)  
**Specification Standard:** OpenAPI 3.1.0  
**Date:** November 29, 2026

---

## 1. Architecture & Payload Alignment

The ATT 2.0 API layer bridges the frontend UI and the timetable optimization engine.
All requests and responses use strict JSON payloads validated by Pydantic V2 models on the backend and TypeScript interfaces on the frontend.

### Base URLs
- Backend API Base: `http://localhost:8000/api/v1`
- Frontend API Client: `frontend/lib/api.ts`

---

## 2. Complete 22 Endpoints Catalog

### Group 1: Health & Authentication (2 Endpoints)

#### 1. `GET /api/v1/health`
- **Description:** System health check and uptime probe.
- **Auth:** None (Public).
- **Response (200 OK):**
  ```json
  {
    "status": "healthy",
    "version": "2.0.0",
    "environment": "production",
    "timestamp": "2026-11-29T00:30:00Z"
  }
  ```

#### 2. `GET /api/v1/auth/me`
- **Description:** Returns the authenticated user profile and assigned institutional role.
- **Auth:** Bearer JWT.
- **Response (200 OK):**
  ```json
  {
    "id": "usr-admin-1",
    "email": "dean@my.amrita.edu",
    "name": "Dr. Margaret Hopper",
    "role": "admin",
    "department_id": "DEP_CS"
  }
  ```

---

### Group 2: Academic Infrastructure & Domain Data (6 Endpoints)

#### 3. `GET /api/v1/departments`
- **Description:** Lists all academic departments.
- **Auth:** Authenticated.

#### 4. `POST /api/v1/departments`
- **Description:** Creates a new academic department.
- **Auth:** `admin`, `super_admin`.

#### 5. `GET /api/v1/rooms`
- **Description:** Lists campus rooms, laboratories, and facilities with optional `tier` filtering.
- **Auth:** Authenticated.

#### 6. `POST /api/v1/rooms`
- **Description:** Adds a new classroom or laboratory.
- **Auth:** `admin`, `super_admin`.

#### 7. `GET /api/v1/faculty`
- **Description:** Lists faculty members with workload limits and availability status.
- **Auth:** Authenticated.

#### 8. `POST /api/v1/faculty`
- **Description:** Registers a new faculty member.
- **Auth:** `admin`, `super_admin`, or `hod` (within department).

---

### Group 3: Timetable Generation, Optimization & Auto-Repair (4 Endpoints)

#### 9. `POST /api/v1/timetable/generate`
- **Description:** Triggers full CSP + Genetic Algorithm timetable generation.
- **Auth:** `admin`, `super_admin`.
- **Request Body:**
  ```json
  {
    "mode": "FULL",
    "academic_year": "2026-27",
    "semester": 1,
    "department_id": null,
    "population_size": 40,
    "generations": 60,
    "enable_dynamic_lcv": true,
    "enable_adaptive_mutation": true,
    "enable_local_search": true,
    "filter_room_tier": "VERIFIED",
    "seed": 42,
    "timeout_seconds": 30.0
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "timetable_id": "ver_generated_2026",
    "fitness_score": 75.47,
    "placed_assignments": 71,
    "total_assignments": 71,
    "hard_violations": 0,
    "execution_time_seconds": 1.410,
    "pipeline": "CSP+GA+LS+AM",
    "assignments": [...]
  }
  ```

#### 10. `POST /api/v1/timetable/repair`
- **Description:** Runs the partial repair solver on an existing timetable to resolve hard violations.
- **Auth:** `admin`, `super_admin`.
- **Request Body:**
  ```json
  {
    "current_assignments": [...],
    "locked_assignment_ids": ["f127a875-703e-4b79-8860-943efac38ad6"],
    "broken_assignment_ids": ["12b4ea09-d89f-4fc1-adb1-7931834aec0b"]
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "mode": "REPAIR",
    "fitness_score": 75.47,
    "hard_violations": 0,
    "metrics": {
      "sessions_moved": 1,
      "rooms_changed": 0,
      "affected_sections_count": 1
    },
    "assignments": [...]
  }
  ```

#### 11. `POST /api/v1/timetable/regenerate/department`
- **Description:** Regenerates all timetable sessions for a single department while keeping other departments pinned.
- **Auth:** `admin`, `hod`, `super_admin`.

#### 12. `POST /api/v1/timetable/regenerate/section`
- **Description:** Regenerates all timetable sessions for a single section cohort.
- **Auth:** `admin`, `hod`, `super_admin`.

---

### Group 4: Interactive Editor & Governance Lifecycle (7 Endpoints)

#### 13. `PATCH /api/v1/timetable/entries/{id}/move`
- **Description:** Reallocates a single session to a new day, time slot, and room.
- **Auth:** `admin`, `hod`, `super_admin`.
- **Enforcement:** Fails with HTTP 400 Bad Request if the timetable version is `published` or `archived`.

#### 14. `PATCH /api/v1/timetable/versions/{id}/submit`
- **Description:** Submits draft timetable for departmental review.
- **Auth:** `admin`, `super_admin`.
- **State Transition:** `draft` -> `submitted`.

#### 15. `PATCH /api/v1/timetable/versions/{id}/review`
- **Description:** Marks submitted timetable as under active review.
- **Auth:** `admin`, `hod`, `super_admin`.
- **State Transition:** `submitted` -> `under_review`.

#### 16. `PATCH /api/v1/timetable/versions/{id}/approve`
- **Description:** Approves timetable.
- **Auth:** `admin`, `hod`, `super_admin`.
- **State Transition:** `under_review` or `submitted` -> `approved`.

#### 17. `PATCH /api/v1/timetable/versions/{id}/reject`
- **Description:** Rejects timetable back to draft with mandatory feedback.
- **Auth:** `admin`, `hod`, `super_admin`.
- **Request Body:**
  ```json
  {
    "reason": "Faculty Dr. Iyer exceeds weekly target hours on Friday"
  }
  ```
- **State Transition:** `submitted` / `under_review` -> `rejected` (reverts to `draft`).

#### 18. `PATCH /api/v1/timetable/versions/{id}/publish`
- **Description:** Formally publishes an approved timetable.
- **Auth:** `admin`, `super_admin`.
- **State Transition:** `approved` -> `published`.

#### 19. `PATCH /api/v1/timetable/versions/{id}/archive`
- **Description:** Archives a published timetable at end of term.
- **Auth:** `admin`, `super_admin`.
- **State Transition:** `published` -> `archived`.

---

### Group 5: Queries & Schedules (3 Endpoints)

#### 20. `GET /api/v1/timetable/versions`
- **Description:** Lists all timetable versions with fitness scores and publication statuses.
- **Auth:** Authenticated.

#### 21. `GET /api/v1/timetable/entries`
- **Description:** Retrieves timetable entries filtered by `version_id`, `section_id`, `faculty_id`, or `room_id`.
- **Auth:** Authenticated.

#### 22. `GET /api/v1/timetable/conflicts`
- **Description:** Retrieves real-time clash reports and active violations for a timetable version.
- **Auth:** `admin`, `hod`, `super_admin`.

---

## 3. Integration Verification

All 22 endpoints were verified against the OpenAPI specification in `backend/tests/test_phase6_integration_security.py`.
The Next.js client (`frontend/lib/api.ts`) communicates cleanly with these endpoints, with comprehensive error handling and transparent fallback to local sample data.
