# ATT 2.0: LIVE CONFLICT DETECTION & MANAGEMENT CENTER
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The Conflict Management Center (`frontend/app/dashboard/conflicts/page.tsx`) provides an automated telemetry station for tracking, explaining, and resolving academic and infrastructure constraint collisions.

---

### 2. Conflict Severity Taxonomy

ATT 2.0 classifies timetable anomalies into 3 distinct operational severities:

| Severity | Color Code | Constraint Type | Description | Resolution Mandate |
|---|---|---|---|---|
| **Critical** | Rose (`badge-danger`) | Hard Constraints (H1–H20) | Physical impossibility: Faculty double-booking, room overlap, section conflict, missing lab equipment, 4+ continuous hours. | **Blocking:** Cannot publish timetable until 0 critical conflicts remain. |
| **Warning** | Amber (`badge-warning`) | Soft Constraints (S1–S14) | Suboptimal allocation: Faculty idle gaps > 2h, student gaps > 1h, unbalanced daily workload, suboptimal room capacity fit. | **Advisory:** Can be published; reduces overall optimization fitness score. |
| **Info** | Blue (`badge-info`) | Administrative Notes | Room changes, pending elective allocations, substitute faculty assignments. | **Informational.** |

---

### 3. Key Detection Modules

1. **Faculty Clash Detector (H1):**
   - Identifies any faculty member scheduled to teach two separate classes during the exact same period.
2. **Room Collision Detector (H2):**
   - Identifies any classroom or laboratory assigned to multiple distinct sections simultaneously.
3. **Section Overlap Detector (H3):**
   - Prevents a student cohort from having multiple lectures scheduled at the same time.
4. **Faculty Fatigue Guard (H4):**
   - Flags any faculty schedule exceeding 3 continuous instructional periods in a single day.
5. **Laboratory Continuity Validator (H18):**
   - Flags any practical lab that is split across non-continuous slots or interrupted by lunch/tea breaks.

---

### 4. One-Click AI Auto-Repair
The Conflict Center provides a prominent **Run Phase 4 Auto-Repair** trigger:
- Leverages the backend constraint propagation and local search solver.
- Preserves all locked sessions (`is_locked: true`).
- Restores 0 hard violations and recalculates soft fitness metrics in under 2 seconds.
- Automatically refreshes the conflict register and timetable grids via TanStack Query invalidation.
