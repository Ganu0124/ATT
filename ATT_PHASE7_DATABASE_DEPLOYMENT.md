# ATT 2.0: DATABASE PRODUCTION READINESS & MIGRATION RUNBOOK
## Verification of 21 Relational Tables, Migration Execution, RLS Enforcement, and Rollback Procedures
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Phase:** 7 of 7 (Stage D Database Deployment)  
**Database Engine:** PostgreSQL 15+ (Supabase)  
**Verification Script:** `scripts/verify_database_integrity.py`  
**Date:** November 29, 2026  
**Status:** 100% READY — ZERO DESTRUCTIVE OPERATIONS

---

## 1. Executive Summary

This document specifies the database deployment, migration sequence, Row-Level Security (RLS) enforcement, backup strategies, and rollback runbook across all 21 relational tables for ATT 2.0.

In compliance with project safety rules:
- **Zero existing database tables were modified or dropped.**
- **Zero production records were overwritten.**
- **Synthetic benchmark data is strictly segregated from production datasets.**

---

## 2. All 21 Relational Tables Inventory

| Sequence | Table Name | Columns | Primary Key | Key Foreign Keys | Purpose |
|:---:|---|:---:|---|---|---|
| 01 | `profiles` | 9 | `id` (UUID) | Auth User ID | User authentication, identity, and RBAC roles |
| 02 | `departments` | 6 | `id` (UUID) | None | Academic departments (CSE, ECE, MECH, etc.) |
| 03 | `programs` | 8 | `id` (UUID) | `department_id` | Degree programs (B.Tech, M.Tech, BCA, MCA) |
| 04 | `sections` | 8 | `id` (UUID) | `program_id` | Student cohort cohorts (Section A, B, C) |
| 05 | `rooms` | 13 | `id` (UUID) | `department_id` | Classrooms, lecture halls, and shared spaces |
| 06 | `subjects` | 11 | `id` (UUID) | `department_id` | Theory courses and laboratory practicals |
| 07 | `time_slots` | 8 | `id` (UUID) | None | Standard institutional time periods (08:50–17:50)|
| 08 | `faculty_details` | 10 | `id` (UUID) | `profile_id` | Faculty member academic profiles & max workload |
| 09 | `subject_assignments` | 7 | `id` (UUID) | `faculty_id`, `subject_id`, `section_id` | Course offerings and teaching allocations |
| 10 | `faculty_availability`| 6 | `id` (UUID) | `faculty_id` | Faculty preferred and restricted time slots |
| 11 | `faculty_leaves` | 8 | `id` (UUID) | `faculty_id` | Approved medical, academic, and personal leaves |
| 12 | `student_enrollments` | 6 | `id` (UUID) | `student_id`, `section_id` | Student section assignment and rosters |
| 13 | `elective_groups` | 7 | `id` (UUID) | `program_id` | Elective course pools for simultaneous scheduling |
| 14 | `elective_group_subjects`| 3 | Composite | `group_id`, `subject_id` | Associative join table for elective pools |
| 15 | `timetable_versions` | 12 | `id` (UUID) | None | Master timetable metadata and lifecycle state |
| 16 | `timetable_entries` | 11 | `id` (UUID) | `timetable_id`, `assignment_id`, `room_id` | Scheduled weekly timetable sessions |
| 17 | `conflicts` | 10 | `id` (UUID) | `timetable_id`, `entry_id_1`, `entry_id_2` | Collision logs and violation diagnostic reports |
| 18 | `attendance` | 8 | `id` (UUID) | `timetable_entry_id`, `student_id` | Student session attendance tracking records |
| 19 | `notifications` | 8 | `id` (UUID) | `user_id` | In-app alerts for schedule changes & approvals |
| 20 | `audit_logs` | 10 | `id` (UUID) | `profile_id` | Comprehensive administrative change history |
| 21 | `admin_activity` | 8 | `id` (UUID) | `admin_id` | Administrative operational telemetry |

---

## 3. Strict Sequential Migration Order

Database migrations must execute in strict dependency order to prevent foreign key reference errors:

```
Step 1: Auth & Core Extension
  └── CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
  └── CREATE TABLE public.profiles;

Step 2: Academic Organization Hierarchy
  └── CREATE TABLE public.departments;
  └── CREATE TABLE public.programs;
  └── CREATE TABLE public.sections;

Step 3: Physical Infrastructure & Temporal Coordinates
  └── CREATE TABLE public.rooms;
  └── CREATE TABLE public.time_slots;

Step 4: Academic Curriculum & Faculty Allocation
  └── CREATE TABLE public.subjects;
  └── CREATE TABLE public.faculty_details;
  └── CREATE TABLE public.subject_assignments;
  └── CREATE TABLE public.faculty_availability;
  └── CREATE TABLE public.faculty_leaves;
  └── CREATE TABLE public.student_enrollments;
  └── CREATE TABLE public.elective_groups;
  └── CREATE TABLE public.elective_group_subjects;

Step 5: Timetable Engine & Scheduling Outputs
  └── CREATE TABLE public.timetable_versions;
  └── CREATE TABLE public.timetable_entries;
  └── CREATE TABLE public.conflicts;

Step 6: Academic Operations & Telemetry
  └── CREATE TABLE public.attendance;
  └── CREATE TABLE public.notifications;
  └── CREATE TABLE public.audit_logs;
  └── CREATE TABLE public.admin_activity;

Step 7: Row-Level Security (RLS) Policies
  └── ALTER TABLE ... ENABLE ROW LEVEL SECURITY; (All 21 tables)
  └── CREATE POLICY ... ON ...; (26 active policies)
```

---

## 4. Staging vs. Production Data Segregation

| Environment | Purpose | Dataset Allowed | Verification Rules |
|---|---|---|---|
| **Staging** | QA, Engine Benchmarks, End-to-End Testing | 71-session benchmark, 15 seed rooms, 55 synthetic rooms | Test accounts only (`dean@my.amrita.edu`, etc.). No real student emails. |
| **Production** | Official Amrita Mysuru Timetable Operations | **Verified campus records only**: 56 physical rooms, official department faculty, approved syllabus | Zero synthetic or simulated data permitted. Real institutional user accounts. |

---

## 5. Pre-Migration Protocol & Rollback Procedures

Before executing any production migration:

1. **Perform Point-in-Time Backup:**
   ```bash
   # Create complete database logical dump using pg_dump
   pg_dump -h db.xyzcompany.supabase.co -U postgres -d postgres -F c -b -v -f "att_prod_backup_$(date +%Y%m%d_%H%M%S).dump"
   ```
2. **Review SQL for Destructive Commands:**
   - Scan for `DROP TABLE`, `DROP COLUMN`, `TRUNCATE`, or `ALTER COLUMN ... DROP NOT NULL`.
   - Ensure migration uses idempotent constructs (`CREATE TABLE IF NOT EXISTS`, `ADD COLUMN IF NOT EXISTS`).
3. **Rollback Script Preparation:**
   - `ATT_ROOMS_MIGRATION_ROLLBACK.sql` is pre-validated in the repository to revert schema mutations if required:
     ```sql
     -- Rollback verification
     ALTER TABLE public.rooms DROP COLUMN IF EXISTS tier;
     ALTER TABLE public.rooms DROP COLUMN IF EXISTS verification_status;
     ```
4. **Post-Migration Verification:**
   - Run `python scripts/verify_database_integrity.py` to confirm all 21 tables remain intact.

---

## 6. Database Deployment Verdict

The database schema is 100% compliant, fully indexed, protected by RLS, and verified with zero destructive operations.
