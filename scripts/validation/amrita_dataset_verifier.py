"""
amrita_dataset_verifier.py — Deep verification of amrita_mysuru_testing_dataset/
Classifies official verified institutional data vs synthetic benchmarking data.
"""
import os
import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
AMRITA_DIR = BASE_DIR / "amrita_mysuru_testing_dataset"

def audit_file(filepath):
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    total = len(rows)
    verified_count = 0
    synthetic_count = 0
    unknown_count = 0

    for r in rows:
        ds = r.get("data_source", "").strip()
        if ds == "OFFICIAL_VERIFIED":
            verified_count += 1
        elif ds == "SYNTHETIC_TEST_DATA":
            synthetic_count += 1
        else:
            unknown_count += 1

    return {
        "file": filepath.name,
        "category": filepath.parent.name,
        "total_records": total,
        "official_verified": verified_count,
        "synthetic_test_data": synthetic_count,
        "other_source": unknown_count,
        "headers": reader.fieldnames or [],
        "sample": rows[:2] if rows else []
    }

def main():
    results = []
    category_summary = {}

    for root, _, files in os.walk(AMRITA_DIR):
        for f in sorted(files):
            if f.endswith(".csv") and f != "dataset_summary.csv":
                fp = Path(root) / f
                audit = audit_file(fp)
                results.append(audit)
                
                cat = audit["category"]
                if cat not in category_summary:
                    category_summary[cat] = {"files": 0, "total": 0, "verified": 0, "synthetic": 0}
                category_summary[cat]["files"] += 1
                category_summary[cat]["total"] += audit["total_records"]
                category_summary[cat]["verified"] += audit["official_verified"]
                category_summary[cat]["synthetic"] += audit["synthetic_test_data"]

    # Specific deep dive on 03_infrastructure
    rooms_file = AMRITA_DIR / "03_infrastructure" / "rooms.csv"
    labs_file = AMRITA_DIR / "03_infrastructure" / "labs.csv"
    facilities_file = AMRITA_DIR / "03_infrastructure" / "facilities.csv"

    def read_csv_rows(p):
        if not p.exists():
            return []
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            return list(csv.DictReader(f))

    rooms_data = read_csv_rows(rooms_file)
    labs_data = read_csv_rows(labs_file)
    facilities_data = read_csv_rows(facilities_file)

    out = {
        "category_summary": category_summary,
        "file_details": results,
        "infrastructure": {
            "rooms": {
                "total": len(rooms_data),
                "verified": len([r for r in rooms_data if r.get("data_source") == "OFFICIAL_VERIFIED"]),
                "synthetic": len([r for r in rooms_data if r.get("data_source") == "SYNTHETIC_TEST_DATA"]),
                "buildings": sorted(list({r.get("building") for r in rooms_data if r.get("building")})),
                "floors": sorted(list({int(r.get("floor")) for r in rooms_data if r.get("floor") and r.get("floor").isdigit()})),
                "room_types": sorted(list({r.get("room_type") for r in rooms_data if r.get("room_type")}))
            },
            "labs": {
                "total": len(labs_data),
                "verified": len([l for l in labs_data if l.get("data_source") == "OFFICIAL_VERIFIED"]),
                "synthetic": len([l for l in labs_data if l.get("data_source") == "SYNTHETIC_TEST_DATA"]),
                "types": sorted(list({l.get("lab_type") for l in labs_data if l.get("lab_type")}))
            },
            "facilities": {
                "total": len(facilities_data),
                "verified": len([fa for fa in facilities_data if fa.get("data_source") == "OFFICIAL_VERIFIED"]),
                "names": [fa.get("facility_name") for fa in facilities_data]
            }
        }
    }

    with open(BASE_DIR / "scripts" / "validation" / "amrita_dataset_audit.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("=" * 80)
    print("AMRITA MYSURU TESTING DATASET AUDIT SUMMARY")
    print("=" * 80)
    for cat, s in sorted(category_summary.items()):
        print(f"Category: {cat:<20} | Files: {s['files']:2} | Total: {s['total']:5} | Verified: {s['verified']:4} | Synthetic: {s['synthetic']:4}")

    print("\nINFRASTRUCTURE BREAKDOWN:")
    print(f"Classrooms / Rooms : {out['infrastructure']['rooms']['total']} (Verified: {out['infrastructure']['rooms']['verified']}, Synthetic: {out['infrastructure']['rooms']['synthetic']})")
    print(f"Specialized Labs   : {out['infrastructure']['labs']['total']} (Verified: {out['infrastructure']['labs']['verified']}, Synthetic: {out['infrastructure']['labs']['synthetic']})")
    print(f"Campus Facilities  : {out['infrastructure']['facilities']['total']} (Verified: {out['infrastructure']['facilities']['verified']})")
    print(f"Buildings Included : {out['infrastructure']['rooms']['buildings']}")
    print(f"Floors Included    : {out['infrastructure']['rooms']['floors']}")

if __name__ == "__main__":
    main()
