# ATT 2.0: STUDENT & SECTION MANAGEMENT UI SPECIFICATION
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The Student & Section Management interface (`frontend/app/dashboard/admin/sections/page.tsx`) manages student cohorts, batch strengths, semester enrollments, and academic program hierarchies.

---

### 2. Cohort Structure & Hierarchy
Amrita Mysuru academic programs follow a strict relational hierarchy:

```
Institution (Amrita Vishwa Vidyapeetham, Mysuru Campus)
└── Departments (e.g., Department of Computer Science & Engineering)
    └── Programs (e.g., B.Tech CSE, M.Tech Data Science & AI, MCA)
        └── Semesters (Semester 1 through Semester 8)
            └── Sections (Section A, Section B, Section C)
                └── Enrolled Students (Batch Strength: 40–65 students)
```

---

### 3. Core Features
- **Section Directory:** Lists all active sections with their program, semester, academic year (`2026-27`), and student count.
- **Capacity Planning Integration (H6):** The room allocation engine uses `section.strength` to verify that assigned classrooms have adequate seating capacity (`room.capacity >= section.strength`).
- **Class Schedule Routing:** Links directly to the Weekly Section View in Central Timetables.
