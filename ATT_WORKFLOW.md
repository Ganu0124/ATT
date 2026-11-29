# 🎓 ATT System: Comprehensive Architecture & Workflow Specification

> **Document Title**: Automatic Timetable & Attendance System (ATT) — Complete System Architecture, Frontend-Backend Integration, AI Scheduling Engine, and Data Workflows  
> **Version**: 1.0.0 (Production Architecture)  
> **Target Audience**: Developers, System Architects, Administrators, and Academic Stakeholders  

---

## 📑 Table of Contents

1. [Executive Overview](#1-executive-overview)
2. [High-Level System Architecture](#2-high-level-system-architecture)
3. [Technology Stack Matrix](#3-technology-stack-matrix)
4. [Directory & Codebase Topology](#4-directory--codebase-topology)
5. [Frontend Architecture (Next.js 15)](#5-frontend-architecture-nextjs-15)
   - 5.1 App Router & Component Tree
   - 5.2 State Management (Zustand & TanStack Query)
   - 5.3 Interactive Drag-and-Drop Scheduling Engine (`@dnd-kit`)
   - 5.4 Offline-Resilient Data Layer & Dual-Mode Fallback
6. [Backend Architecture (FastAPI & Python 3.11)](#6-backend-architecture-fastapi--python-311)
   - 6.1 Application Lifecycle & Gateway
   - 6.2 REST API Endpoints Map (`/api/v1/*`)
   - 6.3 Supabase REST Client & ORM Layer
   - 6.4 Security, RBAC & Token Verification
7. [AI Core Engine: CSP Solver + Genetic Algorithm](#7-ai-core-engine-csp-solver--genetic-algorithm)
   - 7.1 Multi-Objective Problem Formulation
   - 7.2 Stage 1: Constraint Satisfaction Problem (CSP)
   - 7.3 Stage 2: Genetic Algorithm Optimization (GA)
   - 7.4 Conflict Detection & Real-Time Scoring
8. [Database Architecture & Data Models (Supabase PostgreSQL)](#8-database-architecture--data-models-supabase-postgresql)
   - 8.1 Complete Entity Relationship Model
   - 8.2 Database Tables Breakdown (18 Core Tables)
   - 8.3 Row Level Security (RLS) & Policies
9. [Frontend-to-Backend Connectivity & Communication Flows](#9-frontend-to-backend-connectivity--communication-flows)
   - 9.1 Authentication & Session Handshake
   - 9.2 Real-time Synchronization (Supabase Realtime WebSockets)
   - 9.3 End-to-End AI Generation Lifecycle Flow
   - 9.4 Manual Slot Drag-and-Drop Reassignment Flow
10. [Role-Based Access Control (RBAC) Workflows](#10-role-based-access-control-rbac-workflows)
11. [Analytics, Search & Multi-Format Export Engine](#11-analytics-search--multi-format-export-engine)
12. [Environment Configuration & Deployment Guide](#12-environment-configuration--deployment-guide)

---

## 1. Executive Overview

The **AI-Powered College Timetable Management System (ATT)** is an enterprise-grade academic scheduling platform designed to eliminate scheduling collisions, optimize institutional room utilization, balance faculty workloads, and ensure compliance with complex academic constraints (e.g., 2-hour continuous laboratory slots, elective clustering, and faculty availability matrices).

The system features:
- **Zero-Conflict AI Engine**: A two-stage pipeline uniting **Constraint Satisfaction Problem (CSP)** backtracking search with a **Genetic Algorithm (GA)** for multi-objective optimization.
- **Bi-Directional Realtime Sync**: Powered by PostgreSQL Change Data Capture (CDC) via Supabase Realtime WebSocket channels.
- **Interactive Visual Editor**: Drag-and-drop timetable modification with instant server-side collision validation.
- **Unified Master Data Management**: Comprehensive administration of departments, degree programs, classrooms/laboratories, subjects, faculty rosters, and student cohorts.

---

## 2. High-Level System Architecture

```mermaid
graph TB
    subgraph Client_Layer ["Client Tier (Browser)"]
        UI["Next.js 15 Client (React 18)"]
        ZustandStore["Zustand Client Store (Auth / Theme)"]
        QueryCache["TanStack React Query Cache"]
        DndEngine["@dnd-kit Drag-and-Drop Engine"]
    end

    subgraph Gateway_Layer ["API & Transport Tier"]
        FastAPIServer["FastAPI Gateway (Port 8000)"]
        CORS["CORS & Trusted Host Security"]
        AuthMiddleware["JWT Supabase Bearer Auth"]
    end

    subgraph Service_Layer ["Business & AI Services Tier"]
        AIOrchestrator["Timetable Generator Orchestrator"]
        CSPModule["CSP Solver (Hard Constraints)"]
        GAModule["Genetic Algorithm (Fitness Optimization)"]
        ConflictEngine["Conflict Detection & Validator"]
        AnalyticsEngine["Workload & Utilization Analytics"]
        ExportService["PDF / XLSX / CSV Generator"]
    end

    subgraph Database_Tier ["Data & Realtime Tier (Supabase)"]
        PostgresDB[("PostgreSQL 15 (18 Relational Tables)")]
        RLSPolicies["Row Level Security (RLS) Engine"]
        RealtimePubSub["Supabase Realtime (WebSocket CDC)"]
        PostgREST["PostgREST HTTP REST API"]
    end

    UI <-->|"HTTP REST (JSON)"| FastAPIServer
    UI <-->|"PostgREST REST API"| PostgREST
    UI <-->|"WebSocket (WSS)"| RealtimePubSub
    UI --- ZustandStore
    UI --- QueryCache
    UI --- DndEngine

    FastAPIServer --> CORS --> AuthMiddleware
    AuthMiddleware --> AIOrchestrator
    AuthMiddleware --> ConflictEngine
    AuthMiddleware --> AnalyticsEngine
    AuthMiddleware --> ExportService

    AIOrchestrator --> CSPModule
    CSPModule --> GAModule
    GAModule --> PostgREST
    PostgREST --> PostgresDB
    PostgresDB --> RLSPolicies
    PostgresDB --> RealtimePubSub
```

---

## 3. Technology Stack Matrix

| Layer | Technology | Version | Purpose / Responsibilities |
| :--- | :--- | :--- | :--- |
| **Frontend Framework** | Next.js (App Router) | `16.3.0` | Server/Client rendering, routing, layouts, and page bundling |
| **UI Library** | React | `19.2.8` | Declarative reactive UI components |
| **Styling** | Tailwind CSS / Vanilla CSS | `4.x` | Dark/Light mode theme system, glassmorphism, responsive grid |
| **Drag & Drop** | `@dnd-kit/core`, `@dnd-kit/sortable` | `6.3.1` | Touch- & pointer-enabled timetable slot re-arrangement |
| **State & Cache** | Zustand + TanStack Query | `v5` | Global auth/theme state + server data synchronization & caching |
| **Backend API** | FastAPI | `0.115+` | High-performance asynchronous REST API Gateway |
| **Async Python Server** | Uvicorn / AsyncIO | `0.30+` | ASGI web server with hot reloading |
| **Database** | PostgreSQL via Supabase | `15+` | Relational storage, relational constraints, foreign keys, triggers |
| **Database Client** | Supabase REST (`httpx`) & SQLAlchemy | `2.x` | Direct PostgREST HTTP queries + async database session management |
| **AI Algorithms** | CSP (Arc-3 + Backtracking) + GA | Custom | Hard constraint resolution and soft fitness optimization |
| **Realtime Engine** | Supabase Realtime | `2.x` | WebSocket pub/sub for instant timetable broadcast across users |
| **Document Export** | `jspdf`, `xlsx`, `react-to-print` | Latest | PDF, Excel, CSV generation on client and server |

---

## 4. Directory & Codebase Topology

```
d:/ATT/
├── frontend/                          # Next.js 15 Client Application
│   ├── app/                           # App Router
│   │   ├── (auth)/                    # Authentication pages (login, register, reset)
│   │   ├── dashboard/                 # Role-based workspace dashboards
│   │   │   ├── admin/                 # Administration portal (departments, rooms, faculty, etc.)
│   │   │   │   ├── assignments/       # Teaching allocations
│   │   │   │   ├── audit/             # Audit trail inspection
│   │   │   │   ├── departments/       # Department CRUD
│   │   │   │   ├── faculty/           # Faculty roster & availability
│   │   │   │   ├── rooms/             # Classrooms and Lab management
│   │   │   │   ├── sections/          # Cohorts and sections
│   │   │   │   └── subjects/          # Subject curriculum & credits
│   │   │   ├── analytics/             # Charts, metrics, conflict heatmaps
│   │   │   ├── search/                # Omni-search (faculty, room, student, subject)
│   │   │   ├── timetable/             # Grid view, drag-and-drop editor, AI generator dialog
│   │   │   └── page.tsx               # Role router & main dashboard summary
│   │   ├── globals.css                # CSS variables, theme definitions, timetable grid styles
│   │   └── layout.tsx                 # Root layout with QueryClientProvider & Toaster
│   ├── components/                    # Modular UI components (Navbar, Sidebar, Modals, Cards)
│   ├── hooks/                         # Custom hooks (useRealtime, useAuth, useTimetable)
│   ├── lib/                           # Core utilities
│   │   ├── api.ts                     # Unified API data layer (Supabase + fallback)
│   │   ├── sample-data.ts             # 1,350+ embedded offline records for instant demo
│   │   ├── supabase-services.ts       # Specialized Supabase profile & logging methods
│   │   └── supabase/                  # Supabase SSR and browser clients
│   ├── store/                         # Zustand stores (`auth.ts`, `theme.ts`)
│   └── types/                         # TypeScript interface definitions
│
├── backend/                           # FastAPI Application Server
│   ├── app/
│   │   ├── api/v1/                    # REST API Endpoints
│   │   │   ├── auth.py                # User login, registration, password management
│   │   │   ├── departments.py         # Academic department endpoints
│   │   │   ├── programs.py            # Degree program endpoints
│   │   │   ├── sections.py            # Student section endpoints
│   │   │   ├── rooms.py               # Classroom and laboratory endpoints
│   │   │   ├── subjects.py            # Course curriculum endpoints
│   │   │   ├── faculty.py             # Faculty availability & leave management
│   │   │   ├── timetable.py           # Generation, slot moving, versioning endpoints
│   │   │   ├── search.py              # Omni-entity global search endpoint
│   │   │   ├── analytics.py           # Institutional utilization & metrics API
│   │   │   ├── attendance.py          # Faculty student attendance logging
│   │   │   ├── audit.py               # System mutation logging
│   │   │   ├── export_data.py         # Server-side XLSX, CSV, and PDF builders
│   │   │   └── notifications.py       # User alert dispatch endpoints
│   │   ├── core/                      # Engine infrastructure
│   │   │   ├── ai/                    # AI Scheduling Core
│   │   │   │   ├── csp_solver.py      # Arc consistency & backtracking search
│   │   │   │   ├── genetic_algorithm.py# Chromosome encoding, crossover, mutation, fitness
│   │   │   │   └── timetable_generator.py# High-level pipeline orchestrator
│   │   │   ├── config.py              # Pydantic environment configuration settings
│   │   │   ├── database.py            # SQLAlchemy async engine & connection verification
│   │   │   ├── security.py            # JWT token decoding, role verifiers
│   │   │   └── supabase_client.py     # Asynchronous PostgREST HTTP client (`httpx`)
│   │   ├── models/                    # SQLAlchemy ORM declarative models
│   │   └── schemas/                   # Pydantic input/output validation schemas
│   ├── requirements.txt               # Python package manifest
│   └── Dockerfile                     # Containerization blueprint
│
├── prisma/                            # Prisma ORM schema for TypeScript schema parity
├── scripts/                           # Database migration and seed scripts
│   ├── supabase_migration.sql         # 18-table DDL migration with RLS & indexes
│   └── seed.sql                       # Comprehensive sample dataset for bootstrapping
└── docker-compose.yml                 # Multi-container local deployment spec
```

---

## 5. Frontend Architecture (Next.js 15)

### 5.1 App Router & Component Hierarchy
The frontend uses the Next.js App Router paradigm with nested layouts, keeping the UI modular and snappy:

```mermaid
graph TD
    RootLayout["Root Layout (app/layout.tsx)"] --> QueryProvider["TanStack QueryClientProvider"]
    QueryProvider --> AuthInit["Auth & Session Initializer"]
    AuthInit --> DashboardLayout["Dashboard Layout (app/dashboard/layout.tsx)"]
    
    DashboardLayout --> NavSidebar["Sidebar & Navigation Header"]
    DashboardLayout --> ActivePage["Active Route View"]

    ActivePage --> AdminView["Admin Panel (app/dashboard/admin/page.tsx)"]
    ActivePage --> TimetableView["Timetable Grid (app/dashboard/timetable/page.tsx)"]
    ActivePage --> AnalyticsView["Analytics Hub (app/dashboard/analytics/page.tsx)"]
    ActivePage --> SearchView["Global Search (app/dashboard/search/page.tsx)"]
```

### 5.2 State Management (Zustand & TanStack Query)
1. **Zustand (`frontend/store/auth.ts`)**:
   - Manages client-side session identity, active role (`admin`, `hod`, `faculty`, `student`), user preferences, and profile tokens.
2. **Zustand (`frontend/store/theme.ts`)**:
   - Manages persistent `dark` / `light` mode toggles synchronized with CSS custom variables in `globals.css`.
3. **TanStack React Query**:
   - Caches timetable versions, entries, room allocations, and faculty lists.
   - Implements optimistic mutations and automatic cache invalidation (`qc.invalidateQueries({ queryKey: ['timetable-entries'] })`).

### 5.3 Interactive Drag-and-Drop Scheduling Engine (`@dnd-kit`)
Located in [timetable/page.tsx](file:///d:/ATT/frontend/app/dashboard/timetable/page.tsx):
- **Draggable Item (`DraggableEntry`)**: Each scheduled class is wrapped in a `useDraggable` hook with metadata (`entry.id`, `subject_code`, `faculty_id`, `room_id`, `is_lab_session`).
- **Droppable Cell (`DroppableSlot`)**: Every day-period cell in the calendar grid implements `useDroppable({ id: `${day}-${slotId}` })`.
- **Drag Overlay & Collision Detection**: During dragging, `@dnd-kit` renders a floating preview overlay. When dropped, the frontend invokes `api.moveTimetableEntry(entryId, { day, time_slot_id })` which verifies the move against backend conflict rules.

### 5.4 Dual-Mode Offline Fallback Architecture
The data layer in [lib/api.ts](file:///d:/ATT/frontend/lib/api.ts) contains a fail-safe dual-mode query engine:
1. **Primary Online Mode**: Queries the live Supabase PostgreSQL database via `@supabase/supabase-js` or calls FastAPI REST endpoints.
2. **Seamless Fallback Mode**: If network connectivity drops or the database is unseeded, it transparently serves and manipulates the structured `SAMPLE_DATA` (1,350+ records across all entities), preventing UI crashes.

---

## 6. Backend Architecture (FastAPI & Python 3.11)

### 6.1 Application Lifecycle & Gateway
In [backend/app/main.py](file:///d:/ATT/backend/app/main.py):
- **FastAPI Application**: Initialized with auto-generated OpenAPI documentation available at `/api/docs` and `/api/redoc`.
- **Lifespan Context Manager**: On startup, verifies connectivity to the Supabase REST endpoint and initializes the asynchronous database engine.
- **CORS Middleware**: Allows cross-origin requests from `http://localhost:3000` (Next.js frontend) with wildcard headers and methods.

### 6.2 REST API Endpoints Map

```
/api/v1
│
├── /auth
│   ├── POST /login                    # Authenticate credentials, return JWT access token
│   ├── POST /register                 # Register new user profile with role
│   ├── GET  /me                       # Get authenticated user profile & permissions
│   └── POST /logout                   # Invalidate active session
│
├── /timetable
│   ├── POST /generate                 # Trigger 2-stage AI generator (CSP + GA)
│   ├── GET  /versions                 # List generated timetable versions
│   ├── GET  /versions/{id}            # Get version details & fitness score
│   ├── GET  /versions/{id}/entries    # Fetch all scheduled slots with filters (dept/sec/faculty)
│   ├── PATCH /entries/{id}/move       # Move a slot to new day/time/room with collision check
│   ├── POST /versions/{id}/publish    # Set version status to 'published'
│   └── GET  /conflicts/{version_id}   # List detected hard/soft conflicts
│
├── /departments                       # CRUD operations for academic departments
├── /programs                          # CRUD operations for degree courses (B.Tech, M.Tech)
├── /sections                          # Cohort section management (A, B, C)
├── /rooms                             # Classrooms, computer labs, seminar halls
├── /subjects                          # Subject catalog, credit types (theory, lab, elective)
├── /faculty                           # Faculty profiles, availability matrix, leave approvals
├── /search                            # Omni-search query across all entities
├── /analytics                         # Room utilization %, faculty workload balance
├── /attendance                        # Student attendance records per timetable entry
├── /audit                             # Action history logs for administrative compliance
└── /export                            # Dynamic PDF, Excel (.xlsx), and CSV exports
```

### 6.3 Security & Role-Based Middleware
Defined in [backend/app/core/security.py](file:///d:/ATT/backend/app/core/security.py):
- Fast dependency injection:
  - `get_current_user`: Decodes the Supabase JWT Bearer token and resolves user ID and role.
  - `require_admin`: Rejects non-admin requests with HTTP 403 Forbidden.
  - `require_faculty`: Restricts grading and attendance marking to faculty members.
  - `require_hod`: Restricts departmental approvals to Department Heads.

---

## 7. AI Core Engine: CSP Solver + Genetic Algorithm

The scheduling engine solves an **NP-Hard combinatorial optimization problem** through a disciplined 2-stage pipeline:

```mermaid
graph TD
    A["Raw Input Data: Subject Assignments, Room Capacities, Faculty Availability"] --> B["Stage 1: CSP Solver (Hard Constraints)"]
    
    subgraph CSP_Pipeline ["CSP Backtracking Phase"]
        B --> C["Forward Checking & Domain Filtering"]
        C --> D["AC-3 Arc Consistency"]
        D --> E{"All Hard Constraints Satisfied?"}
        E -- "No" --> F["Backtrack Variable Assignment"]
        F --> C
        E -- "Yes" --> G["Feasible Initial Solution Found"]
    end

    G --> H["Stage 2: Genetic Algorithm Optimization"]

    subgraph GA_Pipeline ["Genetic Algorithm Optimization Loop"]
        H --> I["Initialize Population of Chromosomes"]
        I --> J["Fitness Function Evaluation"]
        J --> K["Tournament Selection"]
        K --> L["Two-Point Crossover & Gene Swapping"]
        L --> M["Adaptive Mutation (Slot & Room Perturbation)"]
        M --> N{"Generations Exhausted or Fitness Target Reached?"}
        N -- "No" --> J
        N -- "Yes" --> O["Optimal Chromosome Selected"]
    end

    O --> P["Save Version & Timetable Entries to PostgreSQL"]
    P --> Q["Generate Conflicts & Audit Record"]
```

### 7.1 Stage 1: Constraint Satisfaction Problem (CSP Solver)
Implemented in [backend/app/core/ai/csp_solver.py](file:///d:/ATT/backend/app/core/ai/csp_solver.py):
- **Variables**: Subject assignments requiring placement $(S_i, F_j, C_k)$ where $S=$ Subject, $F=$ Faculty, $C=$ Section.
- **Domains**: Cartesian product of Days $\times$ Time Slots $\times$ Eligible Rooms.
- **Hard Constraints Enforced**:
  1. **No Faculty Double Booking**: $Slot(F_a, T_t) \cap Slot(F_a, T_t) = \emptyset$.
  2. **No Section Double Booking**: $Slot(C_b, T_t) \cap Slot(C_b, T_t) = \emptyset$.
  3. **No Room Collision**: $Slot(R_c, T_t) \cap Slot(R_c, T_t) = \emptyset$.
  4. **Room Type Compatibility**: Laboratory subjects MUST be mapped to rooms with `room_type = 'laboratory'`.
  5. **Capacity Constraint**: $Room.capacity \ge Section.strength$.
  6. **Continuous Lab Sessions**: 2-hour lab blocks are placed in consecutive slots $(T_t, T_{t+1})$ without intervening break periods.
  7. **Faculty Availability**: Slots marked as unavailable or on approved leave are pruned from domains.

### 7.2 Stage 2: Genetic Algorithm (GA) Optimization
Implemented in [backend/app/core/ai/genetic_algorithm.py](file:///d:/ATT/backend/app/core/ai/genetic_algorithm.py):
- **Chromosome Representation**: An ordered list of `Assignment` genes containing assigned day, time slot, and room ID.
- **Fitness Function**:
  $$\text{Fitness} = 1000.0 - (\text{HardViolations} \times 1000.0) - (\text{SoftPenalties} \times 10.0)$$
- **Soft Constraint Objectives**:
  - **Workload Balance**: Penalizes faculty scheduled for $>3$ consecutive hours.
  - **Idle Gap Minimization**: Penalizes empty gaps ("windows") between classes for both students and instructors.
  - **Subject Distribution**: Penalizes placing multiple lectures of the same subject on the same day.
  - **Circadian Optimization**: Prioritizes core mathematics/theory in morning periods (Slots 1–3) and lab sessions in afternoon periods (Slots 5–8).
- **Genetic Operators**:
  - **Selection**: Tournament Selection ($k=3$).
  - **Crossover**: Uniform and Two-Point Crossover with repair operator to preserve hard constraints.
  - **Mutation**: Swaps two random slots or shifts a lecture to an alternative valid room with probability $P_m = 0.05$.

---

## 8. Database Architecture & Data Models (Supabase PostgreSQL)

The database schema consists of **18 interconnected tables** defined with foreign key cascades, unique constraints, and check constraints:

```mermaid
erDiagram
    DEPARTMENTS ||--o{ PROGRAMS : offers
    DEPARTMENTS ||--o{ PROFILES : employs
    PROGRAMS ||--o{ SECTIONS : divides_into
    SECTIONS ||--o{ SUBJECT_ASSIGNMENTS : enrolls
    SUBJECTS ||--o{ SUBJECT_ASSIGNMENTS : allocated_to
    PROFILES ||--o{ SUBJECT_ASSIGNMENTS : teaches
    PROFILES ||--o{ FACULTY_AVAILABILITY : defines
    PROFILES ||--o{ FACULTY_LEAVES : requests
    
    TIMETABLE_VERSIONS ||--o{ TIMETABLE_ENTRIES : contains
    TIMETABLE_VERSIONS ||--o{ CONFLICTS : logs
    
    SECTIONS ||--o{ TIMETABLE_ENTRIES : scheduled_for
    ROOMS ||--o{ TIMETABLE_ENTRIES : hosts
    TIME_SLOTS ||--o{ TIMETABLE_ENTRIES : occurs_at
    SUBJECT_ASSIGNMENTS ||--o{ TIMETABLE_ENTRIES : references
    
    TIMETABLE_ENTRIES ||--o{ ATTENDANCE : tracks
    PROFILES ||--o{ AUDIT_LOGS : performs
```

### 8.1 Core Tables Breakdown

| Table Name | Primary Purpose | Key Fields |
| :--- | :--- | :--- |
| `departments` | Academic units | `id`, `name`, `code`, `hod_id` |
| `programs` | Degree offerings | `id`, `name`, `code`, `department_id`, `duration_years` |
| `sections` | Student cohorts | `id`, `name`, `program_id`, `semester`, `academic_year`, `strength` |
| `rooms` | Classrooms & Labs | `id`, `name`, `code`, `capacity`, `room_type`, `has_projector`, `has_ac` |
| `subjects` | Course catalog | `id`, `name`, `code`, `department_id`, `subject_type`, `credits`, `hours_per_week` |
| `profiles` | User accounts | `id`, `name`, `email`, `role`, `account_status`, `department_id` |
| `faculty_details` | Faculty profile extras | `id`, `profile_id`, `designation`, `max_hours_per_week`, `cabin_room_id` |
| `faculty_availability`| Weekly availability | `id`, `faculty_id`, `day_of_week`, `time_slot_id`, `is_available` |
| `faculty_leaves` | Approved leaves | `id`, `faculty_id`, `start_date`, `end_date`, `status` |
| `time_slots` | Daily schedule grid | `id`, `slot_number`, `label`, `start_time`, `end_time`, `is_break` |
| `subject_assignments`| Teaching allocations | `id`, `subject_id`, `faculty_id`, `section_id`, `academic_year`, `semester` |
| `timetable_versions` | Generated timetables | `id`, `academic_year`, `semester`, `status`, `fitness_score`, `label` |
| `timetable_entries` | Scheduled periods | `id`, `version_id`, `day`, `time_slot_id`, `room_id`, `section_id`, `subject_id`, `faculty_id`, `is_lab_session` |
| `conflicts` | Detected collisions | `id`, `version_id`, `conflict_type`, `severity`, `description`, `resolved` |
| `elective_groups` | Shared electives | `id`, `name`, `academic_year`, `semester` |
| `attendance` | Class attendance | `id`, `timetable_entry_id`, `student_id`, `date`, `status` |
| `audit_logs` | Security history | `id`, `user_id`, `action`, `entity_type`, `entity_id`, `timestamp` |
| `notifications` | In-app alerts | `id`, `user_id`, `title`, `message`, `is_read`, `created_at` |

---

## 9. Frontend-to-Backend Connectivity & Communication Flows

### 9.1 Authentication & Session Handshake

```mermaid
sequenceDiagram
    autonumber
    actor User as User (Admin / Faculty / Student)
    participant Client as Frontend (Next.js)
    participant Zustand as Auth Store (Zustand)
    participant SBAuth as Supabase Auth Service
    participant API as FastAPI Backend (/api/v1)

    User->>Client: Enters Email & Password
    Client->>SBAuth: supabase.auth.signInWithPassword({ email, password })
    SBAuth-->>Client: Returns Session (JWT access_token + user metadata)
    Client->>Zustand: setSession(session), setRole(role)
    Client->>API: GET /api/v1/auth/me (Header: Authorization: Bearer JWT)
    API->>API: Decode JWT & fetch permissions
    API-->>Client: Returns Full Profile & Department Affiliation
    Client->>Client: Redirect to /dashboard
```

### 9.2 Realtime Synchronization via WebSockets

```mermaid
sequenceDiagram
    autonumber
    participant AdminBrowser as Admin Client
    participant FastAPI as FastAPI Server
    participant Postgres as Supabase PostgreSQL
    participant Realtime as Supabase Realtime Server
    participant UserBrowser as Faculty / Student Client

    UserBrowser->>Realtime: Subscribe to 'timetable_entries' channel
    AdminBrowser->>FastAPI: Move slot / Generate schedule
    FastAPI->>Postgres: UPDATE timetable_entries SET day='tuesday', time_slot_id=...
    Postgres->>Realtime: PostgreSQL WAL (Write-Ahead-Log) Trigger
    Realtime-->>UserBrowser: Broadcast WebSocket message (UPDATE event payload)
    UserBrowser->>UserBrowser: QueryClient invalidates 'timetable-entries' & re-renders grid instantly
```

### 9.3 End-to-End AI Generation Lifecycle

1. **User Action**: Administrator navigates to `/dashboard/timetable`, clicks **"Generate AI"**, selects Academic Year (`2026-27`), Semester (`1`), Population Size (`50`), and Generations (`200`).
2. **Frontend Dispatch**: Client invokes `api.generateTimetable(params)` which sends a `POST` request to `http://localhost:8000/api/v1/timetable/generate`.
3. **Backend Ingestion**: FastAPI validates the request using `GenerateRequest` schema and initializes `TimetableGenerator`.
4. **Data Aggregation**: The backend loads active `SubjectAssignment`, `TimeSlot`, `Room`, `FacultyAvailability`, and `Section` datasets.
5. **CSP Execution**: The `CSPSolver` places 100% of required class hours without double-booking rooms, faculty, or sections.
6. **GA Optimization**: The `GeneticAlgorithm` evolves solutions over 200 generations, maximizing the fitness score.
7. **Database Storage**: The optimized schedule is committed to `timetable_versions` and `timetable_entries`.
8. **Realtime Broadcast**: PostgreSQL CDC notifies all open client sessions to refresh their timetable views.
9. **UI Display**: The frontend displays a success notification with the achieved fitness score (e.g., `Fitness: 96.8`) and renders the interactive timetable grid.

---

## 10. Role-Based Access Control (RBAC) Workflows

| Capability / Workflow | Super Admin | Admin | HOD | Faculty | Student |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Trigger AI Timetable Generation** | ✅ | ✅ | ❌ | ❌ | ❌ |
| **Manual Drag-and-Drop Slot Move** | ✅ | ✅ | ❌ | ❌ | ❌ |
| **Publish / Archive Timetables** | ✅ | ✅ | ❌ | ❌ | ❌ |
| **Manage Master Data (Rooms, Subjects, Sections)**| ✅ | ✅ | ❌ | ❌ | ❌ |
| **Approve Faculty Leave Requests** | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Set Personal Availability Matrix** | ✅ | ✅ | ✅ | ✅ | ❌ |
| **View Personal Teaching Schedule** | ✅ | ✅ | ✅ | ✅ | ❌ |
| **Mark Class Attendance** | ✅ | ✅ | ❌ | ✅ | ❌ |
| **View Student Section Timetable** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Export Timetable (PDF / Excel / CSV)** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **View Audit Logs & Security Trails** | ✅ | ✅ | ❌ | ❌ | ❌ |

---

## 11. Analytics, Search & Multi-Format Export Engine

### 11.1 Omni-Search Engine (`/api/v1/search`)
- Intelligent search endpoint that auto-classifies user search strings:
  - If query matches a faculty name $\rightarrow$ returns teacher schedule.
  - If query matches a room code (e.g., `LAB-102`, `LH-201`) $\rightarrow$ returns room occupancy grid.
  - If query matches a section (e.g., `CSE-A`) $\rightarrow$ returns section timetable.
  - If query matches a subject code (e.g., `CS301`) $\rightarrow$ returns all time slots when that course is taught.

### 11.2 Analytics & Utilization Hub
- **Room Utilization Metrics**: Computes $\frac{\text{Occupied Slots}}{\text{Total Available Slots}} \times 100\%$ per classroom and lab.
- **Faculty Workload Distribution**: Visualizes assigned teaching hours per week versus maximum contractual hours using Recharts.
- **Conflict Hotspots**: Analyzes peak demand hours (e.g., Wednesday 10:00 AM) to aid institutional capacity planning.

### 11.3 Multi-Format Export Pipeline
- **Client-Side PDF (`jspdf`)**: Generates vector-sharp, print-ready weekly schedules formatted by section or faculty.
- **Excel Spreadsheet (`xlsx`)**: Generates multi-tab workbooks containing department schedules, room matrices, and assignment sheets.
- **Direct Print (`react-to-print`)**: Applies custom `@media print` CSS rules, stripping sidebars and navbars for clean paper printing.

---

## 12. Environment Configuration & Deployment Guide

### 12.1 Environment Variable Configuration

#### Root / Backend Configuration (`backend/.env`)
```env
# Backend Server
PORT=8000
HOST=127.0.0.1
ENVIRONMENT=development
ALLOWED_ORIGINS=http://localhost:3000

# Supabase Credentials
SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOi...
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOi...

# Database Direct Connection (PostgreSQL)
DATABASE_URL=postgresql://postgres:PASSWORD@db.YOUR_PROJECT_ID.supabase.co:5432/postgres
SECRET_KEY=your-super-secret-jwt-key
```

#### Frontend Configuration (`frontend/.env.local`)
```env
NEXT_PUBLIC_SUPABASE_URL=https://YOUR_PROJECT_ID.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJhbGciOi...
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### 12.2 Development Execution Commands

#### Starting the FastAPI Backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### Starting the Next.js Frontend
```bash
cd frontend
npm install
npm run dev
```

### 12.3 Docker Compose Multi-Container Deployment
```bash
docker compose up --build
```
- **Frontend Container**: Accessible at `http://localhost:3000`
- **Backend API Container**: Accessible at `http://localhost:8000`
- **Swagger Documentation**: Accessible at `http://localhost:8000/api/docs`

---

*Document generated and maintained for the AI-Powered College Timetable Management System (ATT).*
