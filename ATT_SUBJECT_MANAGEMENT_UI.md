# ATT 2.0: SUBJECT & CURRICULUM MANAGEMENT UI SPECIFICATION
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The Subject Management interface (`frontend/app/dashboard/admin/subjects/page.tsx`) manages academic curriculum courses, credit-based weekly hours, course types, and laboratory facility requirements.

---

### 2. Credit-Based Scheduling Rules (Amrita Academic Regulations)
ATT 2.0 implements credit-to-hour mapping:
- **1 Theory Credit = 1 Instructional Hour per Week:**
  - 3-Credit Theory Subject = 3 separate 1-hour lectures scheduled on distinct days across Monday–Saturday.
  - 4-Credit Theory Subject = 4 separate 1-hour lectures distributed evenly without double-booking.
- **Laboratory Practical Sessions (H18 & 2-Hour Continuous Rule):**
  - Practical lab courses are scheduled as **continuous 2-hour blocks**.
  - Must never be split across tea or lunch breaks.
  - Must be assigned to rooms with `room_type = 'laboratory'` and matching equipment.

---

### 3. Facility Requirements
Subjects specify required infrastructure tags:
- `computers`: Required for programming, data structures, and algorithms labs.
- `gpu`: Required for AI, Machine Learning, and Deep Learning practicals.
- `projector`: Required for multimedia lectures and seminars.
- `smart_board`: Required for interactive mathematical and architectural discussions.
