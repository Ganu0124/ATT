# ATT 2.0: REPORTS & ANALYTICS UI SPECIFICATION
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The Reports & Analytics dashboard (`frontend/app/dashboard/analytics/page.tsx`) provides data visualization for institutional resource planning, workload equity, and timetable quality auditing.

---

### 2. Visualizations & Analytical Charts

#### 1. Faculty Workload Distribution (Horizontal Bar Chart)
- Visualizes contact hours per week for all teaching faculty against the standard 18-hour cap.
- Color-coded cells identifying optimal, light, and near-overload faculty loads.
- Interactive tooltip detailing individual faculty member name, department, and exact contact hours.

#### 2. Room & Laboratory Utilization (Pie Chart & Bar Chart)
- Aggregates occupancy percentages across Lecture Classrooms, Computer Laboratories, and Seminar Halls.
- Highlights peak classroom demand periods (P2, P3, P4).
- Monitors laboratory capacity saturation.

#### 3. Timetable Optimization & Quality Metrics
- Real-time compliance radar / horizontal gauges:
  - **Hard Constraint Integrity:** 100% (0 violations mathematically verified).
  - **Faculty Load Balancing:** 91% fitness.
  - **Student Schedule Compactness:** 88% fitness (minimized idle waiting between classes).
  - **Continuous Laboratory Adherence:** 98% fitness (satisfying 2-hour continuous blocks).
  - **Room Suitability & Capacity Match:** 94% fitness (matching class strength to room capacity).

---

### 3. Export Integration
- **Export Workload:** Generates multi-column Excel spreadsheet (`Amrita_Mysuru_Faculty_Workload_YYYY-MM-DD.xlsx`).
- **Export Rooms:** Generates campus infrastructure utilization spreadsheet (`Amrita_Mysuru_Room_Utilization_YYYY-MM-DD.xlsx`).
