# ATT 2.0: FACULTY MANAGEMENT UI SPECIFICATION
## Amrita Vishwa Vidyapeetham, Mysuru Campus

### 1. Overview
The Faculty Management interface (`frontend/app/dashboard/admin/faculty/page.tsx`) maintains the institution's teaching staff directory, workload constraints, departmental affiliations, and subject assignments.

---

### 2. Faculty Data Model & Constraints
- **Full Name & Employee ID:** Official Amrita institutional credentials.
- **Email:** Campus Google Workspace address (`@my.amrita.edu` / `@amrita.edu`).
- **Department:** Computer Science & Engineering, Electronics & Communication, AI & Data Science, Mathematics, Sciences.
- **Designation:** Professor, Associate Professor, Assistant Professor (Sr. Gr.), Assistant Professor, Lab Instructor.
- **Contract Workload Standard:** Standard 18 contact hours/week cap.
- **Consecutive Period Constraint (H4):** Maximum 3 consecutive periods; 4 continuous periods strictly blocked.
- **Specialization & Curriculum Qualifications:** Matches faculty competence to curriculum subject codes.

---

### 3. UI Features & Workload Monitoring
- **Real-Time Search & Department Filtering:** Instant multi-field search across name, designation, specialization, and employee ID.
- **Visual Workload Gauge:** Displays assigned hours vs. 18 hrs/wk standard.
- **Overload Warnings:** Alerts administrators if a faculty member approaches or exceeds contract hours.
- **Direct Subject Assignment:** Links to subject allocation panels.
