# ATT 2.0: CENTRAL TIMETABLE MANAGEMENT UI SPECIFICATION
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The Central Timetable Management interface (`frontend/app/dashboard/timetable/page.tsx`) is the primary operational hub for visualizing, filtering, verifying, and publishing academic schedules.

It provides **5 synchronized perspective view modes**, dynamic multi-tier filtering, and integration with the Phase 4 Genetic Algorithm + CSP generation engine.

---

### 2. View Perspectives

1. **🎓 Weekly Section View (`student` / `section`):**
   - Displays the full Monday–Saturday schedule for an individual student cohort (e.g., `B.Tech CSE Sem 1 Sec A`).
   - Standard 10-period daily grid:
     - 8 Instructional Periods (P1 to P8)
     - 10-minute Morning Tea Break (10:50–11:00 AM)
     - 50-minute Lunch Break (1:00–1:50 PM)
   - Color-coded badges for Theory lectures, Electives, and 2-hour continuous Laboratory practicals.

2. **👨‍🏫 Faculty Schedule View (`faculty`):**
   - Renders the weekly teaching schedule for a selected faculty member.
   - Includes an authoritative **Faculty Load Banner**:
     - Contact hours vs. contract cap (e.g., `16 / 18 hrs/wk`).
     - Total assigned periods.
     - Designation and department affiliation.
     - Direct shortcut to the Interactive Editor.

3. **🏢 Room & Laboratory Occupancy View (`room`):**
   - Shows the time-slot occupancy of any classroom, seminar hall, or computer lab.
   - Prevents campus infrastructure contention and verifies room capacity suitability.

4. **🏛️ Department Overview (`department`):**
   - Displays aggregate departmental scheduling across all semesters and sections.

5. **📅 Daily Campus View (`daily`):**
   - Isolates a single academic day (e.g., Wednesday) across all cohorts to give coordinators a campus-wide snapshot of active sessions at any given hour.

---

### 3. Comprehensive Filter System
The filter bar allows real-time schedule segmentation:
- **Academic Year:** `AY 2026-27` (default) or `AY 2025-26`.
- **Semester:** All Semesters, Semester 1 through 8.
- **Department:** All Departments, Computer Science, Electronics, Sciences.
- **Academic Program:** B.Tech CSE, B.Tech ECE, M.Tech AI, MCA, B.Sc CS.
- **Perspective Target:** Active Section, Faculty Member, or Room.

---

### 4. Phase 4 Generation Dialog (`GenerateDialog`)
The generation dialog exposes the Phase 4 optimization controls:
- **Academic Program & Semester Selection:** Scoped scheduling isolating cohort requirements.
- **Dynamic LCV Heuristic Toggle (`enable_dynamic_lcv`):** Least Constraining Value variable sorting to minimize domain exhaustion.
- **Adaptive Mutation Toggle (`enable_adaptive_mutation`):** Prevents genetic stagnation across 200 generations.
- **Local Hill Climbing Toggle (`enable_local_search`):** Refines post-GA timetable candidates.
- **Campus Room Tier Filter (`filter_room_tier`):**
  - `VERIFIED`: 56 ground-truth physical spaces.
  - `BENCHMARK`: 77 verified audit spaces.
  - `SYNTHETIC`: 87 scalable spaces.
  - `ALL`: Complete campus inventory.
- **Continuous Faculty Class Cap:** Enforces Max 2 or Max 3 consecutive periods (preventing 4-period fatigue).
- **2-Hour Laboratory Safeguard:** Automatically schedules practicals in 2 consecutive periods without spanning meal breaks.
- **Real-Time Optimization Metrics:** Displays Fitness Score (e.g., 92.4%), Hard Violations (0), and Generation Duration (ms).

---

### 5. Export & Publication Integration
- **PDF Export:** Vector landscape grid generated via `exportTimetableToPDF`.
- **Excel Export:** Multi-column workbook generated via `exportTimetableToExcel`.
- **Publish Action:** Direct state transition to `published` status with toast confirmation and real-time Supabase broadcast.
