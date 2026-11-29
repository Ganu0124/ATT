# ATT 2.0: Project Architecture & Codebase Inspection Report
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Date**: November 2026  
**Status**: Phase 1 Complete (System Inspected, Implementation Roadmap Established)  

---

## 1. Executive Summary

This document provides a comprehensive technical audit of the **Automatic Timetable Generator (ATT)** codebase for **Amrita Vishwa Vidyapeetham, Mysuru Campus**. The existing repository is a modern, modular, full-stack application composed of a **Next.js 16 (React 19) TypeScript frontend**, a **FastAPI 0.115 Python backend**, a **PostgreSQL database hosted on Supabase**, and an initial **two-stage AI scheduling engine (CSP Backtracking + Genetic Algorithm)**.

The audit was conducted strictly against the 20 parts of the Master Development Prompt to establish the current implementation state, identify bugs and environmental limitations, catalog dataset discrepancies, and outline the multi-phase roadmap for ATT 2.0.

---

## 2. Technology Stack & Framework Inventory

| Dimension | Selected Technology | Version | Location / Config |
| :--- | :--- | :--- | :--- |
| **Frontend Framework** | Next.js (App Router) | `16.3.0` | `frontend/` (`package.json`, `next.config.ts`) |
| **Frontend Language** | TypeScript | `^5` (Strict Mode) | `frontend/tsconfig.json` (0 type errors) |
| **UI Library & Styling** | React 19, Tailwind CSS v4 | `19.2.8`, `^4.0` | `frontend/app/globals.css` |
| **State & Data Caching** | Zustand, TanStack React Query | `^5.0.14`, `^5.101.4` | `frontend/store/`, `components/providers.tsx` |
| **Drag & Drop Engine** | `@dnd-kit` (Core, Sortable, Utilities) | `^6.3.1`, `^10.0.0` | `frontend/app/dashboard/timetable/page.tsx` |
| **Data Visualization** | Recharts, Lucide React | `^3.10.1`, `^1.28.0` | `frontend/app/dashboard/analytics/page.tsx` |
| **Client Export Suite** | jsPDF, xlsx, react-to-print | `^4.2.1`, `^0.18.5` | `frontend/app/dashboard/timetable/page.tsx` |
| **Backend Framework** | FastAPI (ASGI with Uvicorn) | `0.115.0`, `0.30.6` | `backend/app/main.py` |
| **Backend Language** | Python | 3.11 / 3.12 | `backend/pyproject.toml`, `requirements.txt` |
| **Database ORM / Client** | SQLAlchemy 2.0 (Async) + PostgREST httpx | `2.0.35`, `0.27.2` | `backend/app/core/database.py`, `supabase_client.py` |
| **Frontend Database ORM**| Prisma (Schema & Client) | `5.x` | `prisma/schema.prisma` |
| **Database Server** | PostgreSQL 15 on Supabase | `15.x` | `db.azoiygfwfipcyceyxgkq.supabase.co` |
| **Authentication System** | Supabase Auth (JWT HS256) + RBAC | `2.112.1` / `python-jose` | `frontend/store/auth.ts`, `backend/app/core/security.py` |
| **Realtime Sync** | Supabase Realtime (WebSocket CDC) | Supabase Channels | `frontend/hooks/useRealtime.ts` |
| **Scheduling Engine** | Custom CSP Solver + Genetic Algorithm | Custom Python | `backend/app/core/ai/` |
| **Containerization** | Docker, Docker Compose | Compose v3.9 | `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile` |
| **CI/CD Automation** | GitHub Actions | Workflows | `.github/workflows/ci.yml` |

---

## 3. Database Architecture & Table Analysis

The database is built on **Supabase PostgreSQL** and contains **21 core relational tables**. The primary DDL is codified in `scripts/supabase_migration.sql` with companion auth and admin setup scripts (`scripts/supabase_auth_migration.sql`, `scripts/supabase_admin_setup.sql`).

### 3.1 The 21 Relational Tables

1. `departments` — Academic departments (Computer Science, Visual Media, Management & Commerce, Sciences, Mathematics, Languages, Business). Foreign key to `profiles.id` for HOD.
2. `programs` — Degree programs (BCA, MCA, B.Sc., BBA, B.Com, MBA, Ph.D.). References `departments.id`.
3. `time_slots` — Institutional period grid (slots 1–8/9) with start/end times and break indicators.
4. `rooms` — Physical classrooms and laboratories with capacity, type, building, floor, and equipment flags (`has_projector`, `has_ac`, `has_smart_board`).
5. `elective_groups` — Container for elective course groupings per academic year and semester.
6. `profiles` — User account records linked to Supabase `auth.users` with roles: `super_admin`, `admin`, `hod`, `faculty`, `student`.
7. `faculty_details` — Extended faculty credentials, designations, max weekly teaching hours (default 18), and max consecutive classes (default 3). References `profiles.id`.
8. `faculty_availability` — Day-wise and slot-wise availability matrix. References `profiles.id` and `time_slots.id`.
9. `faculty_leaves` — Approved and pending leave requests with date ranges and approver references.
10. `subjects` — Course catalogue with codes, credits, weekly hours, subject type (`theory`, `laboratory`, `elective`, `tutorial`), and department reference.
11. `elective_group_subjects` — Join table mapping elective subjects to elective groups.
12. `sections` — Student cohorts (e.g., BCA Sem 1 Sec A) with student count/strength and class teacher reference. References `programs.id`.
13. `student_enrollments` — Student mappings to specific sections and academic years.
14. `subject_assignments` — Official teaching assignments linking faculty, subject, section, and semester.
15. `timetable_versions` — Versioned timetable containers tracking status (`draft`, `published`, `archived`), fitness score, and generation parameters.
16. `timetable_entries` — Individual scheduled cells mapping version, section, subject assignment, room, day, time slot, and 2-hour lab session metadata.
17. `attendance` — Student class attendance tracking per timetable entry and date.
18. `conflicts` — Automated conflict records recording colliding entries, conflict type (`faculty`, `room`, `section`, `lab_continuity`), severity, and resolution status.
19. `notifications` — Role-targeted alerts and system messages.
20. `admin_activity` — Audit log of administrative operations across the management console.
21. `audit_logs` — Entity-level mutation change logs with old/new JSON state payloads, IP addresses, and user agents.

### 3.2 Foreign-Key Relationships & Entity Diagram

The entity relationships are fully visualized in `ATT.png`:
```
departments (id) ──< programs (department_id) ──< sections (program_id)
      │                                                │
      ├──< subjects (department_id)                    │
      │         │                                      │
      │         └──< subject_assignments (subject_id, section_id, faculty_id)
      │                                                │
      └──< profiles (department_id)                    ├──< student_enrollments (section_id)
                │                                      │
                ├──< faculty_details (profile_id)      │
                ├──< faculty_availability (faculty_id) └──< timetable_entries (subject_assignment_id, section_id, room_id, slot_id)
                └──< faculty_leaves (faculty_id)                     │
                                                                     ├──> rooms (id)
                                                                     ├──> time_slots (id)
                                                                     └──> timetable_versions (id)
```

---

## 4. Existing Timetable Generation Engine (AI Architecture)

The generation logic is implemented in `backend/app/core/ai/`:

### 4.1 Constraint Satisfaction Problem (CSP) Solver (`csp_solver.py`)
- **Search Paradigm**: Backtracking search with forward checking and arc consistency.
- **Enforced Constraints**:
  - H1: No faculty double-booking across sections.
  - H2: No room double-booking across sections.
  - H3: No section double-booking across subjects.
  - H4: Faculty availability matrix check.
  - H5: Room capacity $\ge$ section student strength.
  - H6: Laboratory subjects strictly allocated to laboratory-designated rooms.
  - H7: Continuous 2-hour laboratory block scheduling (slots $(i, i+1)$ on the same day in the same lab).

### 4.2 Genetic Algorithm (`genetic_algorithm.py`)
- **Chromosome Representation**: Sequence of assigned class genes (`Assignment` objects).
- **Genetic Operators**:
  - Uniform / two-point crossover.
  - Random slot and room mutation.
- **Fitness Evaluation**:
  - Perfect base score = $1000.0$.
  - Hard constraint violation penalty = $-1000.0$ per conflict.
  - Soft constraint violation penalty = $-10.0$ (e.g., consecutive class overload $>3$, room preference deviation).

### 4.3 Google OR-Tools CP-SAT Evaluation (Part 6 Requirement)
The existing custom Python backtracking solver functions well for small test instances ($\le 10$ sections, $\le 30$ assignments). However, when scaled to the **Amrita Mysuru campus dataset** (114 faculty, 179 subjects, 45 sections, 56 rooms, and 2,000+ students):
- Pure Python backtracking search can suffer from combinatorial explosion and deep recursion limits.
- **Recommendation**: Upgrade the core scheduling engine to **Google OR-Tools CP-SAT** (Constraint Programming - Satisfiability). CP-SAT features SAT-based clause learning, interval variables for 2-hour lab blocks, parallel search across CPU cores, and mathematical optimality bounds. The custom GA can be retained as a secondary multi-objective local search optimizer.

---

## 5. API Endpoints Inventory (`backend/app/api/v1/`)

| Module | Base Path | Endpoints & Methods | Responsibility |
| :--- | :--- | :--- | :--- |
| **Auth** | `/auth` | `GET /me`, `PATCH /me` | User session profile & credentials |
| **Departments** | `/departments` | `GET /`, `POST /`, `PUT /{id}`, `DELETE /{id}` | Academic department management |
| **Programs** | `/programs` | `GET /`, `POST /`, `PUT /{id}`, `DELETE /{id}` | Degree program configurations |
| **Sections** | `/sections` | `GET /`, `POST /`, `PUT /{id}`, `DELETE /{id}` | Cohort and student group rosters |
| **Rooms** | `/rooms` | `GET /`, `POST /`, `PUT /{id}`, `DELETE /{id}` | Room inventory and basic flags |
| **Subjects** | `/subjects` | `GET /`, `POST /`, `PUT /{id}`, `DELETE /{id}` | Course catalog and weekly hours |
| **Faculty** | `/faculty` | `GET /availability`, `POST /availability`, `GET /leaves/my`, `POST /leaves`, `PATCH /leaves/{id}`, `GET /assignments/list`, `POST /assignments`, `GET /{id}` | Faculty details, leaves, availability & assignments |
| **Timetable** | `/timetable` | `POST /generate`, `GET /versions`, `GET /versions/{id}/entries`, `PATCH /entries/{id}/move`, `PATCH /versions/{id}/publish`, `GET /versions/{id}/conflicts`, `GET /faculty/{id}/weekly` | AI generation, slot move, publishing & conflicts |
| **Search** | `/search` | `GET /` | Smart entity search with auto-detection |
| **Analytics** | `/analytics` | `GET /dashboard`, `GET /stats`, `GET /faculty-workload`, `GET /room-utilization`, `GET /timetable-conflicts` | Live charts and utilization stats |
| **Notifications**| `/notifications`| `PATCH /{id}/read`, `PATCH /read-all` | User and admin notifications |
| **Attendance** | `/attendance` | `GET /student/{id}`, `GET /section/{id}`, `GET /stats` | Class attendance recording |
| **Audit** | `/audit` | `GET /logs` | System security audit trail |
| **Export** | `/export` | `GET /timetable/csv`, `GET /departments` | Server-side data export |
| **Import** | `/import` | `POST /departments`, `POST /rooms` | Bulk data ingestion |

---

## 6. Frontend UI Components & Architecture

The frontend is organized under Next.js 16 App Router:
- **Root Layout & Providers**: `app/layout.tsx`, `components/providers.tsx` (React Query client, Toaster, Theme Provider).
- **Navigation**: `components/layout/Sidebar.tsx` (role-filtered navigation with Administrator / Standard User badges), `components/layout/Header.tsx` (search bar, notification popover, profile dropdown).
- **Main Views**:
  - `app/dashboard/page.tsx` — Executive metrics, conflict alerts, quick actions, weekly overview.
  - `app/dashboard/timetable/page.tsx` — Interactive timetable grid with `@dnd-kit` drag-and-drop, export buttons (PDF, XLSX, CSV, Print), section/faculty/room view toggles.
  - `app/dashboard/search/page.tsx` — Smart global search with automatic entity classification.
  - `app/dashboard/analytics/page.tsx` — Recharts workload bars, room utilization gauges, conflict timelines.
  - `app/dashboard/admin/rooms/page.tsx` — Basic room table with add/delete modal.
  - `app/dashboard/admin/faculty/page.tsx`, `departments/page.tsx`, `subjects/page.tsx`, `sections/page.tsx`, `assignments/page.tsx`, `audit/page.tsx`.

---

## 7. Dataset Inspection: Three CSV Sets

The repository contains three distinct CSV collections:

1. **`d:\ATT\dataset\` (21 CSV files)**:
   - Contains 21 CSVs with simplified relational schemas (e.g., `rooms.csv` has 5 columns: `id, room_code, building, capacity, room_type`).
   - Sized for quick relational mockups (30 rooms, 30 profiles, 78 subjects, 40 sections).
2. **`d:\ATT\supabase_sample_data\` (21 CSV files)**:
   - Contains 21 CSVs strictly conforming to the PostgreSQL Supabase DDL schema in `scripts/supabase_migration.sql` (e.g., `rooms.csv` has 13 columns including `has_projector`, `has_ac`, `has_smart_board`, `created_at`, `updated_at`).
   - Includes `IMPORT_ORDER.txt` specifying the foreign-key safe import sequence (1 to 21).
   - Embedded directly into `frontend/lib/sample-data.ts` (1,357 records) to enable seamless offline fallback.
3. **`d:\ATT\amrita_mysuru_testing_dataset\` (31 CSV files across 9 subdirectories)**:
   - Complete, partitioned benchmark dataset created by `scripts/generate_amrita_dataset.py`.
   - Contains explicit provenance tags: `OFFICIAL_VERIFIED` (real Amrita Mysuru faculty, HODs, schools, departments, and facilities) vs `SYNTHETIC_TEST_DATA`.
   - Formatted for three test scale profiles:
     - Small: 20 Faculty, 40 Subjects, 10 Sections, 15 Classrooms, 5 Labs.
     - Medium: 50 Faculty, 100 Subjects, 25 Sections, 30 Classrooms, 10 Labs.
     - Large: 114 Faculty, 179 Subjects, 45 Sections, 56 Classrooms, 14 Labs.

---

## 8. Critical Environmental Findings & Existing Errors

During the Phase 1 inspection, the following critical issues and gaps were identified:

### 8.1 Campus Blueprint Photographs Status
- **Finding**: Part 3 of the prompt refers to three supplied blueprint photographs (Department of Computer Science, Department of Visual Communication, and Block 1 campus floor directory).
- **Current Workspace State**: An exhaustive scan of `d:\ATT` confirmed that only `ATT.png` (Database ER Diagram) is currently in the repository. No camera photographs or image scans of floor plans were found in the folder.
- **Remediation**: The user will be asked to confirm the location of these 3 photographs or provide them. In the interim, the physical room and lab definitions already codified in `amrita_mysuru_testing_dataset/03_infrastructure/` (rooms, labs, facilities) provide an authentic Amrita Mysuru baseline that can be used for initial structured verification.

### 8.2 Windows Application Control (AppLocker) on Portable Python
- **Finding**: Executing `backend\.venv\Scripts\python.exe` triggered an `ImportError: DLL load failed while importing _overlapped: An Application Control policy has blocked this file.`
- **Root Cause**: The virtual environment `.venv` was configured to use a portable Python distribution at `D:\ATT\python\cpython-3.11.15-windows-x86_64-none`. Windows AppLocker policy restricts loading native binary `.pyd` libraries from custom directory paths.
- **Verification**: The system Python at `C:\Users\GANESH\AppData\Local\Programs\Python\Python312\python.exe` (Python 3.12.10) is fully approved by system policies and executes `asyncio` and standard modules without error.
- **Remediation**: Configure backend executions and virtual environment tooling to bind to the trusted system Python 3.12 interpreter.

### 8.3 TypeScript Typecheck Health
- **Finding**: Executed `npx tsc --noEmit` inside `frontend/`.
- **Result**: **0 type errors**. The TypeScript codebase is completely type-safe and compiles cleanly.

### 8.4 Security Hygiene: Service-Role Key in Frontend `.env.local`
- **Finding**: `frontend/.env.local` contains `SUPABASE_SERVICE_ROLE_KEY`.
- **Risk**: While Next.js does not expose variables without `NEXT_PUBLIC_` to the client bundle, maintaining the master administrative secret in frontend configuration is contrary to security best practices.
- **Remediation**: Remove `SUPABASE_SERVICE_ROLE_KEY` from frontend config and ensure it is exclusively accessible by the backend server.

### 8.5 Room Schema Expansion Requirements
- **Finding**: The existing `rooms` table in `scripts/supabase_migration.sql` lacks:
  - Department ownership / affinity (`department_id`).
  - Specialized room classification matching Part 3 (General Classroom, Computer Lab, Specialized Lab, Faculty Room, Department Office, Common Room, Store Room, Administrative Office).
  - Granular facilities description or JSON equipment spec.
  - Structured floor-level directory indexing for Block 1 (Ground Floor, 1st, 2nd, 3rd Floor).
- **Remediation**: Design an additive SQL migration to extend `rooms` without breaking existing relationships or primary keys.

### 8.6 Frontend Room Management & Infrastructure UI
- **Finding**: `frontend/app/dashboard/admin/rooms/page.tsx` is currently a simple table. It lacks:
  - The dedicated 4-floor directory view (Ground Floor, 1st Floor, 2nd Floor, 3rd Floor).
  - Building/Block 1 selection.
  - Dynamic capacity and availability badges.
  - Direct classroom number display inside timetable grid cells.

---

## 9. Comprehensive Multi-Phase Implementation Plan

Based on the inspection, the remaining phases will be executed in strict sequence:

```
[Phase 1: Inspection & Analysis] (COMPLETED)
       │
       ▼
[Phase 2: Database Schema & Migration Planning] ─── Validate all 21 tables & prepare additive schema for rooms
       │
       ▼
[Phase 3: CSV Dataset Validation & Import Order] ─── Compare dataset/ vs supabase_sample_data/ vs amrita dataset
       │
       ▼
[Phase 4: Campus Blueprint Analysis & Room Extraction] ─── Process blueprint images (or verified Amrita rooms)
       │
       ▼
[Phase 5: Campus Room Inventory Verification] ─── Generate campus_room_inventory.csv & floor directories
       │
       ▼
[Phase 6: Database Room Integration] ─── Execute approved migration and seed verified campus rooms
       │
       ▼
[Phase 7: Academic Data Integration] ─── Link faculty availability, sections, programs, and departments
       │
       ▼
[Phase 8-10: Intelligent Timetable Engine] ─── Implement Google OR-Tools CP-SAT with 12 Hard & 10 Soft constraints
       │
       ▼
[Phase 11-14: UI/UX Modules] ─── Build Campus Floor Directory page, upgrade Timetable Grid, Conflicts & Dashboard
       │
       ▼
[Phase 15-18: Verification & Automated Testing] ─── Run benchmark test suite (100 to 2,000 students), export tests
       │
       ▼
[Phase 19-20: Final Integration & Acceptance] ─── Documentation, build verification, and release sign-off
```

---

## 10. Conclusion & Request for Approval

Phase 1 inspection is complete. The system architecture, database structure, and codebase health have been thoroughly audited without modifying the database or removing existing features. 

We are ready to proceed to **Phase 2 (Database Schema Analysis & Room Migration Planning)** upon user approval.
