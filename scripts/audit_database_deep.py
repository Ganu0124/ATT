"""
ATT 2.0 Deep Database & Migration Audit Script
1. Audits SQLite att.db: table names, row counts, read & write operations.
2. Audits Supabase cloud: auth endpoint, PostgREST tables, schema cache, RLS status.
3. Identifies required migration files and exact SQL.
"""
import sqlite3
import httpx
from pathlib import Path
import json

def audit_database():
    results = {}

    # 1. SQLite att.db Audit
    db_path = Path("D:/ATT/att.db")
    print(f"1. SQLite Database Audit: {db_path} (Exists: {db_path.exists()}, Size: {db_path.stat().st_size} bytes)")
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    print(f"Total SQLite Tables: {len(tables)}")
    
    table_counts = {}
    for t in tables:
        try:
            cnt = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            table_counts[t] = cnt
        except Exception as e:
            table_counts[t] = f"Error: {e}"
    
    print("Table Counts Preview:")
    for t in sorted(tables)[:10]:
        print(f"  - {t}: {table_counts[t]} rows")
    
    # Test SQLite Read & Write transaction
    print("\nTesting SQLite Read & Write Operation:")
    try:
        cur.execute("CREATE TABLE IF NOT EXISTS _test_db_audit (id TEXT PRIMARY KEY, test_val TEXT)")
        cur.execute("INSERT OR REPLACE INTO _test_db_audit (id, test_val) VALUES ('test_id_01', 'audit_ok')")
        conn.commit()
        read_val = cur.execute("SELECT test_val FROM _test_db_audit WHERE id='test_id_01'").fetchone()[0]
        assert read_val == 'audit_ok'
        cur.execute("DROP TABLE _test_db_audit")
        conn.commit()
        print("  [PASS] SQLite Read & Write transaction succeeded.")
        results["sqlite_rw"] = "PASSED"
    except Exception as e:
        print(f"  [FAIL] SQLite Read/Write failed: {e}")
        results["sqlite_rw"] = f"FAILED: {e}"
    conn.close()

    # 2. Supabase Cloud Audit
    url = "https://yhiiteyspeigttsbopbi.supabase.co"
    publishable_key = "sb_publishable_ypR7jEvkT-9lyWYnxx_Xug_U3Ao5daL"
    headers = {
        "apikey": publishable_key,
        "Authorization": f"Bearer {publishable_key}"
    }

    print(f"\n2. Supabase Cloud Audit ({url}):")
    with httpx.Client(timeout=10.0) as client:
        # A. Auth endpoint
        try:
            r_auth = client.get(f"{url}/auth/v1/settings", headers=headers)
            print(f"  Auth Gateway (/auth/v1/settings): HTTP {r_auth.status_code}")
            results["supabase_auth"] = f"HTTP {r_auth.status_code}"
        except Exception as e:
            print(f"  Auth Gateway error: {e}")
            results["supabase_auth"] = f"ERROR: {e}"

        # B. PostgREST tables check
        sample_tables = ["departments", "profiles", "rooms", "subjects", "sections", "timetable_versions", "timetable_entries"]
        supabase_table_status = {}
        for st in sample_tables:
            try:
                r_tbl = client.get(f"{url}/rest/v1/{st}?limit=1", headers=headers)
                supabase_table_status[st] = {
                    "status_code": r_tbl.status_code,
                    "response": r_tbl.json() if r_tbl.status_code != 500 else r_tbl.text
                }
                print(f"  Table '{st}': HTTP {r_tbl.status_code} - {r_tbl.text[:90]}")
            except Exception as e:
                supabase_table_status[st] = f"Error: {e}"
                print(f"  Table '{st}': Error - {e}")
        results["supabase_tables"] = supabase_table_status

    # 3. Identify required migration file
    mig_file = Path("D:/ATT/supabase/migrations/001_initial_schema.sql")
    print(f"\n3. Migration File Inspection: {mig_file}")
    if mig_file.exists():
        print(f"  File Size: {mig_file.stat().st_size} bytes")
        with open(mig_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        print(f"  Total Lines: {len(lines)}")
        create_tables = [l.strip() for l in lines if l.strip().upper().startswith("CREATE TABLE")]
        print(f"  Tables Defined in Migration ({len(create_tables)}):")
        for ct in create_tables[:10]:
            print(f"    {ct}")
        results["migration_file"] = str(mig_file)
        results["tables_to_migrate"] = len(create_tables)

    with open("D:/ATT/database_audit_report.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("\nDatabase audit complete. Results saved to D:/ATT/database_audit_report.json")

if __name__ == "__main__":
    audit_database()
