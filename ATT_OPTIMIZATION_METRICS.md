# ATT 2.0: Standardized Optimization Metrics Container
## Amrita Vishwa Vidyapeetham, Mysuru Campus

**Document ID:** `ATT-DOC-P4-008`  
**Phase:** 4 of 7  
**Module:** `backend/app/services/timetable_engine/metrics.py`  
**Author:** Quantitative Optimization Analyst  

---

### 1. Executive Summary

A core requirement of Phase 4 is standardizing the mathematical reporting of timetable quality. Rather than relying on a single opaque fitness percentage, `OptimizationMetricsCalculator` computes a comprehensive vector of **12 standardized academic and infrastructural metrics**.

---

### 2. The 12 Standardized Metrics

```python
@dataclass
class OptimizationMetrics:
    hard_violations_count: int = 0
    soft_fitness_score: float = 0.0
    room_utilization_percent: float = 0.0
    lab_utilization_percent: float = 0.0
    faculty_workload_variance: float = 0.0
    section_gap_score: int = 0
    faculty_gap_score: int = 0
    daily_workload_balance: float = 0.0
    room_movement_count: int = 0
    unscheduled_session_count: int = 0
    execution_time_seconds: float = 0.0
    repair_perturbation_count: int = 0
    sessions_moved: int = 0
    rooms_changed: int = 0
    affected_sections_count: int = 0
    population_diversity: float = 0.0
```

#### Detailed Definitions and Units

| Metric Key | Unit | Description & Formula | Ideal Target |
|------------|------|-----------------------|--------------|
| **1. `hard_violations_count`** | Count | Total violations of constraints H1 through H20. Any value $> 0$ indicates an invalid timetable. | **0** |
| **2. `soft_fitness_score`** | $\%$ | Normalized satisfaction percentage across all 14 soft constraints (S1 to S14). | **$\ge 75\%$** |
| **3. `room_utilization_percent`** | $\%$ | Ratio of total scheduled class hours to total physical classroom capacity hours across the 6-day week: $\frac{\text{Placed Hours}}{\text{Classrooms} \times \text{Slots}} \times 100$. | **$10\% - 25\%$** (departmental) |
| **4. `lab_utilization_percent`** | $\%$ | Ratio of scheduled laboratory hours to specialized laboratory capacity hours across the week. | Context dependent |
| **5. `faculty_workload_variance`** | Variance | Statistical variance of total weekly teaching hours across all active faculty members: $\sigma^2 = \frac{1}{N} \sum (H_f - \bar{H})^2$. | **$\le 4.0$** |
| **6. `section_gap_score`** | Count | Total unoccupied periods between the first and last lecture across all student cohorts and days. | **$\le 2$** |
| **7. `faculty_gap_score`** | Count | Total idle periods between scheduled classes across all professors and days. | **$\le 3$** |
| **8. `daily_workload_balance`** | Std Dev | Average daily standard deviation of teaching hours per faculty across Monday to Saturday. | **$\le 5.0$** |
| **9. `room_movement_count`** | Count | Number of times student sections must change rooms across consecutive periods on the same day. | Minimal |
| **10. `unscheduled_session_count`** | Count | Number of curriculum requirements left unplaced by the engine due to capacity or constraint limits. | **0** |
| **11. `execution_time_seconds`** | Seconds | Total wall-clock time in seconds taken by the engine pipeline. | **$\le 5.0$s** |
| **12. `repair_perturbation_count`** | Count | Sum of sessions moved and rooms changed during partial repair operations. | Minimal |

---

### 3. API Serialization Format

The metrics container provides `to_dict()` returning a JSON-compliant dictionary for inclusion in API responses and frontend dashboards:

```json
{
  "hard_violations_count": 0,
  "soft_fitness_score": 75.47,
  "room_utilization_percent": 11.27,
  "lab_utilization_percent": 0.0,
  "faculty_workload_variance": 3.076,
  "section_gap_score": 2,
  "faculty_gap_score": 2,
  "daily_workload_balance": 5.75,
  "room_movement_count": 0,
  "unscheduled_session_count": 0,
  "execution_time_seconds": 1.327,
  "repair_perturbation_count": 0,
  "sessions_moved": 0,
  "rooms_changed": 0,
  "affected_sections_count": 0,
  "population_diversity": 0.7643
}
```
