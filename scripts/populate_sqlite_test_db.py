import sqlite3
import csv
import os
import glob

db_path = r"D:\ATT\att.db"
dataset_dir = r"D:\ATT\amrita_mysuru_testing_dataset"

print(f"Populating {db_path} from CSV dataset...")
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Find all CSV files in dataset
csv_files = glob.glob(os.path.join(dataset_dir, "**", "*.csv"), recursive=True)

loaded_tables = 0
for csv_path in csv_files:
    table_name = os.path.splitext(os.path.basename(csv_path))[0].lower()
    if table_name in ("dataset_summary", "source_registry"):
        continue

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        try:
            headers = next(reader)
        except StopIteration:
            continue

        sanitized_headers = [h.strip().replace(" ", "_").replace("-", "_").replace(".", "_") for h in headers]
        col_defs = ", ".join([f'"{h}" TEXT' for h in sanitized_headers])
        
        c.execute(f'DROP TABLE IF EXISTS "{table_name}";')
        c.execute(f'CREATE TABLE "{table_name}" ({col_defs});')

        placeholders = ", ".join(["?"] * len(sanitized_headers))
        rows = [row for row in reader if len(row) == len(sanitized_headers)]
        if rows:
            c.executemany(f'INSERT INTO "{table_name}" VALUES ({placeholders});', rows)
        
        print(f"  [+] Loaded table '{table_name}': {len(rows)} records")
        loaded_tables += 1

conn.commit()
conn.close()
print(f"Successfully populated {loaded_tables} tables into {db_path} ({os.path.getsize(db_path)} bytes)!")
