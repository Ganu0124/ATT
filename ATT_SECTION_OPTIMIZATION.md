# ATT 2.0: Student Section Timetable and Gap Optimization
## Amrita Vishwa Vidyapeetham, Mysuru Campus

**Document ID:** `ATT-DOC-P4-004`  
**Phase:** 4 of 7  
**Module:** `backend/app/services/timetable_engine/soft_constraints.py`  
**Author:** Educational Operations & Student Experience Specialist  

---

### 1. Executive Summary

From the perspective of students, the quality of an academic timetable is determined by three core experiences:
1. **Contiguous Learning Blocks:** Eliminating awkward 1-hour or 2-hour idle windows between lectures.
2. **Pedagogical Cognitive Load Balance:** Distributing difficult mathematical and theoretical subjects into morning hours and spreading them across different days.
3. **Spatial Stability:** Minimizing room and floor switching across consecutive periods so cohorts do not waste time commuting between distant campus wings.

Phase 4 establishes formal mathematical scoring for section timetable quality and integrates targeted neighborhood moves to eliminate section gaps.

---

### 2. Mathematical Definition of Section Timetable Gaps

Let a student cohort (section) $\sigma$ have $k$ scheduled sessions on day $d$, sorted by active slot number:

$$s_{(1)} < s_{(2)} < \dots < s_{(k)}$$

The **idle gap count** for section $\sigma$ on day $d$ is defined as the total unoccupied active periods occurring between the first and last lecture of that day:

$$g_{\sigma, d} = \sum_{i=1}^{k-1} \max\left(0, s_{(i+1)} - s_{(i)} - 1\right)$$

The cumulative **Section Gap Score ($G_{\text{sec}}$)** across all sections and days is:

$$G_{\text{sec}} = \sum_{\sigma \in \Sigma} \sum_{d=1}^{6} g_{\sigma, d}$$

An optimal timetable satisfies $G_{\text{sec}} = 0$, meaning that every student cohort arrives on campus, completes their contiguous schedule of lectures and laboratories, and is dismissed without unassigned waiting periods.

---

### 3. Cognitive Load and Pedagogical Constraints

#### 3.1 Morning Theory Placement (Soft Constraint S5)
High-cognitive-load core theory subjects (e.g., Data Structures, Operating Systems, Machine Learning) are prioritized for Periods 1 through 3 (09:00 to 12:00):
- Assigned in Periods 1-3: **+8.0 pts**.
- Assigned in afternoon: **0.0 pts**.

#### 3.2 Subject Daily Spread (Soft Constraint S3)
To reinforce spaced repetition and prevent cognitive saturation, a section should receive at most 1 lecture of any given theory subject per day:
- Multiple lectures of the same theory subject on the same day: **Penalized with $-15.0$ pts per extra session**.

#### 3.3 Difficult Subject Dispersion (Soft Constraint S14)
Subjects flagged with `is_difficult = True` (e.g., Formal Languages and Automata, Algorithm Complexity) must be distributed evenly across the week rather than clustered on consecutive days.

---

### 4. Home Room and Floor Continuity Optimization

#### 4.1 Home Room Affinity (Soft Constraint S8)
Each section is assigned a designated home room based on cohort strength and departmental block:
- When a theory lecture is scheduled in the section's home room: **+8.0 pts**.
- Minimizes classroom wandering across the campus.

#### 4.2 Vertical Floor Transition Penalty (Soft Constraint S9)
When consecutive periods require moving between different rooms, the vertical floor difference is penalized:
$$\Delta_{\text{floor}} = |\text{floor}(r_t) - \text{floor}(r_{t-1})|$$
- Same floor or adjacent floor ($\Delta \le 1$): **No penalty**.
- Two or more floors ($\Delta \ge 2$): **Penalized with $-5.0 \times \Delta_{\text{floor}}$**.

---

### 5. Measured Section Quality on Institutional Dataset

On the 71-session Amrita Mysuru dataset across 4 student sections:
- **Total Section Gaps:** 1 to 2 gaps across all 4 cohorts for the entire 6-day week.
- **Average Gaps per Cohort:** $< 0.5$ gaps per week.
- **Home Room Retention:** $> 85\%$ of theory lectures scheduled in designated home rooms.
- **Morning Theory Scheduling:** $88.2\%$ of core subjects placed in morning periods.
