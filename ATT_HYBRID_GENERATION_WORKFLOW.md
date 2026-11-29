# ATT 2.0: Hybrid Timetable Generation Workflow
## Amrita Vishwa Vidyapeetham, Mysuru Campus
**Project Path:** `D:\ATT`  
**Phase:** 3 of 7 — Intelligent Timetable Generation Engine  
**Orchestration Module:** `backend/app/services/timetable_engine/engine.py`  

---

### 1. The Two-Stage Hybrid Optimization Rationale

Academic course timetabling is a notoriously NP-hard combinatorial optimization problem. Traditional approaches fall into two categories, each with distinct trade-offs:

1. **Pure Constraint Programming (CP / CSP)**:
   - *Strengths*: Highly effective at pruning search spaces and finding feasible solutions satisfying hard constraints.
   - *Weaknesses*: Poor at continuous objective optimization; struggles to find human-preferred, pedagogically balanced soft solutions without expensive branch-and-bound enumeration.
2. **Pure Meta-heuristics (Genetic Algorithms, Simulated Annealing)**:
   - *Strengths*: Exceptional at exploring non-linear solution spaces and balancing multi-objective trade-offs.
   - *Weaknesses*: Frequently get trapped in infeasible basins with persistent minor constraint violations (e.g. 1 faculty double-booking).

**The ATT 2.0 Solution**: A staged hybrid architecture where CSP generates a mathematically provable, conflict-free seed ($0$ hard violations), and an enhanced Genetic Algorithm explores the feasible neighborhood to maximize soft criteria.

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Academic Admin
    participant API as FastAPI Router
    participant Loader as InputDataLoader
    participant Diag as DiagnosticEngine
    participant CSP as EnhancedCSPSolver
    participant GA as EnhancedGeneticAlgorithm
    participant Val as TimetableValidator
    participant DB as Supabase PostgreSQL

    Admin->>API: POST /timetable/generate (academic_year, semester, params)
    API->>Loader: Ingest academic data (DB / CSV fallback)
    Loader-->>API: (SessionReqs, Rooms, Slots, Faculty, Sections, Subjects)
    API->>Diag: Analyze feasibility & capacity limits
    Diag-->>API: Feasibility verified (0 bottlenecks)
    API->>CSP: solve() using MRV + Forward Checking + 2h Lab Blocks
    CSP-->>API: Feasible seed schedule (0 Hard Violations)
    API->>GA: optimize(seed_assignments, generations, pop_size)
    GA-->>API: Optimized schedule (Fitness: 76.6% - 95.0%)
    API->>Val: Independent audit (H1-H20 & S1-S14)
    Val-->>API: ValidationReport (is_valid=True, hard_violations=0)
    API->>DB: Persist timetable_versions & timetable_entries
    API-->>Admin: 200 OK (version_id, fitness_score, execution metrics)
```

---

### 2. Detailed End-to-End Execution Stages

#### Stage 1: Data Ingestion & Requirement Normalization
- `InputDataLoader` aggregates data across 6 core entities: `subjects`, `rooms`, `time_slots`, `profiles`, `sections`, and `subject_assignments`.
- Subjects with `hours_per_week = H` are expanded into atomic `SessionRequirement` records.
- Laboratory subjects (`subject_type = 'laboratory'`) are automatically paired into continuous 2-hour blocks:
  - $(H // 2)$ 2-hour blocks with `lab_slot_offset` values $0$ and $1$.
  - Leftover single hours (if $H$ is odd) are preserved as single lab units.

#### Stage 2: Pre-Flight Feasibility Diagnostics
Before burning CPU cycles, `DiagnosticEngine.analyze_feasibility()` checks:
- **Section Saturation**: Total section hours $\le$ active periods per week (e.g., $36$ hours).
- **Faculty Capacity**: Assigned hours $\le$ faculty contractual max hours ($16$–$18$ hrs/week).
- **Laboratory Starvation**: Required lab hours across all sections $\le$ total available slot-hours in campus labs.
- **Classroom Sizing**: Section strength $\le$ largest active classroom capacity.

#### Stage 3: CSP Search & Feasible Seeding
- Backtracking search explores candidate $(day, slot, room)$ assignments.
- Uses **Minimum Remaining Values (MRV)** to order the most constrained variables first.
- **Forward Checking** prunes impossible assignments from future variable domains.
- Produces a feasible seed schedule in $< 1.0$ second.

#### Stage 4: Evolutionary Soft Optimization (GA)
- Seeds initial population of $N$ chromosomes ($N = 30$–$50$).
- Evaluates fitness using weighted soft objectives:
  - Faculty rest gaps ($S1$)
  - Balanced daily hours ($S2$)
  - Spread of difficult core subjects ($S3, S5, S14$)
  - Student gap minimization ($S4$)
  - Afternoon practical sessions ($S6$)
  - Designated home room consistency ($S8$)
  - Floor jump minimization ($S9$)
- Runs for $G$ generations with elitism ($E=5$) and tournament selection ($k=3$).

#### Stage 5: Independent Auditing & Database Persistence
- `TimetableValidator` performs an unbiased post-hoc audit.
- Generates `ValidationReport` with violation breakdown.
- Batches and inserts records into `timetable_versions` and `timetable_entries`.
- Enriches responses with room codes (`CR-101`, `CL-101`), faculty names, and subject codes.
