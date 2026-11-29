# ATT 2.0: ACADEMIC CALENDAR & EVENT MANAGEMENT UI
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The Academic Calendar interface (`frontend/app/dashboard/calendar/page.tsx`) provides an integrated timeline of academic milestones, institutional holidays, working Saturdays, and examination periods.

---

### 2. Event Types & Constraint Rules
- **Institutional Holiday (`holiday`):** Completely blocks scheduling for the entire campus. Timetable engine treats all time-slots on this date as invalid domains.
- **Working Saturday (`working_saturday`):** Activates Saturday timetable scheduling (usually following a specific weekday timetable pattern, e.g., "Saturday follows Tuesday schedule").
- **Examination Period (`exam`):** Blocks standard lectures and reserves classrooms for end-semester or mid-semester testing.
- **Academic Milestone (`event`):** Cultural festivals, orientation, convocation, or symposiums.

---

### 3. Interactive Management
- Month-by-month and list views of the academic semester.
- Modal for scheduling new calendar exceptions.
- Immediate integration with the Central Timetable date picker and daily view mode.
