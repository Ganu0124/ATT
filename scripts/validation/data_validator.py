"""
data_validator.py — Standalone Non-destructive Data & Referential Integrity Validator
Audits all 21 CSV tables in supabase_sample_data/ against Supabase PostgreSQL schema rules.
"""
import os
import csv
import json
import uuid
import re
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "supabase_sample_data"

def is_valid_uuid(val):
    if not val or val == "null" or val == "NULL":
        return True # Handled by nullability check
    try:
        uuid.UUID(str(val).strip())
        return True
    except (ValueError, AttributeError):
        return False

def is_valid_date(val):
    if not val or val == "null" or val == "NULL":
        return True
    val = val.strip()
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S%z"):
        try:
            # Handle ISO with timezone e.g. 18:56:20+00 or 18:56:20+00:00
            clean_val = re.sub(r'(\d{2}:\d{2}:\d{2})([+-]\d{2})$', r'\1\2:00', val)
            clean_val = re.sub(r'([+-]\d{2}):(\d{2})$', r'\1\2', clean_val)
            clean_val = re.sub(r'\.\d+', '', clean_val) # strip microseconds
            datetime.strptime(clean_val, fmt)
            return True
        except ValueError:
            pass
    return False

def is_valid_bool(val):
    if not val or val == "null" or val == "NULL":
        return True
    return str(val).strip().lower() in ("true", "false", "t", "f", "1", "0")

def is_valid_int(val):
    if not val or val == "null" or val == "NULL":
        return True
    try:
        int(str(val).strip())
        return True
    except ValueError:
        return False

def is_valid_float(val):
    if not val or val == "null" or val == "NULL":
        return True
    try:
        float(str(val).strip())
        return True
    except ValueError:
        return False

def validate_all_csvs():
    tables = [
        "departments", "programs", "time_slots", "rooms", "elective_groups",
        "profiles", "faculty_details", "faculty_availability", "faculty_leaves",
        "subjects", "elective_group_subjects", "sections", "student_enrollments",
        "subject_assignments", "timetable_versions", "timetable_entries",
        "attendance", "conflicts", "notifications", "admin_activity", "audit_logs"
    ]

    # Store loaded tables for referential checks
    records = {}
    pks_by_table = {}
    validation_results = {}

    # Phase A: Load and Validate Single-Table Data
    for tbl in tables:
        fpath = DATA_DIR / f"{tbl}.csv"
        if not fpath.exists():
            validation_results[tbl] = {"status": "MISSING", "error": f"File {fpath.name} not found"}
            continue

        with open(fpath, "r", encoding="utf-8", errors="replace") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        headers = reader.fieldnames or []
        records[tbl] = rows
        pks_by_table[tbl] = set()

        total_records = len(rows)
        duplicate_pks = 0
        uuid_errors = 0
        null_pk_errors = 0
        type_errors = []

        for idx, r in enumerate(rows, start=1):
            pk_val = r.get("id", "").strip() if "id" in r else None
            if not pk_val or pk_val in ("null", "NULL", ""):
                null_pk_errors += 1
            else:
                if pk_val in pks_by_table[tbl]:
                    duplicate_pks += 1
                else:
                    pks_by_table[tbl].add(pk_val)

                if not is_valid_uuid(pk_val):
                    uuid_errors += 1

            # Type validations on common column patterns
            for k, v in r.items():
                if not v or v in ("null", "NULL", ""):
                    continue
                k_lower = k.lower()
                if k_lower.endswith("_id") or k_lower in ("admin_id", "entry1_id", "entry2_id"):
                    if not is_valid_uuid(v):
                        type_errors.append(f"Row {idx} col {k}: invalid UUID '{v}'")
                elif k_lower.startswith("is_") or k_lower.startswith("has_"):
                    if not is_valid_bool(v):
                        type_errors.append(f"Row {idx} col {k}: invalid boolean '{v}'")
                elif k_lower.endswith("_at") or k_lower.endswith("_date") or k_lower == "date":
                    if not is_valid_date(v):
                        type_errors.append(f"Row {idx} col {k}: invalid date/time '{v}'")
                elif k_lower in ("capacity", "semester", "strength", "hours_per_week", "credits", "slot_number", "duration_years", "total_semesters", "max_hours_per_week", "max_consecutive_classes"):
                    if not is_valid_int(v):
                        type_errors.append(f"Row {idx} col {k}: invalid integer '{v}'")
                elif k_lower == "fitness_score":
                    if not is_valid_float(v):
                        type_errors.append(f"Row {idx} col {k}: invalid float '{v}'")

        validation_results[tbl] = {
            "total_records": total_records,
            "unique_pks": len(pks_by_table[tbl]),
            "duplicate_pks": duplicate_pks,
            "null_pks": null_pk_errors,
            "uuid_errors": uuid_errors,
            "type_error_count": len(type_errors),
            "type_error_sample": type_errors[:5],
            "headers": headers
        }

    # Phase B: Referential Foreign-Key Validation
    fk_relationships = [
        ("programs", "department_id", "departments", True),
        ("profiles", "department_id", "departments", False),
        ("departments", "hod_id", "profiles", False),
        ("faculty_details", "profile_id", "profiles", True),
        ("faculty_availability", "faculty_id", "profiles", True),
        ("faculty_availability", "time_slot_id", "time_slots", True),
        ("faculty_leaves", "faculty_id", "profiles", True),
        ("faculty_leaves", "approved_by", "profiles", False),
        ("subjects", "department_id", "departments", True),
        ("elective_group_subjects", "elective_group_id", "elective_groups", True),
        ("elective_group_subjects", "subject_id", "subjects", True),
        ("sections", "program_id", "programs", True),
        ("sections", "class_teacher_id", "profiles", False),
        ("student_enrollments", "student_id", "profiles", True),
        ("student_enrollments", "section_id", "sections", True),
        ("subject_assignments", "subject_id", "subjects", True),
        ("subject_assignments", "faculty_id", "profiles", True),
        ("subject_assignments", "section_id", "sections", True),
        ("timetable_versions", "generated_by", "profiles", False),
        ("timetable_entries", "version_id", "timetable_versions", True),
        ("timetable_entries", "section_id", "sections", True),
        ("timetable_entries", "subject_assignment_id", "subject_assignments", True),
        ("timetable_entries", "room_id", "rooms", True),
        ("timetable_entries", "time_slot_id", "time_slots", True),
        ("attendance", "timetable_entry_id", "timetable_entries", True),
        ("attendance", "student_id", "profiles", True),
        ("attendance", "marked_by", "profiles", False),
        ("conflicts", "version_id", "timetable_versions", True),
        ("conflicts", "entry1_id", "timetable_entries", False),
        ("conflicts", "entry2_id", "timetable_entries", False),
        ("conflicts", "resolved_by", "profiles", False),
        ("notifications", "user_id", "profiles", True),
        ("admin_activity", "admin_id", "profiles", False),
        ("audit_logs", "user_id", "profiles", False),
    ]

    fk_results = []
    total_fk_checks = 0
    total_fk_violations = 0

    for child_tbl, fk_col, parent_tbl, is_mandatory in fk_relationships:
        child_rows = records.get(child_tbl, [])
        parent_pks = pks_by_table.get(parent_tbl, set())
        
        missing_refs = []
        null_count = 0
        valid_refs = 0

        for idx, r in enumerate(child_rows, start=1):
            total_fk_checks += 1
            fk_val = r.get(fk_col, "").strip() if fk_col in r else ""
            if not fk_val or fk_val in ("null", "NULL", ""):
                null_count += 1
                if is_mandatory:
                    missing_refs.append(f"Row {idx}: Mandatory FK '{fk_col}' is NULL/empty")
                    total_fk_violations += 1
            else:
                if fk_val in parent_pks:
                    valid_refs += 1
                else:
                    missing_refs.append(f"Row {idx}: '{fk_val}' not found in {parent_tbl}.id")
                    total_fk_violations += 1

        fk_results.append({
            "child_table": child_tbl,
            "fk_column": fk_col,
            "parent_table": parent_tbl,
            "is_mandatory": is_mandatory,
            "total_checked": len(child_rows),
            "valid_references": valid_refs,
            "null_references": null_count,
            "violation_count": len(missing_refs),
            "sample_violations": missing_refs[:5]
        })

    # Save output
    output_data = {
        "summary": {
            "total_tables": len(tables),
            "total_records_audited": sum(v.get("total_records", 0) for v in validation_results.values()),
            "total_duplicate_pks": sum(v.get("duplicate_pks", 0) for v in validation_results.values()),
            "total_uuid_errors": sum(v.get("uuid_errors", 0) for v in validation_results.values()),
            "total_fk_checks": total_fk_checks,
            "total_fk_violations": total_fk_violations
        },
        "table_validation": validation_results,
        "fk_validation": fk_results
    }

    with open(BASE_DIR / "scripts" / "validation" / "validation_summary.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)

    print("=" * 80)
    print("DATA & REFERENTIAL INTEGRITY VALIDATION SUMMARY")
    print("=" * 80)
    print(f"Total Tables Audited    : {output_data['summary']['total_tables']}")
    print(f"Total Records Audited   : {output_data['summary']['total_records_audited']}")
    print(f"Total Duplicate PKs     : {output_data['summary']['total_duplicate_pks']}")
    print(f"Total UUID Format Errors: {output_data['summary']['total_uuid_errors']}")
    print(f"Total FK Checks Executed: {output_data['summary']['total_fk_checks']}")
    print(f"Total FK Violations     : {output_data['summary']['total_fk_violations']}")
    print()

    print(f"{'Table':<25} | {'Records':<8} | {'Dup PKs':<8} | {'UUID Errs':<10} | {'Type Errs':<10}")
    print("-" * 80)
    for tbl, res in validation_results.items():
        print(f"{tbl:<25} | {res['total_records']:<8} | {res['duplicate_pks']:<8} | {res['uuid_errors']:<10} | {res['type_error_count']:<10}")

    print()
    print("FOREIGN KEY RELATIONSHIPS AUDIT:")
    print("-" * 80)
    for fk in fk_results:
        status = "PASSED" if fk["violation_count"] == 0 else f"FAILED ({fk['violation_count']})"
        print(f"[{status:12}] {fk['child_table']}.{fk['fk_column']} -> {fk['parent_table']}.id (Valid: {fk['valid_references']}, Nulls: {fk['null_references']})")

if __name__ == "__main__":
    validate_all_csvs()
