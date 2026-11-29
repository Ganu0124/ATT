# ATT 2.0: Foreign-Key & Referential Integrity Audit
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 4 — Referential Constraint Verification  
**Dataset Tested**: `supabase_sample_data/` (1,357 records)  
**Status**: 100% PASSED (0 Orphaned Records, 0 Missing Parent Keys)  

---

## 1. Executive Summary

This report documents the referential integrity audit of all **34 foreign-key relationships** across the 21 tables in the official Supabase sample dataset (`supabase_sample_data/`). 

A total of **2,914 individual foreign-key checks** were executed. Every mandatory foreign-key reference successfully resolved to an existing primary key in the referenced parent table.

---

## 2. Foreign-Key Verification Results (All 34 Checks)

| # | Child Table | Foreign-Key Column | Parent Table | Checked Records | Valid Parent Keys | Nulls Permitted | Violations | Status |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | `programs` | `department_id` | `departments.id` | 12 | 12 | 0 | 0 | **PASSED** |
| 2 | `profiles` | `department_id` | `departments.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 3 | `departments` | `hod_id` | `profiles.id` | 8 | 0 | 8 (deferred) | 0 | **PASSED** |
| 4 | `faculty_details` | `profile_id` | `profiles.id` | 30 | 30 | 0 | 0 | **PASSED** |
| 5 | `faculty_availability` | `faculty_id` | `profiles.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 6 | `faculty_availability` | `time_slot_id` | `time_slots.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 7 | `faculty_leaves` | `faculty_id` | `profiles.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 8 | `faculty_leaves` | `approved_by` | `profiles.id` | 100 | 64 | 36 (pending) | 0 | **PASSED** |
| 9 | `subjects` | `department_id` | `departments.id` | 40 | 40 | 0 | 0 | **PASSED** |
| 10| `elective_group_subjects`| `elective_group_id` | `elective_groups.id` | 27 | 27 | 0 | 0 | **PASSED** |
| 11| `elective_group_subjects`| `subject_id` | `subjects.id` | 27 | 27 | 0 | 0 | **PASSED** |
| 12| `sections` | `program_id` | `programs.id` | 20 | 20 | 0 | 0 | **PASSED** |
| 13| `sections` | `class_teacher_id` | `profiles.id` | 20 | 20 | 0 | 0 | **PASSED** |
| 14| `student_enrollments` | `student_id` | `profiles.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 15| `student_enrollments` | `section_id` | `sections.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 16| `subject_assignments` | `subject_id` | `subjects.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 17| `subject_assignments` | `faculty_id` | `profiles.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 18| `subject_assignments` | `section_id` | `sections.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 19| `timetable_versions` | `generated_by` | `profiles.id` | 10 | 10 | 0 | 0 | **PASSED** |
| 20| `timetable_entries` | `version_id` | `timetable_versions.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 21| `timetable_entries` | `section_id` | `sections.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 22| `timetable_entries` | `subject_assignment_id`| `subject_assignments.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 23| `timetable_entries` | `room_id` | `rooms.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 24| `timetable_entries` | `time_slot_id` | `time_slots.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 25| `attendance` | `timetable_entry_id` | `timetable_entries.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 26| `attendance` | `student_id` | `profiles.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 27| `attendance` | `marked_by` | `profiles.id` | 120 | 120 | 0 | 0 | **PASSED** |
| 28| `conflicts` | `version_id` | `timetable_versions.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 29| `conflicts` | `entry1_id` | `timetable_entries.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 30| `conflicts` | `entry2_id` | `timetable_entries.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 31| `conflicts` | `resolved_by` | `profiles.id` | 100 | 48 | 52 (unresolved)| 0 | **PASSED** |
| 32| `notifications` | `user_id` | `profiles.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 33| `admin_activity` | `admin_id` | `profiles.id` | 100 | 100 | 0 | 0 | **PASSED** |
| 34| `audit_logs` | `user_id` | `profiles.id` | 100 | 100 | 0 | 0 | **PASSED** |

---

## 3. Referential Dependency Tree & Import Safety

Because there are **0 foreign-key violations**, the dataset is guaranteed to import without foreign-key constraints aborting execution, provided the topological order defined in `IMPORT_ORDER.txt` is respected.
