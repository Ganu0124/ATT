# ATT 2.0: SYSTEM ARCHITECTURE SPECIFICATION
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**File Location:** `D:\ATT\handover\ATT_SYSTEM_ARCHITECTURE.md`  
**Revision:** 2.0.0 (Production Handover Edition)  
**Date:** November 2026  
**Auditor & Lead Architect:** Enterprise Technical Architecture Group  

---

## 1. Executive Architectural Overview

The Automatic Timetable Generator 2.0 (ATT 2.0) is an enterprise-grade academic scheduling and campus resource optimization system engineered specifically for Amrita Vishwa Vidyapeetham, Mysuru Campus.

The platform resolves the classical NP-hard University Course Timetabling Problem (UCTP) using a multi-phase hybrid AI engine:
1. **Phase 1: Deterministic Constraint Satisfaction Problem (CSP)** with Minimum Remaining Values (MRV) and Dynamic Least Constraining Value (LCV) heuristics.
2. **Phase 2: Genetic Algorithm (GA)** featuring tournament selection, uniform crossover, adaptive mutation, and strict elitism.
3. **Phase 3: Local Search Neighborhood Refinement** performing greedy hill-climbing on soft-constraint violations.
4. **Phase 4: Automatic Room & Laboratory Allocation** with capacity and equipment matching.
5. **Phase 5: Independent Verification** utilizing a zero-tolerance mathematical validator.

```mermaid
graph TD
    User["Campus Users (Admin, HOD, Faculty, Student)"] -->|HTTPS / TLS| Caddy["Reverse Proxy (Caddy / Nginx)"]
    Caddy -->|"/api/* (Port 8000)"| Backend["FastAPI Backend (Python 3.12)"]
    Caddy -->|"/* (Port 3000)"| Frontend["Next.js 16.3 Frontend (React 19)"]
    
    Backend --> Auth["Zero-Trust JWT Auth (HS256)"]
    Backend --> Engine["Intelligent Timetable Engine (CSP + GA + LS)"]
    Backend --> DBClient["SupabaseREST / AsyncPG Client"]
    
    Engine --> Validator["Independent Validator (H1-H20, S1-S14)"]
    Engine --> Repair["Minimal-Perturbation Repair Solver"]
    
    DBClient --> Supabase["Remote Supabase PostgreSQL 15 (RLS Enforced)"]
    DBClient --> SQLite["Local SQLite Fallback & Snapshot Store"]
```

---

## 2. Technology Stack & Runtime Specifications

| Layer | Component | Version | Purpose / Role |
| :--- | :--- | :---: | :--- |
| **Presentation** | Next.js | 16.3.0 | React Framework with App Router & Turbopack |
| **Presentation** | React | 19.2.8 | User Interface component runtime |
| **Presentation** | Tailwind CSS | 4.x | Utility-first styling with responsive layouts |
| **Presentation** | DnD Kit | 6.3.1 | Drag-and-drop interactive timetable grid editor |
| **Presentation** | Lucide React | 1.28.0 | Consistent iconography |
| **Application** | FastAPI | 0.115.x | High-performance asynchronous REST API framework |
| **Application** | Python | 3.12.x | Backend language environment |
| **Application** | Pydantic | 2.x | Strict request/response schema validation |
| **Application** | Python-Jose | 3.3.0 | Cryptographic HS256 JWT signature verification |
| **Persistence** | PostgreSQL | 15.x | Enterprise cloud database via Supabase |
| **Persistence** | PostgREST | 12.x | REST API interface to PostgreSQL relations |
| **Persistence** | asyncpg | 0.32.0 | High-speed asynchronous PostgreSQL driver |
| **Persistence** | SQLite | 3.x | Local development cache and disaster snapshot store |
| **Operations** | Caddy / Nginx | Latest | Reverse proxy and TLS termination |
| **Operations** | PowerShell | 7.x / 5.1 | Automated daily database backup and retention pruning |

---

## 3. Frontend Architecture

The frontend is housed in [frontend/](file:///D:/ATT/frontend/) and is structured under the Next.js App Router paradigm.

### 3.1 Component Organization
```
frontend/
├── app/
│   ├── (auth)/                  # Public authentication route group
│   │   ├── login/page.tsx       # Institutional credentials login
│   │   ├── register/page.tsx    # User self-registration
│   │   └── reset-password/      # Password recovery
│   ├── dashboard/               # Protected dashboard shell & routes
│   │   ├── admin/               # Administrative master entity management
│   │   │   ├── departments/     # Departmental configuration
│   │   │   ├── programs/        # Degree programs & curricular structure
│   │   │   ├── sections/        # Student cohort definition
│   │   │   ├── subjects/        # Course catalog with lecture/lab types
│   │   │   ├── faculty/         # Faculty roster & designations
│   │   │   ├── rooms/           # Room capacity & equipment inventory
│   │   │   ├── assignments/     # Teacher-subject workload mapping
│   │   │   └── audit/           # Administrative activity inspection
│   │   ├── hod/                 # HOD departmental review & approvals
│   │   ├── faculty/             # Faculty personal schedule & leaves
│   │   ├── student/             # Student section timetable viewer
│   │   ├── super-admin/         # System configuration & backups
│   │   ├── timetable/           # Timetable generation trigger & status
│   │   ├── editor/              # Drag-and-drop interactive grid editor
│   │   ├── conflicts/           # Real-time conflict inspection & repair
│   │   ├── approvals/           # Multi-tier version approval workflow
│   │   ├── analytics/           # Room utilization & faculty load metrics
│   │   ├── leaves/              # Faculty leave submission & approval
│   │   ├── notifications/       # User alert center
│   │   └── profile/             # User account settings
│   ├── layout.tsx               # Root layout with providers & Toast
│   └── page.tsx                 # Public landing page with portal redirection
├── middleware.ts                # Next.js edge route protection & auth verification
└── package.json                 # Dependencies & scripts
```

### 3.2 State Management & Client Data Fetching
- **Zustand (`zustand`):** Lightweight global state store managing current user identity, active timetable draft version, and UI theme.
- **TanStack React Query (`@tanstack/react-query`):** Handles client-side API caching, automatic background invalidation, and optimistic UI mutations for timetable cells.
- **Dnd-Kit (`@dnd-kit`):** Powers the drag-and-drop grid in `/dashboard/editor`, supporting collision detection and cell swapping while preserving locked/pinned slots.

---

## 4. Backend Architecture & API Routing

The backend is housed in [backend/app/](file:///D:/ATT/backend/app/) and executes under FastAPI.

### 4.1 Request Processing Pipeline
```mermaid
sequenceDiagram
    participant Client as Next.js Frontend
    participant Proxy as Caddy Reverse Proxy
    participant MW as Logging Middleware
    participant Auth as Security Dep (get_current_user)
    participant Route as API Router Endpoint
    participant Service as Timetable Service
    participant DB as Supabase REST / AsyncPG

    Client->>Proxy: HTTPS POST /api/v1/timetable/generate
    Proxy->>MW: Forward with X-Request-ID
    MW->>Auth: Extract Authorization: Bearer <JWT>
    Auth->>Auth: Decode HS256 & verify expiration
    Auth->>Route: Authenticated User Context (Admin)
    Route->>Service: Launch TimetableEngine(mode=FULL)
    Service->>DB: Fetch Academic Data (Sections, Rooms, Faculty)
    DB-->>Service: Validated Datasets
    Service->>Service: CSP Solver -> GA Optimization -> Room Allocation
    Service-->>Route: TimetableResult (71 sessions, 0 hard violations)
    Route-->>Client: HTTP 200 OK (Schedule Payload)
    MW-->>Client: Response Logged (duration=1459ms)
```

### 4.2 Endpoint Catalog Summary

| Prefix | Router | Key Operations | Authorized Roles |
| :--- | :--- | :--- | :--- |
| `/api/v1/auth` | `auth.py` | Login, current user profile (`/me`), session refresh | Public (`/login`), Authenticated (`/me`) |
| `/api/v1/departments` | `departments.py` | List, create, update departments | Read: All; Write: Admin, Super Admin |
| `/api/v1/programs` | `programs.py` | Degree programs & semester configuration | Read: All; Write: Admin, Super Admin |
| `/api/v1/sections` | `sections.py` | Student sections & batch sizes | Read: All; Write: Admin, Super Admin |
| `/api/v1/rooms` | `rooms.py` | Room inventory, seating capacity, equipment | Read: All; Write: Admin, Super Admin |
| `/api/v1/subjects` | `subjects.py` | Course catalog, credits, lecture/lab flags | Read: All; Write: Admin, Super Admin |
| `/api/v1/faculty` | `faculty.py` | Faculty roster, designations, availability | Read: Authenticated; Write: Admin |
| `/api/v1/timetable` | `timetable.py` | Generate, edit, move, validate, repair, approve, publish | RBAC Gated (Admin, HOD, Faculty, Student) |
| `/api/v1/analytics` | `analytics.py` | Workload heatmaps, room utilization metrics | Admin, HOD, Super Admin |
| `/api/v1/notifications`| `notifications.py`| User alert feed, mark as read | Authenticated (Personal isolation) |
| `/api/v1/export` | `export_data.py` | PDF generation, Excel workbook export | Authenticated |
| `/api/v1/audit` | `audit.py` | Administrative action logs | Super Admin |
| `/health`, `/ready` | `main.py` | Liveness & readiness probes | Public / Monitoring Systems |

---

## 5. Database Architecture (21 Tables)

The database schema is defined in [scripts/supabase_migration.sql](file:///D:/ATT/scripts/supabase_migration.sql) and enforces strict relational integrity across 21 tables.

```mermaid
erDiagram
    departments ||--o{ programs : offers
    programs ||--o{ sections : contains
    departments ||--o{ faculty_details : employs
    profiles ||--|| faculty_details : authenticates
    faculty_details ||--o{ faculty_availability : specifies
    faculty_details ||--o{ faculty_leaves : submits
    
    sections ||--o{ student_enrollments : enrolls
    profiles ||--o{ student_enrollments : represents
    
    programs ||--o{ subjects : defines
    elective_groups ||--o{ elective_group_subjects : categorizes
    subjects ||--o{ elective_group_subjects : includes
    
    subjects ||--o{ subject_assignments : teaches
    faculty_details ||--o{ subject_assignments : assigned
    sections ||--o{ subject_assignments : scheduled_for
    
    timetable_versions ||--o{ timetable_entries : contains
    subject_assignments ||--o{ timetable_entries : instantiates
    time_slots ||--o{ timetable_entries : schedules_at
    rooms ||--o{ timetable_entries : allocated_in
    
    timetable_versions ||--o{ conflicts : flags
    timetable_entries ||--o{ attendance : records
    profiles ||--o{ notifications : receives
    profiles ||--o{ admin_activity : performs
    profiles ||--o{ audit_logs : generates
```

### Table Reference Summary
1. `departments`: Institutional academic departments.
2. `programs`: Degree programs (e.g., BCA, MCA, B.Tech CSE).
3. `time_slots`: Standardized 50-minute teaching intervals and break protections.
4. `rooms`: Campus classrooms and specialized computer laboratories.
5. `elective_groups`: Elective baskets requiring synchronized scheduling.
6. `profiles`: User authentication mapping to Supabase `auth.users`.
7. `faculty_details`: Academic rank, designations, and departmental ties.
8. `faculty_availability`: Weekly availability bitmasks and time preferences.
9. `faculty_leaves`: Approved and pending faculty leave requests.
10. `subjects`: Courses with credit hours and laboratory requirements.
11. `elective_group_subjects`: Mapping of courses to elective baskets.
12. `sections`: Student cohorts (e.g., BCA 1st Year Section A).
13. `student_enrollments`: Student-to-section academic registration.
14. `subject_assignments`: Faculty-subject teaching allocations.
15. `timetable_versions`: Version lifecycle (`draft`, `submitted`, `approved`, `published`, `archived`).
16. `timetable_entries`: Individual scheduled classes (`day`, `time_slot_id`, `room_id`).
17. `conflicts`: Detected constraint violations and collision reports.
18. `attendance`: Daily student class attendance records.
19. `notifications`: Real-time system and schedule change alerts.
20. `admin_activity`: Audit trail of administrative configuration mutations.
21. `audit_logs`: Critical security events and privilege modifications.

---

## 6. Authentication & Zero-Trust RBAC

Authentication in ATT 2.0 strictly follows zero-trust standards:
1. **Token Generation:** Issued via `/api/v1/auth/login` containing `sub` (User UUID), `email`, and `role`.
2. **Cryptographic Validation:** Validated on every incoming request in `backend/app/core/security.py` using `jose.jwt.decode` against `settings.SECRET_KEY` with algorithm `HS256`.
3. **Role Enforcement:** Evaluated via FastAPI dependency factories:
   - `require_roles("admin")` — Restricts scheduling and master data mutation.
   - `require_roles("admin", "hod")` — Authorizes review, approval, and rejection.
   - `require_roles("super_admin")` — Authorizes audit log inspection and backup routines.
   - `student` & `faculty` — Limited strictly to own schedules and read-only reference data.

---

## 7. Intelligent Timetable Generation Engine

The timetable generation pipeline in `backend/app/services/timetable_engine/` combines deterministic constraint satisfaction with stochastic heuristic optimization.

```mermaid
flowchart TD
    Start([Trigger Generation]) --> LoadData[Load Academic Baseline Data]
    LoadData --> BuildReqs[Construct 71 Teaching Requirements]
    
    subgraph Phase1_CSP [Phase 1: Deterministic CSP Solver]
        BuildReqs --> MRV[Sort Requirements via MRV Heuristic]
        MRV --> ForwardCheck[Forward Checking & Domain Pruning]
        ForwardCheck --> DynamicLCV[Value Ordering via Dynamic LCV]
        DynamicLCV --> Backtrack{Constraint Violation?}
        Backtrack -- Yes --> BacktrackStep[Backtrack & Restore Domains]
        BacktrackStep --> DynamicLCV
        Backtrack -- No --> PlacedAll{All 71 Placed?}
        PlacedAll -- No --> ForwardCheck
    end
    
    PlacedAll -- Yes --> InitGA[Seed Genetic Algorithm Population]
    
    subgraph Phase2_GA [Phase 2: Genetic Algorithm Optimization]
        InitGA --> EvalFitness[Evaluate Soft Constraints S1-S14]
        EvalFitness --> CheckStagnation{Stagnation > 20 Gens?}
        CheckStagnation -- No --> Selection[Tournament Selection]
        Selection --> Crossover[Uniform Crossover]
        Crossover --> Mutation[Adaptive Mutation 15%]
        Mutation --> Elitism[Preserve Top 2 Elites]
        Elitism --> EvalFitness
    end
    
    CheckStagnation -- Yes --> LocalSearch[Phase 3: Local Search Hill-Climbing]
    
    subgraph Phase3_Refine [Phase 3: Refinement & Room Allocation]
        LocalSearch --> RoomAlloc[Phase 4: Automatic Room & Lab Allocation]
        RoomAlloc --> Validator[Phase 5: Independent Zero-Tolerance Validator]
    end
    
    Validator --> IsValid{Is Schedule Valid?}
    IsValid -- Yes --> SaveDB[(Save Version as DRAFT)]
    IsValid -- No --> Repair[Minimal-Perturbation Conflict Repair]
    Repair --> Validator
    SaveDB --> End([Ready for HOD Review])
```

---

## 8. Constraint Optimization Model

### 8.1 Hard Constraints (H1 – H20)
All 20 hard constraints are mandatory. A schedule with even one hard violation has a fitness score of 0.0 and is rejected by the validator:
- **H1: Faculty Collision:** No faculty member may teach multiple sessions in the same time slot.
- **H2: Section Collision:** No student section may attend multiple sessions simultaneously.
- **H3: Room Collision:** No room may host multiple sessions in the same time slot.
- **H4: Faculty Availability:** Sessions must not violate faculty unavailable periods.
- **H5: Faculty Leave:** Sessions must not be scheduled during approved faculty leave dates.
- **H6: Room Seating Capacity:** Room capacity must be greater than or equal to section enrollment.
- **H7: Room Equipment Compatibility:** Laboratory sessions must be allocated to designated computer labs.
- **H8: Daily Teaching Load Cap:** Faculty daily teaching load must not exceed 6 hours.
- **H9: Weekly Teaching Load Cap:** Faculty weekly teaching load must not exceed institutional limits (18 hours).
- **H10: Daily Student Load Limit:** Student daily instructional load must not exceed 6 hours.
- **H11: Break Protections:** No sessions scheduled during designated morning break (10:50–11:10) or lunch break (13:00–14:00).
- **H12: Pinned / Locked Sessions:** Sessions locked by coordinators must not be moved during repair.
- **H13: Course Credit Allocation:** Total weekly scheduled hours must exactly match subject credit hours.
- **H14: Consecutive Laboratory Blocks:** Practical labs must be scheduled in 2 or 3 continuous periods.
- **H15: Elective Synchronization:** Parallel elective subjects must be scheduled in identical time slots.
- **H16: Working Day Bounds:** Sessions must only occur Monday through Friday (and Saturday if configured).
- **H17: Bell Schedule Bounds:** Sessions must align strictly with active institutional time slot intervals.
- **H18: Section Campus Coherence:** Sections must be scheduled in facilities on their primary campus.
- **H19: Subject Faculty Qualification:** Faculty must be formally assigned to teach the designated subject.
- **H20: Departmental Jurisdiction:** Room allocation must respect departmental priority reservations.

### 8.2 Soft Constraints (S1 – S14)
Soft constraints determine the schedule quality score (0% to 100%):
- **S1: Faculty Consecutive Load:** Minimize continuous teaching beyond 3 hours (Weight: 10).
- **S2: Faculty Daily Balance:** Distribute faculty teaching load evenly across the week (Weight: 8).
- **S3: Student Daily Spread:** Distribute core subjects evenly across days (Weight: 8).
- **S4: Student Idle Gaps:** Eliminate isolated idle free periods in student schedules (Weight: 12).
- **S5: Core Subject Morning Preference:** Schedule heavy theory courses in morning hours (Weight: 6).
- **S6: Lab Afternoon Preference:** Place hands-on computer laboratories in post-lunch sessions (Weight: 6).
- **S7: Faculty Time Preference:** Align with faculty morning/afternoon preferred slots (Weight: 5).
- **S8: Section Home Room Stability:** Keep a section in the same lecture hall throughout the day (Weight: 7).
- **S9: Floor Transition Minimization:** Minimize inter-floor transit between consecutive periods (Weight: 4).
- **S10: Section Daily Uniformity:** Ensure uniform daily start and end times for students (Weight: 5).
- **S11: Weekend Load Minimization:** Avoid scheduling academic classes on Saturday afternoons (Weight: 4).
- **S12: Room Capacity Fit:** Minimize wasted excess capacity in lecture halls (Weight: 5).
- **S13: Inter-Building Campus Travel:** Prevent consecutive sessions across distant campus wings (Weight: 5).
- **S14: Difficult Subject Distribution:** Avoid scheduling multiple heavy mathematical exams/classes concurrently (Weight: 5).

---

## 9. Conflict Detection & Minimal-Perturbation Repair

When academic conditions change (e.g., sudden faculty leave, emergency room maintenance, manual schedule drag-and-drop), the conflict repair engine is engaged:
1. **Identification:** The validator identifies specific violated constraints and isolates affected session IDs.
2. **Minimal Perturbation:** Rather than regenerating the entire timetable (which causes massive campus schedule disruption), the repair solver locks all unaffected sessions and computes the minimum number of swaps needed to restore hard validity.
3. **Determinism:** Verified across 7 test scenarios (room collisions, teacher collisions, section collisions, emergency leaves, capacity overflows) with **100% resolution success** in under 2.5 seconds per scenario.

---

## 10. Operational Security & Logging Specifications

1. **Zero-Leakage Logging:** The `ProductionLoggingMiddleware` in `backend/app/main.py` sanitizes all log events. It records HTTP method, endpoint path, status code, response duration, and `X-Request-ID`. It **never** logs request bodies, passwords, authorization tokens, or student PII.
2. **CORS Isolation:** Backend explicitly whitelists trusted origins (`http://localhost:3000` and production `https://att.amrita.edu`). Wildcard origins (`*`) are disallowed.
3. **Database Guardrails:** In production mode, `is_strict_production` prevents silent falling back to mock or sample data when Supabase connection drops, ensuring administrative transparency.
