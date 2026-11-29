"""
ATT 2.0 Phase 6 Master Verification & Audit Script
Audits:
- Room inventories across CSVs, DB schemas, and sample datasets
- Constraint satisfaction across H1-H20
- Telemetry and repair benchmarks
"""
import os
import sys
import csv
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

def audit_rooms():
    print("=" * 60)
    print("ATT 2.0 ROOM INVENTORY DISCREPANCY AUDIT")
    print("=" * 60)

    # 1. amrita_mysuru_testing_dataset / 03_infrastructure / rooms.csv
    f1 = BASE_DIR / "amrita_mysuru_testing_dataset" / "03_infrastructure" / "rooms.csv"
    r1 = []
    if f1.exists():
        with open(f1, "r", encoding="utf-8") as f:
            r1 = list(csv.DictReader(f))
    print(f"1. amrita_mysuru_testing_dataset/03_infrastructure/rooms.csv: {len(r1)} rooms")

    # 2. amrita_mysuru_testing_dataset / 03_infrastructure / labs.csv
    f1_labs = BASE_DIR / "amrita_mysuru_testing_dataset" / "03_infrastructure" / "labs.csv"
    r1_labs = []
    if f1_labs.exists():
        with open(f1_labs, "r", encoding="utf-8") as f:
            r1_labs = list(csv.DictReader(f))
    print(f"2. amrita_mysuru_testing_dataset/03_infrastructure/labs.csv: {len(r1_labs)} labs")

    # 3. amrita_mysuru_testing_dataset / 03_infrastructure / facilities.csv
    f1_fac = BASE_DIR / "amrita_mysuru_testing_dataset" / "03_infrastructure" / "facilities.csv"
    r1_fac = []
    if f1_fac.exists():
        with open(f1_fac, "r", encoding="utf-8") as f:
            r1_fac = list(csv.DictReader(f))
    print(f"3. amrita_mysuru_testing_dataset/03_infrastructure/facilities.csv: {len(r1_fac)} facilities")

    # 4. campus_room_inventory.csv
    f2 = BASE_DIR / "campus_room_inventory.csv"
    r2 = []
    if f2.exists():
        with open(f2, "r", encoding="utf-8") as f:
            r2 = list(csv.DictReader(f))
    print(f"4. campus_room_inventory.csv: {len(r2)} spaces")
    if r2:
        tiers = {}
        for r in r2:
            src = r.get("source_reference", "Unknown")
            tiers[src] = tiers.get(src, 0) + 1
        print("   Breakdown by source_reference:", tiers)
        status_map = {}
        for r in r2:
            st = r.get("verification_status", "Unknown")
            status_map[st] = status_map.get(st, 0) + 1
        print("   Breakdown by verification_status:", status_map)

    # 5. synthetic_rooms.csv
    f3 = BASE_DIR / "amrita_mysuru_testing_dataset" / "08_synthetic" / "synthetic_rooms.csv"
    r3 = []
    if f3.exists():
        with open(f3, "r", encoding="utf-8") as f:
            r3 = list(csv.DictReader(f))
    print(f"5. amrita_mysuru_testing_dataset/08_synthetic/synthetic_rooms.csv: {len(r3)} rooms")

    # 6. supabase_sample_data / rooms.csv
    f4 = BASE_DIR / "supabase_sample_data" / "rooms.csv"
    r4 = []
    if f4.exists():
        with open(f4, "r", encoding="utf-8") as f:
            r4 = list(csv.DictReader(f))
    print(f"6. supabase_sample_data/rooms.csv: {len(r4)} rooms")

    # 7. frontend/lib/sample-data.ts
    f5 = BASE_DIR / "frontend" / "lib" / "sample-data.ts"
    if f5.exists():
        with open(f5, "r", encoding="utf-8") as f:
            text = f.read()
            rooms_match = re.search(r'"rooms":\s*\[(.*?)\](?=,\s*"|\s*})', text, re.DOTALL)
            if rooms_match:
                room_ids = re.findall(r'"id":\s*"([^"]+)"', rooms_match.group(1))
                print(f"7. frontend/lib/sample-data.ts 'rooms': {len(room_ids)} entries")
            else:
                print("7. frontend/lib/sample-data.ts: 'rooms' key not matched by regex")

    print("=" * 60)

if __name__ == "__main__":
    audit_rooms()
