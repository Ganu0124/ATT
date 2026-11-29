# ATT 2.0: Complete 21-Table Data Validation Report
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 4 — 21-Table Data Integrity & Quality Audit  
**Dataset Tested**: `supabase_sample_data/` (1,357 records)  
**Validation Suite**: Standalone automated non-destructive audit (`scripts/validation/data_validator.py`)  
**Status**: 100% PASSED (0 Errors, 0 Duplicates, 0 UUID Malformations)  

---

## 1. Executive Summary

A comprehensive automated audit was executed across all **21 tables** comprising the Supabase sample dataset (`supabase_sample_data/`). Every record was examined against strict relational integrity criteria:
- Primary key uniqueness
- UUID RFC-4122 compliance
- Nullability and required attribute rules
- Temporal consistency (ISO timestamps, dates)
- Numeric bounds and integer types
- Boolean flag validity

### Audit Metrics Summary
- **Total Tables Audited**: 21
- **Total Records Examined**: 1,357
- **Duplicate Primary Keys Detected**: **0** (0.00%)
- **UUID Format Errors**: **0** (0.00%)
- **Data Type Violations**: **0** (0.00%)
- **Referential Foreign-Key Violations**: **0** (0.00%)

---

## 2. Table-by-Table Data Integrity Metrics

| Table Name | File Name | Records | Columns | Unique PKs | Duplicate PKs | UUID Errors | Type Errors | Compatibility Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`departments`** | `departments.csv` | 8 | 8 | 8 | 0 | 0 | 0 | **VALID** |
| **`programs`** | `programs.csv` | 12 | 9 | 12 | 0 | 0 | 0 | **VALID** |
| **`time_slots`** | `time_slots.csv` | 9 | 8 | 9 | 0 | 0 | 0 | **VALID** |
| **`rooms`** | `rooms.csv` | 15 | 13 | 15 | 0 | 0 | 0 | **VALID** |
| **`elective_groups`** | `elective_groups.csv` | 6 | 5 | 6 | 0 | 0 | 0 | **VALID** |
| **`profiles`** | `profiles.csv` | 120 | 15 | 120 | 0 | 0 | 0 | **VALID** |
| **`faculty_details`** | `faculty_details.csv` | 30 | 9 | 30 | 0 | 0 | 0 | **VALID** |
| **`faculty_availability`**| `faculty_availability.csv`| 120 | 7 | 120 | 0 | 0 | 0 | **VALID** |
| **`faculty_leaves`** | `faculty_leaves.csv` | 100 | 10 | 100 | 0 | 0 | 0 | **VALID** |
| **`subjects`** | `subjects.csv` | 40 | 12 | 40 | 0 | 0 | 0 | **VALID** |
| **`elective_group_subjects`**| `elective_group_subjects.csv`| 27 | 3 | 27 | 0 | 0 | 0 | **VALID** |
| **`sections`** | `sections.csv` | 20 | 10 | 20 | 0 | 0 | 0 | **VALID** |
| **`student_enrollments`**| `student_enrollments.csv` | 100 | 7 | 100 | 0 | 0 | 0 | **VALID** |
| **`subject_assignments`**| `subject_assignments.csv` | 100 | 9 | 100 | 0 | 0 | 0 | **VALID** |
| **`timetable_versions`** | `timetable_versions.csv` | 10 | 12 | 10 | 0 | 0 | 0 | **VALID** |
| **`timetable_entries`** | `timetable_entries.csv` | 120 | 11 | 120 | 0 | 0 | 0 | **VALID** |
| **`attendance`** | `attendance.csv` | 120 | 8 | 120 | 0 | 0 | 0 | **VALID** |
| **`conflicts`** | `conflicts.csv` | 100 | 10 | 100 | 0 | 0 | 0 | **VALID** |
| **`notifications`** | `notifications.csv` | 100 | 8 | 100 | 0 | 0 | 0 | **VALID** |
| **`admin_activity`** | `admin_activity.csv` | 100 | 12 | 100 | 0 | 0 | 0 | **VALID** |
| **`audit_logs`** | `audit_logs.csv` | 100 | 10 | 100 | 0 | 0 | 0 | **VALID** |

---

## 3. Structural & Domain Field Verification

### 3.1 Academic Structure
- **Academic Years**: Consistently formatted as `2026-27`.
- **Semesters**: Integer range $1 \le \text{semester} \le 8$ without negative or out-of-range anomalies.
- **Section Strengths**: Ranges between 30 and 60 students per section, aligning with classroom capacity limits.

### 3.2 Time Slot Grid
- 9 distinct operational periods (`slot_number` 1 to 9).
- Periods 1 to 4 span morning sessions (08:30 to 12:30).
- Period 5 is marked `is_break = true` (Lunch Break 12:30–13:30).
- Periods 6 to 9 span afternoon sessions (13:30 to 17:30).

### 3.3 Timetable Entries & Laboratory Continuity
- All 120 entries map to valid versions, sections, subjects, faculty, rooms, and time slots.
- 2-hour laboratory sessions have `is_lab_session = true` and `lab_session_group` appropriately tagged for practical block grouping.

### 3.4 Profile Roles & Auth Compatibility
- Roles strictly conform to `enum user_role`: `admin`, `faculty`, `student`, `hod`.
- All `profile_id` references are valid UUIDv4 strings.
