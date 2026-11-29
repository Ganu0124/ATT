"""
build_campus_room_inventory.py — Generates:
1. campus_room_inventory.csv
2. campus_floor_directory.csv
3. campus_room_verification.csv
"""
import os
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
OUT_DIR = BASE_DIR

def build_inventory():
    # 1. Load verified labs from amrita dataset
    labs_file = BASE_DIR / "amrita_mysuru_testing_dataset" / "03_infrastructure" / "labs.csv"
    rooms_file = BASE_DIR / "amrita_mysuru_testing_dataset" / "03_infrastructure" / "rooms.csv"
    facilities_file = BASE_DIR / "amrita_mysuru_testing_dataset" / "03_infrastructure" / "facilities.csv"
    sb_rooms_file = BASE_DIR / "supabase_sample_data" / "rooms.csv"

    inventory = []

    # 1. Verified Specialized Laboratories
    if labs_file.exists():
        with open(labs_file, "r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                is_verified = r.get("data_source") == "OFFICIAL_VERIFIED"
                r_type = "Computer Laboratory" if "Computer" in r["lab_name"] or "Programming" in r["lab_name"] or "Data Science" in r["lab_name"] or "Cyber" in r["lab_name"] or "Database" in r["lab_name"] else "Specialized Laboratory"
                
                # Floor estimation from room number CL-101 -> Floor 1, VM-201 -> Floor 2, SC-301 -> Floor 3
                num = r["room_number"]
                floor = 1
                if "-1" in num or "10" in num: floor = 1
                elif "-2" in num or "20" in num: floor = 2
                elif "-3" in num or "30" in num: floor = 3
                elif "-4" in num or "40" in num: floor = 4

                inventory.append({
                    "room_code": r["room_number"],
                    "building": "Block 1",
                    "floor": floor,
                    "department": r["department"],
                    "room_name": r["lab_name"],
                    "room_type": r_type,
                    "capacity": r["capacity"],
                    "facilities": f"{r['equipment']}; {r.get('software','')}".strip("; "),
                    "verification_status": "Verified" if is_verified else "Requires Manual Verification",
                    "source_reference": "Amrita Mysuru Verified Portal" if is_verified else "Synthetic Benchmark",
                    "source_image": "PENDING_BLUEPRINT_PHOTO"
                })

    # 2. Verified Facilities
    if facilities_file.exists():
        with open(facilities_file, "r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                is_verified = r.get("data_source") == "OFFICIAL_VERIFIED"
                fname = r["facility_name"]
                rtype = "Other Facility"
                if "Auditorium" in fname or "Hall" in fname:
                    rtype = "Specialized Laboratory" if "Lab" in fname else "General Classroom" if "Seminar" in fname else "Other Facility"

                inventory.append({
                    "room_code": r["facility_id"],
                    "building": "Block 1" if "Main" in r["building"] or "Computing" in r["building"] else r["building"],
                    "floor": 1 if "Amriteshwari" in fname else 2 if "Seminar" in fname else 1,
                    "department": "Campus Facility",
                    "room_name": fname,
                    "room_type": rtype,
                    "capacity": r["capacity"],
                    "facilities": r["description"],
                    "verification_status": "Verified" if is_verified else "Requires Manual Verification",
                    "source_reference": "Amrita Mysuru Verified Portal",
                    "source_image": "PENDING_BLUEPRINT_PHOTO"
                })

    # 3. Classrooms from rooms.csv
    if rooms_file.exists():
        with open(rooms_file, "r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["room_id"] == "RM_AMRITESHWARI": # Already handled in facilities
                    continue
                rtype = "General Classroom"
                if "Laboratory" in r["room_type"] or "Lab" in r["room_name"]:
                    rtype = "Computer Laboratory" if "CO-" in r["room_number"] else "Specialized Laboratory"
                elif "Seminar" in r["room_name"] or "Seminar" in r["room_type"]:
                    rtype = "General Classroom"

                inventory.append({
                    "room_code": r["room_number"],
                    "building": "Block 1",
                    "floor": int(r["floor"]) if r["floor"].isdigit() else 1,
                    "department": r["department"],
                    "room_name": r["room_name"],
                    "room_type": rtype,
                    "capacity": r["capacity"],
                    "facilities": r["equipment"],
                    "verification_status": "Requires Manual Verification",
                    "source_reference": "Academic Infrastructure Benchmark",
                    "source_image": "PENDING_BLUEPRINT_PHOTO"
                })

    # Write campus_room_inventory.csv
    inv_path = BASE_DIR / "campus_room_inventory.csv"
    headers = ["room_code", "building", "floor", "department", "room_name", "room_type", "capacity", "facilities", "verification_status", "source_reference", "source_image"]
    with open(inv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for r in inventory:
            writer.writerow(r)
    print(f"Generated campus_room_inventory.csv with {len(inventory)} spaces.")

    # Write campus_floor_directory.csv (Block 1 Ground to 3rd floor)
    floor_dir_path = BASE_DIR / "campus_floor_directory.csv"
    with open(floor_dir_path, "w", newline="", encoding="utf-8") as f:
        f_headers = ["building", "floor_level", "floor_name", "room_code", "room_name", "department", "room_type", "capacity", "verification_status"]
        writer = csv.DictWriter(f, fieldnames=f_headers)
        writer.writeheader()
        for r in sorted(inventory, key=lambda x: (x["building"], x["floor"], x["room_code"])):
            floor_name = "Ground Floor" if r["floor"] == 1 else f"Floor {r['floor']}"
            if r["floor"] == 2: floor_name = "First Floor"
            elif r["floor"] == 3: floor_name = "Second Floor"
            elif r["floor"] == 4: floor_name = "Third Floor"
            
            writer.writerow({
                "building": r["building"],
                "floor_level": r["floor"],
                "floor_name": floor_name,
                "room_code": r["room_code"],
                "room_name": r["room_name"],
                "department": r["department"],
                "room_type": r["room_type"],
                "capacity": r["capacity"],
                "verification_status": r["verification_status"]
            })
    print(f"Generated campus_floor_directory.csv.")

    # Write campus_room_verification.csv (Audit of verified vs pending blueprint photos)
    verif_path = BASE_DIR / "campus_room_verification.csv"
    with open(verif_path, "w", newline="", encoding="utf-8") as f:
        v_headers = ["room_code", "room_name", "building", "floor", "department", "room_type", "verification_status", "missing_asset_flag", "remediation_action"]
        writer = csv.DictWriter(f, fieldnames=v_headers)
        writer.writeheader()
        for r in inventory:
            writer.writerow({
                "room_code": r["room_code"],
                "room_name": r["room_name"],
                "building": r["building"],
                "floor": r["floor"],
                "department": r["department"],
                "room_type": r["room_type"],
                "verification_status": r["verification_status"],
                "missing_asset_flag": "TRUE" if r["verification_status"] != "Verified" else "FALSE",
                "remediation_action": "Ready for Timetable Allocation" if r["verification_status"] == "Verified" else "Cross-reference against blueprint photograph when supplied"
            })
    print(f"Generated campus_room_verification.csv.")

if __name__ == "__main__":
    build_inventory()
