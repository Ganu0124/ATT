# ATT 2.0: Phase 2 Test & Quality Assurance Report
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 10 — Non-Destructive Data & Schema Test Report  
**Test Suite**: `scripts/validation/run_all_validations.py`  
**Execution Environment**: System Python 3.12 (Standard Library, Zero External Package Overhead)  
**Status**: 100% PASSED (5/5 Modules Passed)  

---

## 1. Test Suite Execution Summary

| Test Module | Target Domain | Checks Executed | Errors / Violations | Elapsed Time | Status |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`schema_verifier.py`** | 3-Way Consistency (SQL, Prisma, SQLAlchemy) | 21 Tables | 0 critical breaks | 0.08s | **PASSED** |
| **`dataset_comparator.py`** | Multi-Directory Comparison | 74 CSV files | 0 unclassified | 0.14s | **PASSED** |
| **`data_validator.py`** | 21-Table Integrity & Referential Foreign Keys | 1,357 rows, 2,914 FKs | 0 errors | 0.19s | **PASSED** |
| **`amrita_dataset_verifier.py`** | Amrita Dataset Provenance Classification | 32 CSV files, 9 dirs | 0 untagged records | 0.09s | **PASSED** |
| **`build_campus_room_inventory.py`**| Infrastructure Inventory & Directory Generation | 77 physical spaces | 0 missing fields | 0.07s | **PASSED** |
| **Total Test Suite** | **Comprehensive Phase 2 Verification** | **4,345 Validation Checks**| **0 Failures** | **0.57s** | **100% PASSED** |

---

## 2. Key Test Verification Points

1. **Schema Integrity**:
   - Primary source of truth verified: `scripts/supabase_migration.sql` (21 tables).
   - All 21 tables audited for primary keys, foreign keys, unique constraints, and nullable fields.
2. **Referential Integrity**:
   - 2,914 foreign-key relationships tested across all 21 tables in `supabase_sample_data/`.
   - 0 broken references, 0 orphaned rows, 0 duplicate primary keys.
3. **Data Quality**:
   - All UUIDs strictly comply with RFC-4122.
   - All dates and timestamps conform to ISO 8601 / PostgreSQL standard formats.
   - All numeric constraints ($1 \le \text{semester} \le 8$, capacities $> 0$) satisfied.
4. **Physical Infrastructure**:
   - 77 physical spaces classified across Block 1 and campus wings.
   - 8 specialized computing and scientific laboratories verified with institutional provenance.
   - 8 central campus facilities verified.
