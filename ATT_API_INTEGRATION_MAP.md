# ATT 2.0: FRONTEND TO BACKEND API INTEGRATION MAP
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The ATT 2.0 frontend communicates with the FastAPI backend (`http://localhost:8000/api/v1`) and the Supabase PostgreSQL database through `frontend/lib/api.ts` and `frontend/lib/supabase-services.ts`.

When backend or database connectivity is unreachable, the API layer provides sample dataset fallbacks (`frontend/lib/sample-data.ts`, containing 1,357 verified records) to ensure development and inspection continuity.

---

### 2. Complete Endpoint Mapping

| Frontend Page / Component | TanStack Query Key | API Method (`api.ts`) | Backend FastAPI Endpoint | Supabase Table / Service |
|---|---|---|---|---|
| **Central Timetable** | `['timetable-entries', versionId]` | `api.getTimetableEntries(id)` | `GET /timetable/{id}` | `timetable_entries` |
| **Central Timetable** | `['timetable-versions']` | `api.getTimetableVersions()` | `GET /timetable/versions` | `timetable_versions` |
| **Generate Dialog** | Mutation | `api.generateTimetable(params)` | `POST /timetable/generate` | Engine Service (CSP/GA) |
| **Interactive Editor** | Mutation | `api.moveEntry(id, payload)` | `PUT /timetable/entries/{id}` | `timetable_entries` |
| **Interactive Editor** | Mutation | `api.validateTimetable(id)` | `POST /timetable/validate` | Engine Validator (H1-H20) |
| **Interactive Editor** | Mutation | `api.repairTimetable(payload)` | `POST /timetable/repair` | Engine Repair (Local Search) |
| **Approval Workflow** | Mutation | `api.submitForApproval(id)` | `POST /timetable/{id}/submit` | `timetable_versions` |
| **Approval Workflow** | Mutation | `api.approveVersion(id)` | `POST /timetable/{id}/approve` | `timetable_versions` |
| **Approval Workflow** | Mutation | `api.rejectVersion(id, reason)` | `POST /timetable/{id}/reject` | `timetable_versions` |
| **Approval Workflow** | Mutation | `api.publishVersion(id)` | `POST /timetable/{id}/publish` | `timetable_versions` |
| **Faculty Management** | `['faculty', deptFilter]` | `api.getFaculty(dept)` | `GET /faculty` | `profiles` (role='faculty') |
| **Faculty Management** | Mutation | `api.createFaculty(data)` | `POST /faculty` | `profiles` |
| **Room Management** | `['rooms']` | `api.getRooms(type)` | `GET /rooms` | `rooms` |
| **Room Management** | Mutation | `api.createRoom(data)` | `POST /rooms` | `rooms` |
| **Subject Management** | `['subjects', deptFilter]` | `api.getSubjects(filter)` | `GET /subjects` | `subjects` |
| **Section Management** | `['sections']` | `api.getSections()` | `GET /sections` | `sections` |
| **Academic Calendar** | `['calendar-events']` | `api.getCalendarEvents()` | `GET /calendar` | `academic_calendar` |
| **Faculty Leaves** | `['leaves']` | `api.getFacultyLeaves()` | `GET /leaves` | `faculty_leaves` |
| **Notification Center**| `['notifications']` | `api.getNotifications()` | `GET /notifications` | `notifications` |
| **Analytics Dashboard**| `['faculty-workload']` | `api.getFacultyWorkload()` | `GET /analytics/workload` | Analytical View |
| **Analytics Dashboard**| `['room-utilization']` | `api.getRoomUtilization()` | `GET /analytics/rooms` | Analytical View |
| **Audit Logs** | `['audit-logs']` | `api.getAuditLogs()` | `GET /audit` | `audit_logs` |
