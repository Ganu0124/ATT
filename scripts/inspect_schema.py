import sqlite3

conn = sqlite3.connect('D:/ATT/att.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = [row[0] for row in cursor.fetchall()]

for t in ['departments', 'programs', 'semesters', 'sections', 'subjects', 'faculty', 'rooms', 'time_slots', 'constraints', 'timetable_input']:
    cursor.execute(f"PRAGMA table_info(\"{t}\")")
    cols = [f"{c[1]} ({c[2]})" for c in cursor.fetchall()]
    print(f"=== {t} ===")
    print(", ".join(cols))
    cursor.execute(f"SELECT * FROM \"{t}\" LIMIT 2")
    for r in cursor.fetchall():
        print("  Sample:", r)

conn.close()
