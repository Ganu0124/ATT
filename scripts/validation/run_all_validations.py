"""
run_all_validations.py — Master Validation Runner for Phase 2
Executes all non-destructive schema, dataset, referential, and infrastructure validations.
"""
import sys
import subprocess
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
VAL_DIR = BASE_DIR / "scripts" / "validation"

def run_script(script_name):
    script_path = VAL_DIR / script_name
    print(f"\n[RUNNING] {script_name}...")
    start = time.time()
    res = subprocess.run(
        [sys.executable, str(script_path)],
        capture_output=True,
        text=True,
        cwd=str(BASE_DIR)
    )
    elapsed = time.time() - start
    status = "SUCCESS" if res.returncode == 0 else "FAILED"
    print(f"[{status}] {script_name} completed in {elapsed:.2f}s")
    if res.returncode != 0:
        print(res.stderr)
    return res.returncode == 0, res.stdout, elapsed

def main():
    print("=" * 80)
    print("ATT 2.0: MASTER PHASE 2 VALIDATION SUITE (DRY-RUN)")
    print("=" * 80)

    scripts = [
        ("schema_verifier.py", "3-Way Schema Verification (SQL, Prisma, SQLAlchemy)"),
        ("dataset_comparator.py", "CSV Dataset Comparison Matrix"),
        ("data_validator.py", "21-Table Data & Referential Foreign-Key Audit"),
        ("amrita_dataset_verifier.py", "Amrita Mysuru Testing Dataset Classification"),
        ("build_campus_room_inventory.py", "Campus Room Inventory & Floor Directory Generation"),
    ]

    results = []
    all_passed = True

    for sname, desc in scripts:
        ok, out, elapsed = run_script(sname)
        results.append((sname, desc, ok, elapsed))
        if not ok:
            all_passed = False

    print("\n" + "=" * 80)
    print("VALIDATION EXECUTION SUMMARY")
    print("=" * 80)
    for sname, desc, ok, elapsed in results:
        status_str = "PASSED" if ok else "FAILED"
        print(f"[{status_str:6}] {sname:<35} | {desc:<45} | {elapsed:.2f}s")

    print("\nOVERALL TEST SUITE STATUS:", "PASSED (100%)" if all_passed else "FAILED")
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
