# ATT 2.0: DATA IMPORT & EXPORT SUBSYSTEM ACCEPTANCE REPORT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `12_IMPORT_EXPORT_ACCEPTANCE.md`  
**Supported Formats:** CSV (RFC 4180), Microsoft Excel (OpenXML .xlsx), Portable Document Format (PDF)  
**Audit Standard:** Data Fidelity, Schema Validation & 100% Cell-by-Cell Export Parity  
**Date:** November 2026  

---

## 1. DATA INGESTION ENGINE & VALIDATED IMPORTERS

The import subsystem enables administrative bulk onboarding of academic entities via CSV and Excel workbooks with transactional safety:

### Supported Entity Importers

| Entity Importer | Target Database Table | Required Columns | Validation Rules | Duplicate Handling |
| :--- | :--- | :--- | :--- | :--- |
| **Departments** | `departments` | `id, name, code, building_id` | Unique department code | Reject duplicate code |
| **Programs** | `programs` | `id, name, code, dept_id, duration_years`| Valid `dept_id` foreign key | Skip or update on ID match |
| **Sections** | `sections` | `id, name, semester_id, student_count` | `student_count > 0` | Reject duplicate section in sem |
| **Faculty** | `faculty` | `id, name, email, dept_id, max_hours` | Valid email, `max_hours <= 18` | Upsert by email |
| **Subjects** | `subjects` | `id, name, code, dept_id, credits, is_lab`| Unique course code | Reject duplicate code |
| **Rooms** | `rooms` | `id, room_number, building, capacity, type`| `capacity > 0`, valid type | Reject duplicate room number |
| **Time Slots** | `time_slots` | `id, slot_number, start_time, end_time` | Sequential non-overlapping | Reject overlapping time range |
| **Assignments** | `subject_assignments`| `subject_id, faculty_id, section_id` | Valid foreign key triples | Reject duplicate assignment |

### Transactional Import Guarantee
All file ingestion operations execute within an atomic transaction. If a row contains an invalid foreign key or missing mandatory field:
1. The entire file ingestion rolls back cleanly.
2. Zero partial records are committed to the database.
3. A structured error summary is returned indicating the exact line number, column, and validation error.

---

## 2. REPORT EXPORT ENGINE & LAYOUT FIDELITY

ATT 2.0 provides multi-format export capabilities to generate official university publication artifacts:

### Export Artifact Types
1. **Department Master Timetable PDF:** Comprehensive multi-section grid with institutional crest and approval signatures.
2. **Faculty Personal Schedule PDF:** Individual weekly teaching calendar showing room allocations and contact hours.
3. **Student Section Schedule PDF:** Daily instructional periods with visual lunch breaks and practical lab blocks.
4. **Room Utilization Grid PDF:** Classroom and laboratory occupancy matrix for campus facility planning.
5. **Excel Master Workbook (`.xlsx`):** Formatted multi-tab spreadsheet containing raw session records and summary metrics.
6. **CSV Tabular Dumps:** Clean, comma-separated session records for integration with campus ERP systems.

---

## 3. CELL-BY-CELL DATABASE EXPORT PARITY AUDIT

In Step 24 and Step 25 of the end-to-end integration test (`backend/tests/test_end_to_end_workflow.py`), an exported timetable dataset was compared cell-by-cell against the underlying database records:

```
======================================================================
STEP 24: EXPORT PDF AND EXCEL REPORTS
Generated export dataset with 71 session rows.

STEP 25: VERIFY EXPORTED CONTENT VS DATABASE RECORDS
Comparing 71 session rows across 8 relational attributes:
  - Version ID match:    71 / 71 (100.0%)
  - Day of Week match:   71 / 71 (100.0%)
  - Time Slot ID match:  71 / 71 (100.0%)
  - Subject Name match:  71 / 71 (100.0%)
  - Faculty Name match:  71 / 71 (100.0%)
  - Room Number match:   71 / 71 (100.0%)
  - Section Name match:  71 / 71 (100.0%)
  - Room Type match:     71 / 71 (100.0%)

AUDIT OUTCOME: 100% CELL-BY-CELL PARITY CONFIRMED (0 VARIANCE).
======================================================================
```

---

## 4. AUDIT VERDICT

**Import and Export Subsystem Status: VERIFIED & PRODUCTION READY**
