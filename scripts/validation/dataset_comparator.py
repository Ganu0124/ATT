"""
dataset_comparator.py — Comparative analysis across:
1. dataset/
2. supabase_sample_data/
3. amrita_mysuru_testing_dataset/
"""
import os
import csv
import json
import uuid
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

def is_valid_uuid(val):
    if not val:
        return False
    try:
        uuid.UUID(str(val).strip())
        return True
    except (ValueError, AttributeError):
        return False

def audit_csv_file(fpath):
    with open(fpath, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        try:
            headers = next(reader)
        except StopIteration:
            return {"exists": True, "rows": 0, "cols": 0, "headers": [], "uuid_pks": 0, "total_pks": 0, "duplicate_pks": 0}

        headers = [h.strip() for h in headers]
        rows = list(reader)
        row_count = len(rows)

        pk_col_idx = 0 if "id" in headers else -1
        pks = set()
        duplicate_pks = 0
        uuid_pk_count = 0

        for r in rows:
            if pk_col_idx >= 0 and pk_col_idx < len(r):
                val = r[pk_col_idx].strip()
                if val in pks:
                    duplicate_pks += 1
                else:
                    pks.add(val)
                if is_valid_uuid(val):
                    uuid_pk_count += 1

        return {
            "exists": True,
            "rows": row_count,
            "cols": len(headers),
            "headers": headers,
            "uuid_pks": uuid_pk_count,
            "total_pks": len(pks) + duplicate_pks,
            "duplicate_pks": duplicate_pks,
        }

def scan_directory(dir_path):
    res = {}
    if not os.path.exists(dir_path):
        return res
    for root, _, files in os.walk(dir_path):
        for f in files:
            if f.endswith(".csv"):
                rel_path = os.path.relpath(os.path.join(root, f), dir_path)
                full_path = os.path.join(root, f)
                res[rel_path.replace("\\", "/")] = audit_csv_file(full_path)
    return res

def main():
    dir_dataset = BASE_DIR / "dataset"
    dir_supabase = BASE_DIR / "supabase_sample_data"
    dir_amrita = BASE_DIR / "amrita_mysuru_testing_dataset"

    data_dataset = scan_directory(dir_dataset)
    data_supabase = scan_directory(dir_supabase)
    data_amrita = scan_directory(dir_amrita)

    # 21 official tables
    core_tables = [
        "departments", "programs", "time_slots", "rooms", "elective_groups",
        "profiles", "faculty_details", "faculty_availability", "faculty_leaves",
        "subjects", "elective_group_subjects", "sections", "student_enrollments",
        "subject_assignments", "timetable_versions", "timetable_entries",
        "attendance", "conflicts", "notifications", "admin_activity", "audit_logs"
    ]

    # Load SQL schema columns from schema_verifier
    sql_tables = {}
    schema_diff_path = BASE_DIR / "scripts" / "validation" / "schema_diff.json"
    if schema_diff_path.exists():
        with open(schema_diff_path, "r", encoding="utf-8") as f:
            diff_list = json.load(f)
            for item in diff_list:
                sql_tables[item["table"]] = item

    comparison_matrix = []

    for tbl in core_tables:
        csv_name = f"{tbl}.csv"
        
        # dataset/
        info_d = data_dataset.get(csv_name)
        # supabase_sample_data/
        info_s = data_supabase.get(csv_name)
        
        # Find matching in amrita_mysuru_testing_dataset
        amrita_match = []
        for k, v in data_amrita.items():
            bname = Path(k).stem
            if bname == tbl or bname.rstrip("s") == tbl.rstrip("s"):
                amrita_match.append((k, v))

        # Check compatibility with Supabase SQL schema
        d_compat = "NO"
        s_compat = "YES"
        
        # Check column headers match
        if info_d:
            # check if columns match Supabase
            if tbl in sql_tables:
                # e.g. rooms in dataset has 5 cols, SQL has 13
                if info_d["cols"] < 6 and info_s and info_s["cols"] >= 8:
                    d_compat = "SIMPLIFIED"
                else:
                    d_compat = "PARTIAL"

        comparison_matrix.append({
            "table": tbl,
            "dataset_rows": info_d["rows"] if info_d else 0,
            "dataset_cols": info_d["cols"] if info_d else 0,
            "dataset_headers": info_d["headers"] if info_d else [],
            "supabase_rows": info_s["rows"] if info_s else 0,
            "supabase_cols": info_s["cols"] if info_s else 0,
            "supabase_headers": info_s["headers"] if info_s else [],
            "amrita_matches": [(m[0], m[1]["rows"], m[1]["cols"]) for m in amrita_match],
            "d_compat": d_compat,
            "s_compat": s_compat
        })

    with open(BASE_DIR / "scripts" / "validation" / "dataset_comparison.json", "w", encoding="utf-8") as f:
        json.dump({
            "total_files_dataset": len(data_dataset),
            "total_files_supabase": len(data_supabase),
            "total_files_amrita": len(data_amrita),
            "matrix": comparison_matrix
        }, f, indent=2)

    print("=" * 100)
    print("CSV DATASET COMPARISON SUMMARY")
    print("=" * 100)
    print(f"1. dataset/                     : {len(data_dataset):2} CSV files")
    print(f"2. supabase_sample_data/        : {len(data_supabase):2} CSV files")
    print(f"3. amrita_mysuru_testing_dataset/: {len(data_amrita):2} CSV files")
    print()
    print(f"{'Table':<25} | {'dataset/ (Rows,Cols)':<22} | {'supabase/ (Rows,Cols)':<22} | {'Amrita Matches':<25}")
    print("-" * 100)
    for c in comparison_matrix:
        d_str = f"{c['dataset_rows']} rows, {c['dataset_cols']} cols"
        s_str = f"{c['supabase_rows']} rows, {c['supabase_cols']} cols"
        am_str = ", ".join([f"{Path(m[0]).name} ({m[1]}r)" for m in c["amrita_matches"]]) if c["amrita_matches"] else "None"
        print(f"{c['table']:<25} | {d_str:<22} | {s_str:<22} | {am_str:<25}")

if __name__ == "__main__":
    main()
