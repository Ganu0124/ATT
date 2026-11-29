# ATT 2.0: Advanced Laboratory Optimization and Scheduling
## Amrita Vishwa Vidyapeetham, Mysuru Campus

**Document ID:** `ATT-DOC-P4-002`  
**Phase:** 4 of 7  
**Module:** `backend/app/services/timetable_engine/csp_solver.py`  
**Author:** Senior AI & Timetable Optimization Engineer  

---

### 1. Context and Problem Formulation

Laboratory courses in computer science and engineering programs (such as MCA, BCA, M.Tech AI, and B.Tech CSE) require continuous, unfragmented multi-hour blocks. Scheduling a 2-hour or 3-hour laboratory as disconnected single-hour sessions destroys instructional continuity, wastes setup time, and causes student disorientation.

Furthermore, laboratory sessions require specialized physical facilities (e.g., high-performance GPU workstations, dedicated network switches, or audio-visual media suites) and must not be interrupted by scheduled institutional breaks.

---

### 2. Configurable Lab Duration Architecture

Phase 4 introduces configurable laboratory durations ($L_d \in \{2, 3, 4\}$ hours) governed by atomic block bindings in `SessionRequirement`:

```python
@dataclass
class SessionRequirement:
    session_id: str
    assignment_id: str
    section_id: str
    faculty_id: str
    subject_id: str
    subject_type: str
    hours_per_week: int
    is_lab: bool = False
    lab_block_id: Optional[str] = None
    lab_slot_offset: int = 0      # 0 = 1st hour, 1 = 2nd hour, 2 = 3rd hour
    lab_duration: int = 2         # Configurable duration: 2h, 3h, 4h
```

#### 2.1 Atomic Block Decomposition
When an institutional laboratory requirement of $H$ hours is loaded:
- If $H$ is even (e.g., 2, 4), it is decomposed into continuous blocks of length $L_d = 2$ or $L_d = 3$.
- Each block shares a unique `lab_block_id`.
- Hour $k \in \{0, \dots, L_d - 1\}$ receives `lab_slot_offset = k`.

---

### 3. CSP Solver Continuous Multi-Period Constraint

During CSP backtracking search (`EnhancedCSPSolver`):

1. **Lead Hour Placement (Offset 0):**
   When the solver considers candidate slot $(day, slot)$ for lead hour `lab_slot_offset == 0`, it verifies that $L_d - 1$ consecutive non-break time slots exist immediately following $slot$ on the same day:
   $$\forall k \in \{1, \dots, L_d - 1\}, \quad \text{slot\_number}(s_k) = \text{slot\_number}(s_0) + k \land \neg\text{is\_break}(s_k)$$
   If the day ends or an institutional break intervenes, candidate $s_0$ is **pruned from the domain**.

2. **Subsequent Hour Binding (Offset $> 0$):**
   Once the lead hour is assigned to $(day, s_0, room)$, subsequent sessions for that `lab_block_id` have their domains **strictly reduced to exactly one deterministic value**:
   $$\text{Domain}(s_k) = \{(day, s_0 + k, room)\}$$
   This eliminates search branching for trailing lab hours, accelerating CSP convergence while guaranteeing 100% spatial and temporal continuity.

3. **Break Period Protection (Constraint H12):**
   Neither the lead hour nor any trailing hours can be scheduled on tea break (`ts_brk`) or lunch break (`ts_lunch`).

---

### 4. Afternoon Lab Scheduling Preference (Soft Constraint S6)

In addition to hard continuity constraints, academic best practice places practical laboratory exercises in afternoon sessions (after lunch), reserving morning slots for high-cognitive theory subjects. 

Soft constraint `S6_LAB_SESSION_AFTERNOON` evaluates every scheduled laboratory session:
- Laboratory starting at or after Period 5 (13:45 onwards): **Awarded full score**.
- Morning laboratory: Evaluated with soft penalty proportional to morning slot distance.

---

### 5. Verification and Benchmark Results

In `backend/tests/test_phase4_advanced.py`:
- `test_configurable_lab_duration_scheduling` verified a 3-hour continuous lab session across periods 1, 2, and 3.
- The solver guaranteed:
  - Identical day across all 3 hours: `monday`.
  - Identical physical room: `CL-101`.
  - Strictly consecutive slot numbers: $\Delta s = 1$.
  - Rejection of invalid starting slots lacking 2 trailing periods (e.g., Period 5 and 6).
