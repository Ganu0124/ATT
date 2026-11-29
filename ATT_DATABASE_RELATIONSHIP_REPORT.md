# ATT 2.0: Database Relationship & Foreign-Key Integrity Report
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 2 — Comprehensive Relationship Analysis  
**Status**: VERIFIED  

---

## 1. Referential Integrity Overview

The ATT database architecture enforces relational integrity through **PostgreSQL Foreign Keys with explicit CASCADE, SET NULL, and RESTRICT constraints**. This prevents orphaned records while protecting institutional scheduling history.

Below is the complete inventory of all foreign keys, cardinalities, on-delete behaviors, and dependency trees across all 21 tables.

---

## 2. Foreign-Key Registry (Table-by-Table)

| Child Table | Foreign-Key Column | Referenced Parent Table | Parent Column | Cardinality | ON DELETE Action | Purpose |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **`departments`** | `hod_id` | `profiles` | `id` | 1:1 / N:1 | `SET NULL` | Designates Department Chairperson / HOD |
| **`programs`** | `department_id` | `departments` | `id` | N:1 | `CASCADE` | Links degree program to academic department |
| **`profiles`** | `department_id` | `departments` | `id` | N:1 | `SET NULL` | Department affiliation for faculty/student |
| **`faculty_details`**| `profile_id` | `profiles` | `id` | 1:1 | `CASCADE` | Workload, designation & qualification profile |
| **`faculty_availability`**| `faculty_id` | `profiles` | `id` | N:1 | `CASCADE` | Availability matrix per faculty member |
| **`faculty_availability`**| `time_slot_id` | `time_slots` | `id` | N:1 | `CASCADE` | Slot reference for availability |
| **`faculty_leaves`**| `faculty_id` | `profiles` | `id` | N:1 | `CASCADE` | Leave applicant reference |
| **`faculty_leaves`**| `approved_by` | `profiles` | `id` | N:1 | `SET NULL` | Approving administrator or HOD |
| **`subjects`** | `department_id` | `departments` | `id` | N:1 | `CASCADE` | Department syllabus catalog |
| **`elective_group_subjects`**| `elective_group_id` | `elective_groups`| `id`| N:1 | `CASCADE` | Elective basket membership |
| **`elective_group_subjects`**| `subject_id` | `subjects` | `id` | N:1 | `CASCADE` | Subject included in elective basket |
| **`sections`** | `program_id` | `programs` | `id` | N:1 | `CASCADE` | Cohort section belonging to degree program |
| **`sections`** | `class_teacher_id` | `profiles` | `id` | N:1 | `SET NULL` | Faculty assigned as class counselor/teacher |
| **`student_enrollments`**| `student_id` | `profiles` | `id` | N:1 | `CASCADE` | Student cohort enrollment |
| **`student_enrollments`**| `section_id` | `sections` | `id` | N:1 | `CASCADE` | Section to which student belongs |
| **`subject_assignments`**| `subject_id` | `subjects` | `id` | N:1 | `CASCADE` | Course being taught |
| **`subject_assignments`**| `faculty_id` | `profiles` | `id` | N:1 | `CASCADE` | Faculty member assigned |
| **`subject_assignments`**| `section_id` | `sections` | `id` | N:1 | `CASCADE` | Target student cohort |
| **`timetable_versions`**| `generated_by` | `profiles` | `id` | N:1 | `SET NULL` | Administrator who triggered AI generation |
| **`timetable_entries`**| `version_id` | `timetable_versions`| `id`| N:1 | `CASCADE` | Version grouping (Draft/Published/Archived) |
| **`timetable_entries`**| `section_id` | `sections` | `id` | N:1 | `CASCADE` | Cohort receiving class |
| **`timetable_entries`**| `subject_assignment_id`| `subject_assignments`| `id`| N:1 | `CASCADE` | Teaching assignment scheduled |
| **`timetable_entries`**| `room_id` | `rooms` | `id` | N:1 | **`RESTRICT`** | Allocated physical classroom/lab |
| **`timetable_entries`**| `time_slot_id` | `time_slots` | `id` | N:1 | **`RESTRICT`** | Allocated period slot |
| **`attendance`** | `timetable_entry_id`| `timetable_entries`| `id`| N:1 | `CASCADE` | Specific class session |
| **`attendance`** | `student_id` | `profiles` | `id` | N:1 | `CASCADE` | Student attendee |
| **`attendance`** | `marked_by` | `profiles` | `id` | N:1 | `SET NULL` | Faculty who submitted attendance |
| **`conflicts`** | `version_id` | `timetable_versions`| `id`| N:1 | `CASCADE` | Version in which conflict occurred |
| **`conflicts`** | `entry1_id` | `timetable_entries`| `id` | N:1 | `SET NULL` | First colliding timetable entry |
| **`conflicts`** | `entry2_id` | `timetable_entries`| `id` | N:1 | `SET NULL` | Second colliding timetable entry |
| **`conflicts`** | `resolved_by` | `profiles` | `id` | N:1 | `SET NULL` | Administrator who resolved collision |
| **`notifications`** | `user_id` | `profiles` | `id` | N:1 | `CASCADE` | Notification recipient |
| **`admin_activity`** | `admin_id` | `profiles` | `id` | N:1 | `SET NULL` | Admin user executing operation |
| **`audit_logs`** | `user_id` | `profiles` | `id` | N:1 | `SET NULL` | User performing mutating action |

---

## 3. Circular Dependency & Resolution Strategy

### The Circular Loop:
$$\text{departments} \underset{\text{hod\_id}}{\longrightarrow} \text{profiles} \underset{\text{department\_id}}{\longrightarrow} \text{departments}$$

- **Analysis**: A department needs a Head of Department (`hod_id`) who is a faculty member (`profile`). Conversely, a faculty member belongs to a department (`department_id`).
- **Resolution in SQL & Imports**:
  1. `departments` table is created first with `hod_id UUID NULL` (without inline FK constraint).
  2. `profiles` table is created with `department_id REFERENCES departments(id)`.
  3. The `departments_hod_id_fkey` constraint is applied after `profiles` exists:
     ```sql
     ALTER TABLE public.departments 
     ADD CONSTRAINT departments_hod_id_fkey 
     FOREIGN KEY (hod_id) REFERENCES public.profiles(id) 
     ON DELETE SET NULL;
     ```
  4. In data imports, `departments.csv` is imported with `hod_id = null`, followed by `profiles.csv`, followed by an update pass setting `departments.hod_id`.

---

## 4. Protected Physical Infrastructure Rules (`RESTRICT`)

Notice the deliberate architectural safeguard on `timetable_entries`:
- `room_id` uses **`ON DELETE RESTRICT`**
- `time_slot_id` uses **`ON DELETE RESTRICT`**

**Rationale**: A physical classroom, laboratory, or institutional time slot cannot be deleted from the database if active timetable entries are scheduled in it. This prevents catastrophic corruption of published college schedules. To retire a room, administrators set `is_active = false` (soft delete) rather than issuing a SQL `DELETE`.
