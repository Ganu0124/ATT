# ATT 2.0: Timetable Engine Architecture
## Amrita Vishwa Vidyapeetham, Mysuru Campus
**Project Path:** `D:\ATT`  
**Phase:** 3 of 7 — Intelligent Timetable Generation Engine  
**Document Status:** Complete & Verified  

---

### 1. Executive Summary

The **ATT 2.0 Timetable Generation Engine** is an enterprise-grade academic scheduling platform designed specifically for Amrita Vishwa Vidyapeetham, Mysuru Campus. It solves the multi-dimensional, NP-hard academic course timetabling problem by integrating a **two-stage hybrid AI optimization architecture**:

1. **Stage 1: Constraint Satisfaction Problem (CSP) Solver**: Uses systematic backtracking search enhanced with **Minimum Remaining Values (MRV)** variable ordering, **Least Constraining Value (LCV)** value ordering, and **Forward Checking** to produce an initial feasible assignment satisfying all 20 institutional Hard Constraints (H1–H20).
2. **Stage 2: Genetic Algorithm (GA) Optimizer**: Uses evolutionary heuristics with **elitism**, **tournament selection**, **structure-preserving crossover**, and **conflict-repairing mutations** to optimize the schedule across 14 academic and campus infrastructure Soft Constraints (S1–S14).
3. **Decoupled Verification Layer**: An independent **TimetableValidator** audits any generated or manually edited timetable against all constraint rules without relying on internal solver state.

---

### 2. High-Level Architectural Diagram

```mermaid
flowchart TD
    subgraph Data Layer
        A1[(Supabase PostgreSQL / REST)] --> B[InputDataLoader]
        A2[supabase_sample_data/ CSVs] --> B
        A3[campus_room_inventory.csv - 77 Spaces] --> B
    end

    subgraph Pre-Flight Diagnostics
        B --> C[DiagnosticEngine]
        C -- Check Saturation & Starvation --> D{Feasible?}
        D -- No --> E[Return Actionable Bottleneck Diagnostics]
        D -- Yes --> F[RoomAllocator - Home Room Mapping]
    end

    subgraph Hybrid AI Core
        F --> G[Enhanced CSP Solver]
        G -- MRV + Forward Checking + 2h Lab Blocks --> H[Conflict-Free Seed Schedule]
        H --> I[Enhanced Genetic Algorithm]
        I -- Elitism + Crossover + Conflict Repair --> J[Optimized Timetable Schedule]
    end

    subgraph Verification & Export
        J --> K[Independent TimetableValidator]
        K -- Audit H1-H20 & S1-S14 --> L[ValidationReport]
        L --> M[FastAPI Endpoints: /generate, /validate, /repair]
        M --> N[Next.js Frontend: Dashboard Grid with Room Display]
    end
```

---

### 3. Component Breakdown

The engine is located under `backend/app/services/timetable_engine/`:

| Module | Role & Responsibilities | Key Classes / Functions |
|---|---|---|
| `models.py` | Typed dataclasses and enumerations for all timetable entities, violations, and generation configurations. | `Assignment`, `SessionRequirement`, `RoomInfo`, `TimeSlotInfo`, `FacultyInfo`, `SectionInfo`, `ConstraintViolation`, `ValidationReport`, `GenerationConfig`, `GenerationResult` |
| `input_loader.py` | Data normalization pipeline loading from Supabase REST client, CSV datasets, or memory mocks. | `InputDataLoader.load_from_csv()`, `load_from_supabase_rest()` |
| `hard_constraints.py` | Comprehensive zero-tolerance checkers for all 20 institutional hard constraints. | `HardConstraintChecker.check_all()` |
| `soft_constraints.py` | Configurable evaluation engine calculating weighted penalties across S1–S14 with normalized 0–100 scoring. | `SoftConstraintEvaluator.evaluate()` |
| `room_allocator.py` | Physical campus space allocator incorporating Block 1 Floors 0–3, capacities, and specialized labs. | `RoomAllocator.get_suitable_rooms()`, `assign_home_rooms()` |
| `csp_solver.py` | Enhanced backtracking search with Forward Checking, MRV, LCV, and strict 2-hour continuous lab blocks. | `EnhancedCSPSolver.solve()` |
| `genetic_algorithm.py` | Evolutionary optimization engine with elitism, tournament selection, and synchronized lab block mutation. | `EnhancedGeneticAlgorithm.optimize()` |
| `validator.py` | Independent auditing layer that checks any schedule against all rules without solver dependency. | `TimetableValidator.validate()` |
| `explanations.py` | Root-cause diagnostic engine detecting workload overload, lab starvation, and section oversaturation. | `DiagnosticEngine.analyze_feasibility()` |
| `engine.py` | High-level orchestrator supporting Full, Department, Section, and Partial Repair modes. | `TimetableEngine.generate()`, `TimetableEngine.repair()` |

---

### 4. Generation Modes Supported

1. **Full Campus Mode (`GenerationMode.FULL`)**:
   - Schedules all departments, programs, and sections institution-wide across all active classrooms and labs.
2. **Department Mode (`GenerationMode.DEPARTMENT`)**:
   - Generates schedules restricted to a specific department (e.g., Department of Computer Science or Visual Communication).
3. **Section Mode (`GenerationMode.SECTION`)**:
   - Targeted generation for a subset of sections without perturbing other schedules.
4. **Partial Repair Mode (`GenerationMode.REPAIR`)**:
   - Takes an existing schedule with conflicts, locks all non-conflicting assignments, and re-solves only the colliding sessions using CSP and GA.

---

### 5. Architectural Quality Attributes

- **Zero-Dependency Core**: Developed in standard Python 3.12 (`csv`, `json`, `dataclasses`, `time`, `copy`, `random`, `math`, `enum`) without requiring compiled native wheels that risk AppLocker DLL blocks.
- **Strict Decoupling**: Database access is fully isolated in `input_loader.py` and FastAPI route handlers. The core engine is 100% deterministic, testable offline, and pure Python.
- **Fail-Safe Diagnostics**: If academic requirements exceed physical infrastructure (e.g., faculty max hours or laboratory capacity), the engine identifies the exact bottleneck before spending compute cycles.
