# ATT 2.0: Comprehensive Dataset Comparison Report
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 3 — Audit & Comparison of All CSV Datasets  
**Status**: VERIFIED  

---

## 1. Executive Summary

The ATT project contains **three separate CSV dataset directories** in addition to bundled TypeScript and SQL import generators. This audit compares their structure, completeness, provenance, and compatibility with the live Supabase database schema.

### Purpose-Driven Classification

| Dataset Location | File Count | Schema Format | Primary Purpose & Recommendation |
| :--- | :---: | :--- | :--- |
| **`supabase_sample_data/`** | **21 CSVs** | Full Supabase PostgreSQL DDL (100% schema compliant) | **Official Dataset for Supabase Import & Development**: Matches all 21 tables in `scripts/supabase_migration.sql`. Powers `frontend/lib/sample-data.ts` offline fallback and `scripts/supabase_import_all_data.sql`. |
| **`dataset/`** | **21 CSVs** | Simplified / Legacy Flat Schema (3–10 cols) | **Deprecated / Legacy Relational Prototype**: Missing audit, timestamp, and hardware equipment columns. Should NOT be imported into Supabase. |
| **`amrita_mysuru_testing_dataset/`** | **32 CSVs** | Partitioned Benchmark Format (`01_faculty` to `09_sources`) | **Algorithm Stress-Testing & Campus Benchmark**: Contains official verified Amrita Mysuru campus data alongside clearly tagged synthetic cohorts for Small, Medium, and Large scheduling tests. |

---

## 2. Table-by-Table Comparison Matrix

Below is the comparative audit across the 21 official tables:

| Table Name | `dataset/` (Rows, Cols) | `supabase_sample_data/` (Rows, Cols) | `amrita_mysuru_testing_dataset/` Matches | Schema Compatibility |
| :--- | :---: | :---: | :--- | :---: |
| **`departments`** | 8 rows, 3 cols | **8 rows, 8 cols** | `02_academics/departments.csv` (7 verified) | `supabase_sample_data` is 100% compliant |
| **`programs`** | 8 rows, 4 cols | **12 rows, 9 cols** | `02_academics/programs.csv` (20 verified/syn) | `supabase_sample_data` is 100% compliant |
| **`time_slots`** | 35 rows, 4 cols | **9 rows, 8 cols** | `03_infrastructure/time_slots.csv` (10 rows) | `supabase_sample_data` matches period grid |
| **`rooms`** | 30 rows, 5 cols | **15 rows, 13 cols** | `03_infrastructure/rooms.csv` (56 classrooms) | `supabase_sample_data` has equipment flags |
| **`elective_groups`** | 10 rows, 3 cols | **6 rows, 5 cols** | None (Defined in academic syllabus) | `supabase_sample_data` is 100% compliant |
| **`profiles`** | 30 rows, 4 cols | **120 rows, 15 cols**| `01_faculty/faculty.csv` (114 faculty profiles)| `supabase_sample_data` has full RBAC fields |
| **`faculty_details`**| 30 rows, 6 cols | **30 rows, 9 cols** | `01_faculty/faculty.csv` (Extended attributes) | `supabase_sample_data` has workload limits |
| **`faculty_availability`**| 750 rows, 5 cols| **120 rows, 7 cols**| `01_faculty/faculty_availability.csv` (5,472) | `supabase_sample_data` has reason & audit |
| **`faculty_leaves`** | 20 rows, 4 cols | **100 rows, 10 cols**| None (Simulated leave scenarios) | `supabase_sample_data` has approval audit |
| **`subjects`** | 78 rows, 6 cols | **40 rows, 12 cols** | `02_academics/subjects.csv` (182 courses) | `supabase_sample_data` has course types |
| **`elective_group_subjects`**| 30 rows, 3 cols| **27 rows, 3 cols** | None | `supabase_sample_data` is 100% compliant |
| **`sections`** | 40 rows, 7 cols | **20 rows, 10 cols** | `02_academics/sections.csv` (100 sections) | `supabase_sample_data` has class teacher |
| **`student_enrollments`**| 200 rows, 5 cols| **100 rows, 7 cols**| None | `supabase_sample_data` has roll numbers |
| **`subject_assignments`**| 120 rows, 6 cols| **100 rows, 9 cols**| `01_faculty/faculty_subjects.csv` | `supabase_sample_data` has academic year |
| **`timetable_versions`** | 5 rows, 5 cols | **10 rows, 12 cols** | None | `supabase_sample_data` has fitness scores |
| **`timetable_entries`** | 220 rows, 10 cols| **120 rows, 11 cols**| `06_timetable/expected_timetable_output.csv` | `supabase_sample_data` has 2h lab metadata |
| **`attendance`** | 500 rows, 5 cols| **120 rows, 8 cols** | None | `supabase_sample_data` has date & marker |
| **`conflicts`** | 30 rows, 5 cols | **100 rows, 10 cols**| `04_constraints/csp_test_cases.csv` (55 cases)| `supabase_sample_data` has severity & status |
| **`notifications`** | 50 rows, 5 cols | **100 rows, 8 cols** | None | `supabase_sample_data` has read/action URLs |
| **`admin_activity`** | 50 rows, 5 cols | **100 rows, 12 cols**| None | `supabase_sample_data` has admin details |
| **`audit_logs`** | 50 rows, 5 cols | **100 rows, 10 cols**| None | `supabase_sample_data` has JSON payloads |

---

## 3. Companion Code & Script Relationships

1. **`frontend/lib/sample-data.ts` (608 KB)**:
   - Contains a compiled TypeScript object dictionary of all 21 tables from `supabase_sample_data/` (1,357 records).
   - Generated by `scripts/build_sample_data_ts.js`.
   - Allows the Next.js frontend to work 100% offline or when Supabase credentials are empty or remote network is unavailable.

2. **`scripts/supabase_import_all_data.sql` (361 KB)**:
   - Contains raw PostgreSQL `INSERT INTO public.<table_name>` statements for all 1,357 records in `supabase_sample_data/`.
   - Generated by `scripts/generate_sql_import.js`.
   - Uses `SET session_replication_role = replica;` to allow fast 1-click bulk seeding in Supabase SQL Editor while disabling foreign-key triggers during import.

3. **`amrita_mysuru_testing_dataset/`**:
   - Generated by `scripts/generate_amrita_dataset.py`.
   - Reproducible benchmark generator initialized with `random.seed(42)`.
   - Implements 10 Hard Constraints and 9 Soft Constraints with defined penalty weights matching Amrita academic guidelines.

---

## 4. Key Recommendations

1. **Retain `supabase_sample_data/`** as the official baseline for Supabase database migrations, unit testing, and frontend sample data.
2. **Deprecate `dataset/`** from future database import pipelines to prevent schema mismatch errors and missing column exceptions.
3. **Use `amrita_mysuru_testing_dataset/`** exclusively for stress-testing and benchmarking the AI timetable generation engine (Phase 8–10) across Small, Medium, and Large campus cohorts.
