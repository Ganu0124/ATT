import sqlite3
import os
import time
import shutil

source_db = r"D:\ATT\att.db"
backup_db = r"D:\ATT\backups\drill_backup_test.db"
restore_db = r"D:\ATT\backups\drill_restore_test.db"

print("=== EXECUTING DATABASE RESTORE DRILL (ISOLATED TIER) ===")

if not os.path.exists(source_db):
    print(f"[-] Source database not found: {source_db}")
    exit(1)

# Step 1: Create backup
t0 = time.perf_counter()
shutil.copy2(source_db, backup_db)
backup_duration = time.perf_counter() - t0
print(f"[+] Step 1: Created backup snapshot: {backup_db} in {backup_duration:.4f}s ({os.path.getsize(backup_db)} bytes)")

# Step 2: Verify integrity of backup
conn_bak = sqlite3.connect(backup_db)
c_bak = conn_bak.cursor()
c_bak.execute("PRAGMA integrity_check;")
integrity = c_bak.fetchone()[0]
conn_bak.close()
print(f"[+] Step 2: Backup integrity check: {integrity}")

# Step 3: Restore into isolated test database
t1 = time.perf_counter()
shutil.copy2(backup_db, restore_db)
restore_duration = time.perf_counter() - t1
print(f"[+] Step 3: Restored into isolated database: {restore_db} in {restore_duration:.4f}s")

# Step 4: Verify tables in restored database
conn_res = sqlite3.connect(restore_db)
c_res = conn_res.cursor()
c_res.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
tables = [r[0] for r in c_res.fetchall()]
print(f"[+] Step 4: Restored database contains {len(tables)} tables: {tables}")

# Step 5: Compare record counts
print("[+] Step 5: Comparing record counts between source and restored database:")
conn_src = sqlite3.connect(source_db)
c_src = conn_src.cursor()
mismatches = 0
for t in tables:
    c_src.execute(f"SELECT COUNT(*) FROM {t};")
    src_cnt = c_src.fetchone()[0]
    c_res.execute(f"SELECT COUNT(*) FROM {t};")
    res_cnt = c_res.fetchone()[0]
    match = (src_cnt == res_cnt)
    if not match:
        mismatches += 1
    print(f"    - Table '{t}': Source={src_cnt}, Restored={res_cnt} -> {'MATCH' if match else 'MISMATCH'}")

# Step 6: Run sample read-only queries
print("[+] Step 6: Running sample read-only application queries on restored database:")
c_res.execute("SELECT subject_code, subject_name FROM subjects LIMIT 3;")
for row in c_res.fetchall():
    print(f"    - Sample Subject: {row[0]} - {row[1]}")

conn_src.close()
conn_res.close()

# Step 7: Clean up drill artifacts
print("[+] Step 7: Safely cleaning up drill test databases...")
if os.path.exists(backup_db):
    os.remove(backup_db)
if os.path.exists(restore_db):
    os.remove(restore_db)

print(f"[+] Drill completed successfully! Backup Time: {backup_duration:.4f}s, Restore Time: {restore_duration:.4f}s, Mismatches: {mismatches}")
