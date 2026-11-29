# ATT 2.0: Constraint Satisfaction Problem (CSP) Implementation
## Amrita Vishwa Vidyapeetham, Mysuru Campus
**Project Path:** `D:\ATT`  
**Phase:** 3 of 7 — Intelligent Timetable Generation Engine  
**Module:** `backend/app/services/timetable_engine/csp_solver.py`  

---

### 1. Mathematical Formulation

The academic timetabling problem is formulated as a finite-domain **Constraint Satisfaction Problem (CSP)** defined by the triple $(X, D, C)$:

#### Variables ($X$):
Each academic teaching unit is represented as an atomic session requirement:
$$X = \{x_1, x_2, \dots, x_N\}$$
where each $x_i$ represents a 1-hour session of subject $subj(x_i)$ taught by faculty $fac(x_i)$ to student section $sec(x_i)$.

For 2-hour continuous laboratory sessions, variables are grouped into pairs:
$$(x_{lab, 1}, x_{lab, 2})$$
with offset attributes $\text{offset}(x_{lab, 1}) = 0$ and $\text{offset}(x_{lab, 2}) = 1$.

#### Domains ($D$):
The domain of each variable $x_i$ is the Cartesian product of available days, active teaching time slots (excluding break periods), and viable rooms:
$$D(x_i) \subseteq D_{days} \times T_{active} \times R_{viable}(x_i)$$
where:
- $D_{days} = \{\text{Monday}, \text{Tuesday}, \text{Wednesday}, \text{Thursday}, \text{Friday}, \text{Saturday}\}$
- $T_{active} = \{t \in T \mid \text{is\_break}(t) = \text{False}\}$
- $R_{viable}(x_i) = \{r \in R \mid \text{capacity}(r) \ge \text{strength}(sec(x_i)) \land \text{type\_match}(r, x_i)\}$

#### Constraints ($C$):
All hard constraints H1 through H20 must hold simultaneously across all assignments.

---

### 2. Search Algorithms & Heuristics

The ATT 2.0 CSP solver combines three classical constraint programming techniques:

#### 1. Minimum Remaining Values (MRV) Variable Ordering
Instead of assigning variables in static order, the solver evaluates the remaining domain size of all unassigned variables at each step:
$$x^* = \arg\min_{x \in X_{unassigned}} |D(x)|$$
- **Fail-First Principle**: Variables with the tightest constraints (e.g., highly restricted faculty availability or scarce laboratory rooms) are assigned first. If a dead-end exists, it is discovered immediately at the top of the search tree.
- **Laboratory Prioritization**: The second hour of a 2-hour laboratory block has a domain size of exactly 1 (determined by the first hour's placement), giving it immediate priority under MRV.

#### 2. Forward Checking (FC)
Whenever a variable $x_i$ is assigned a value $v = (d, t, r)$:
- For all unassigned variables $x_j$ sharing the same faculty $fac(x_i)$, remove all values with $(d, t)$ from $D(x_j)$.
- For all unassigned variables $x_k$ sharing the same section $sec(x_i)$, remove all values with $(d, t)$ from $D(x_k)$.
- For all unassigned variables $x_m$, remove all values with $(d, t, r)$ from $D(x_m)$.
- If any domain $D(x)$ becomes empty, the solver backtracks immediately without exploring deeper subtrees.

#### 3. 2-Hour Continuous Laboratory Block Enforcement
When placing the first hour ($x_{lab, 1}$) at $(d, t_k, r)$:
- The solver verifies that $t_{k+1}$ exists, is on the same day $d$, is not a break period, and is consistent for faculty, section, and room.
- If $t_{k+1}$ is unavailable, $(d, t_k, r)$ is pruned from the domain of $x_{lab, 1}$.

---

### 3. State Management & Complexity

Resource occupancy is tracked using optimized hash sets in `CSPState`:
- `faculty_slots: Set[Tuple[faculty_id, day, slot_id]]`
- `section_slots: Set[Tuple[section_id, day, slot_id]]`
- `room_slots: Set[Tuple[room_id, day, slot_id]]`
- `lab_block_placements: Dict[block_id, Tuple[day, slot_id, room_id, slot_number]]`

Consistency checks take $\mathcal{O}(1)$ time. Overall search space is reduced by several orders of magnitude compared to unguided backtracking.
