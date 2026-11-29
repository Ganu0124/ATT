# ATT 2.0: FINAL SYSTEM ARCHITECTURE SPECIFICATION
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Branch:** `release/att-2.0`  
**Base Commit:** `0dea6eabab9bf731e5617e4b3da535b4a1dca28f`  
**Document ID:** `03_FINAL_ARCHITECTURE.md`  
**Architectural Standard:** C4 Model & Zero-Trust Defense-in-Depth  
**Date:** November 2026  

---

## 1. HIGH-LEVEL SYSTEM TOPOLOGY

ATT 2.0 is an enterprise-grade academic scheduling platform designed to automate and optimize the creation, conflict management, review, and publication of master timetables.

```mermaid
flowchart TD
    subgraph ClientLayer ["Client Layer (Web & Mobile)"]
        Browser["Modern Browser / Mobile Device"]
        AdminUI["Academic Admin Console"]
        HODUI["HOD Approval Dashboard"]
        FacultyUI["Faculty Personal Portal"]
        StudentUI["Student Cohort Schedule"]
    end

    subgraph EdgeLayer ["Edge & Reverse Proxy"]
        ReverseProxy["Caddy / Nginx Reverse Proxy\n(TLS 1.3, Let's Encrypt, Gzip)"]
    end

    subgraph AppLayer ["Application Tier"]
        NextJS["Next.js 16.3 Frontend\n(React 19, TypeScript, SSR, dnd-kit)"]
        FastAPI["FastAPI 0.165 Backend\n(Python 3.12, Pydantic, REST API)"]
        Engine["Hybrid Timetable Engine\n(CSP + GA + LS + AM)"]
    end

    subgraph DataLayer ["Persistence Tier"]
        PostgreSQL["Supabase PostgreSQL Cloud DB\n(21 Relational Tables, RLS Enabled)"]
        LocalSQLite["Operational Local SQLite DB\n(att.db, 30 Tables, WAL Mode)"]
        Backups["Encrypted Backup Storage\n(SHA256 Verified Snapshots)"]
    end

    Browser --> ReverseProxy
    AdminUI --> ReverseProxy
    HODUI --> ReverseProxy
    FacultyUI --> ReverseProxy
    StudentUI --> ReverseProxy

    ReverseProxy --> NextJS
    ReverseProxy --> FastAPI

    NextJS <--> FastAPI
    FastAPI --> Engine
    FastAPI --> PostgreSQL
    FastAPI -.->|Offline Failover| LocalSQLite
    LocalSQLite --> Backups
```

---

## 2. HYBRID TIMETABLE GENERATION ENGINE ARCHITECTURE

The generation engine utilizes a four-phase hybrid pipeline designed to ensure mathematical feasibility followed by pedagogical quality optimization:

```mermaid
flowchart LR
    subgraph Inputs ["Academic Constraints"]
        Curriculum["Courses & Credits"]
        FacultyAvail["Faculty Workload & Availability"]
        RoomCaps["Room Types & Equipment"]
        Sections["Student Cohorts & Batches"]
    end

    subgraph Phase1 ["Phase 1: CSP Feasibility"]
        MRV["Minimum Remaining Values"]
        LCV["Dynamic Least Constraining Value"]
        ForwardCheck["Forward Checking & Domain Pruning"]
    end

    subgraph Phase2 ["Phase 2: GA Optimization"]
        Population["Pop Size: 30 Chromosomes"]
        Selection["Tournament Selection (k=3)"]
        AdaptiveMut["Adaptive Mutation & Elitism"]
    end

    subgraph Phase3 ["Phase 3: Local Search"]
        Neighborhood["2-Opt Slot Exchange"]
        HillClimbing["Strict Hard-Valid Move Acceptance"]
    end

    subgraph Phase4 ["Phase 4: Room Allocation"]
        EquipmentMatch["Specialized Lab & Equipment Match"]
        TravelMin["Inter-Floor Transition Minimization"]
    end

    Inputs --> Phase1
    Phase1 -->|Zero Hard Violations Chromosome| Phase2
    Phase2 -->|High-Fitness Population| Phase3
    Phase3 -->|Refined Schedule| Phase4
    Phase4 --> Output["Validated Conflict-Free Timetable\n(Fitness: 75.47%, H=0)"]
```

---

## 3. ZERO-TRUST AUTHENTICATION & RBAC BOUNDARIES

Access control is enforced via cryptographic JSON Web Tokens (HMAC-SHA256) with strict role boundaries:

```mermaid
flowchart TD
    Request["Incoming API Request"] --> AuthHeader{"Authorization Header\nBearer Token Present?"}
    AuthHeader -- No --> Ret401["HTTP 401 Unauthorized"]
    AuthHeader -- Yes --> SigCheck{"Cryptographic JWT\nSignature & Exp Valid?"}
    SigCheck -- No --> Ret401
    SigCheck -- Yes --> RoleExtract["Extract User ID & Role Claim"]

    RoleExtract --> RoleRouter{"Role Classification"}
    RoleRouter -- student --> StudentScope["Student Scope:\nView Own Section Schedule\nView Own Attendance"]
    RoleRouter -- faculty --> FacultyScope["Faculty Scope:\nView Personal Schedule\nSubmit Leave & Preferences"]
    RoleRouter -- hod --> HODScope["HOD Scope:\nReview Dept Schedules\nApprove / Reject Timetables"]
    RoleRouter -- admin --> AdminScope["Admin Scope:\nGenerate Timetables\nAuto-Repair & Room Allocation"]
    RoleRouter -- super_admin --> SuperScope["Super Admin Scope:\nUser Management & RBAC\nSystem Audit Logs"]

    StudentScope -.->|Attempt Admin Action| Ret403["HTTP 403 Forbidden"]
    FacultyScope -.->|Attempt Modification| Ret403
    AdminScope -.->|Attempt Super Action| Ret403
```

---

## 4. TIMETABLE LIFECYCLE STATE MACHINE

The formal progression of timetable versions guarantees auditability and prevents premature publication:

```mermaid
stateDiagram-v2
    [*] --> DRAFT: Admin Generates or Imports
    DRAFT --> DRAFT: Interactive Drag-and-Drop / Auto-Repair
    DRAFT --> SUBMITTED: Admin Submits for Departmental Review
    SUBMITTED --> UNDER_REVIEW: HOD Opens Review Console
    UNDER_REVIEW --> DRAFT: HOD Rejects with Feedback Reason
    UNDER_REVIEW --> APPROVED: HOD Formally Approves
    APPROVED --> PUBLISHED: Admin Issues Official Publication
    PUBLISHED --> ARCHIVED: Superceded by New Academic Term
    ARCHIVED --> [*]
```

---

## 5. REPRODUCIBILITY & OPERATIONAL CHARACTERISTICS

- **Deterministic Seeding:** Engine execution with fixed seed (`seed=42`) guarantees 100% bit-for-bit identical schedules across multiple runs.
- **Fail-Safe Offline Persistence:** When remote cloud connectivity is interrupted, the backend engages local operational SQLite repository (`att.db`) to ensure academic continuity without administrative disruption.
- **Audited Non-Repudiation:** Every state transition, schedule modification, and leave decision records user ID, IP address, timestamp, and pre/post JSON delta snapshots in immutable audit tables.
