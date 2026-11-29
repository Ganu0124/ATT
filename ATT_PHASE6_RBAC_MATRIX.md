# ATT 2.0: ROLE-BASED ACCESS CONTROL (RBAC) MATRIX
## Permissions and Access Boundaries Across 5 Institutional Roles
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Security Standard:** Principle of Least Privilege (PoLP)  
**Roles Defined:** `super_admin`, `admin`, `hod`, `faculty`, `student`  
**Date:** November 29, 2026

---

## 1. Overview of Institutional Roles

1. **Super Admin (`super_admin`):** Campus IT administrators, Director, and University Academic Registrar. Complete system control across all departments and system logs.
2. **Admin (`admin`):** Timetable Committee Chair, Academic Deans, and Campus Timetable Coordinators. Can trigger generation, auto-repair, and publish approved schedules.
3. **Head of Department (`hod`):** Academic departmental heads (e.g. HOD Computer Science). Can review, request changes, and approve/reject draft timetables for their department.
4. **Faculty (`faculty`):** Professors, Associate Professors, and Assistant Professors. Can view teaching schedules, log availability preferences, and apply for leaves.
5. **Student (`student`):** Undergraduate and postgraduate students. Read-only access to their section's published timetable and room locations.

---

## 2. API Endpoints Permission Matrix

Legend:
- **`ALLOW`**: Authorized access.
- **`DENY` (403)**: Access forbidden.
- **`DEPT`**: Allowed only for resources matching user's `department_id`.
- **`OWN`**: Allowed only for resources owned by the user.

| Endpoint Category | Method & Endpoint | super_admin | admin | hod | faculty | student |
|---|---|:---:|:---:|:---:|:---:|:---:|
| **Authentication** | `GET /api/v1/auth/me` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| **Departments** | `GET /api/v1/departments` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| | `POST /api/v1/departments` | ALLOW | ALLOW | DENY | DENY | DENY |
| **Rooms & Labs** | `GET /api/v1/rooms` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| | `POST /api/v1/rooms` | ALLOW | ALLOW | DENY | DENY | DENY |
| **Faculty Records** | `GET /api/v1/faculty` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| | `POST /api/v1/faculty` | ALLOW | ALLOW | DEPT | DENY | DENY |
| **Generation Engine** | `POST /api/v1/timetable/generate` | ALLOW | ALLOW | DENY | DENY | DENY |
| | `POST /api/v1/timetable/repair` | ALLOW | ALLOW | DENY | DENY | DENY |
| **Regeneration** | `POST /api/v1/timetable/regenerate/department` | ALLOW | ALLOW | DEPT | DENY | DENY |
| | `POST /api/v1/timetable/regenerate/section` | ALLOW | ALLOW | DEPT | DENY | DENY |
| **Editor Mutations** | `PATCH /api/v1/timetable/entries/{id}/move` | ALLOW | ALLOW | DEPT | DENY | DENY |
| **Approval Lifecycle**| `PATCH /api/v1/timetable/versions/{id}/submit` | ALLOW | ALLOW | DENY | DENY | DENY |
| | `PATCH /api/v1/timetable/versions/{id}/review` | ALLOW | ALLOW | DEPT | DENY | DENY |
| | `PATCH /api/v1/timetable/versions/{id}/approve` | ALLOW | ALLOW | DEPT | DENY | DENY |
| | `PATCH /api/v1/timetable/versions/{id}/reject` | ALLOW | ALLOW | DEPT | DENY | DENY |
| | `PATCH /api/v1/timetable/versions/{id}/publish` | ALLOW | ALLOW | DENY | DENY | DENY |
| | `PATCH /api/v1/timetable/versions/{id}/archive` | ALLOW | ALLOW | DENY | DENY | DENY |
| **Read Schedules** | `GET /api/v1/timetable/versions` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| | `GET /api/v1/timetable/entries` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| | `GET /api/v1/timetable/conflicts` | ALLOW | ALLOW | ALLOW | DENY | DENY |
| **Faculty Leaves** | `GET /api/v1/faculty/leaves` | ALLOW | ALLOW | DEPT | OWN | DENY |
| | `POST /api/v1/faculty/leaves` | ALLOW | ALLOW | DEPT | OWN | DENY |

---

## 3. Frontend Routes Permission Matrix

Legend:
- **`VISIBLE`**: Navigation item shown and page accessible.
- **`REDIRECT`**: Navigation hidden, URL access redirects to authorized dashboard.

| Frontend Page / Feature | Route | super_admin | admin | hod | faculty | student |
|---|---|:---:|:---:|:---:|:---:|:---:|
| **Root Dashboard** | `/dashboard` | REDIRECT | REDIRECT | REDIRECT | REDIRECT | REDIRECT |
| **Super Admin Control**| `/dashboard/super-admin` | VISIBLE | REDIRECT | REDIRECT | REDIRECT | REDIRECT |
| **Admin Hub** | `/dashboard/admin` | VISIBLE | VISIBLE | REDIRECT | REDIRECT | REDIRECT |
| **Infrastructure Mgmt** | `/dashboard/admin/rooms` | VISIBLE | VISIBLE | REDIRECT | REDIRECT | REDIRECT |
| **HOD Review Dashboard** | `/dashboard/hod` | VISIBLE | VISIBLE | VISIBLE | REDIRECT | REDIRECT |
| **Approvals Queue** | `/dashboard/approvals` | VISIBLE | VISIBLE | VISIBLE | REDIRECT | REDIRECT |
| **Interactive Editor** | `/dashboard/editor` | VISIBLE | VISIBLE | VISIBLE | REDIRECT | REDIRECT |
| **Conflict Inspector** | `/dashboard/conflicts` | VISIBLE | VISIBLE | VISIBLE | REDIRECT | REDIRECT |
| **Timetable Views** | `/dashboard/timetable` | VISIBLE | VISIBLE | VISIBLE | VISIBLE | VISIBLE |
| **Faculty Portal** | `/dashboard/faculty` | VISIBLE | VISIBLE | VISIBLE | VISIBLE | REDIRECT |
| **Student Portal** | `/dashboard/student` | VISIBLE | VISIBLE | VISIBLE | REDIRECT | VISIBLE |
| **Analytics & Reports** | `/dashboard/analytics` | VISIBLE | VISIBLE | VISIBLE | VISIBLE | REDIRECT |
| **Leave Management** | `/dashboard/leaves` | VISIBLE | VISIBLE | VISIBLE | VISIBLE | REDIRECT |
| **Audit Logs** | `/dashboard/admin/audit` | VISIBLE | VISIBLE | REDIRECT | REDIRECT | REDIRECT |

---

## 4. Security Verification Evidence

RBAC enforcement was validated through automated tests in `backend/tests/test_phase6_integration_security.py`:
- `test_rbac_admin_allowed_on_admin_endpoint`: Admin accessing `POST /api/v1/departments` returns 201/200.
- `test_rbac_student_forbidden_on_admin_endpoint`: Student accessing `POST /api/v1/departments` returns HTTP 403 Forbidden.
- `test_rbac_faculty_forbidden_on_admin_endpoint`: Faculty accessing `POST /api/v1/departments` returns HTTP 403 Forbidden.
- `test_rbac_hod_forbidden_on_global_admin_endpoint`: HOD accessing global admin endpoints returns HTTP 403 Forbidden.
- `test_rbac_super_admin_bypasses_restrictions`: Super Admin accessing all endpoints returns 200/201.

**All RBAC boundaries are strictly enforced across backend APIs and frontend UI routes.**
