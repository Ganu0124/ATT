import sqlite3
import json

def inspect_dataset():
    conn = sqlite3.connect('D:/ATT/att.db')
    cursor = conn.cursor()
    
    # 1. Departments & Programs
    cursor.execute("SELECT id, name, code FROM departments")
    depts = cursor.fetchall()
    print("=== Departments ===")
    for d in depts:
        print(d)
        
    cursor.execute("SELECT count(*), department FROM programs GROUP BY department")
    print("\n=== Programs by Dept ===")
    for p in cursor.fetchall():
        print(p)
        
    # 2. Semesters & Sections
    cursor.execute("SELECT count(*) FROM semesters")
    print(f"\nTotal Semesters: {cursor.fetchone()[0]}")
    cursor.execute("SELECT count(*) FROM sections")
    print(f"Total Sections: {cursor.fetchone()[0]}")
    cursor.execute("SELECT department, count(*) FROM sections GROUP BY department")
    print("Sections by Dept:")
    for s in cursor.fetchall():
        print(s)
        
    # 3. Subjects & Requirements
    cursor.execute("PRAGMA table_info(subjects)")
    print("\nSubjects Columns:", [c[1] for c in cursor.fetchall()])
    cursor.execute("SELECT count(*), subject_type FROM subjects GROUP BY subject_type")
    print("Subjects by Type:", cursor.fetchall())
    cursor.execute("SELECT count(*), credits FROM subjects GROUP BY credits ORDER BY credits")
    print("Subjects by Credits:", cursor.fetchall())
    
    # 4. Faculty & Designations
    cursor.execute("SELECT count(*), designation FROM faculty GROUP BY designation")
    print("\nFaculty by Designation:", cursor.fetchall())
    cursor.execute("SELECT count(*), department FROM faculty GROUP BY department")
    print("Faculty by Department:", cursor.fetchall())
    cursor.execute("SELECT count(*), qualification FROM faculty GROUP BY qualification")
    print("Faculty by Qualification:", cursor.fetchall())
    cursor.execute("SELECT count(*) FROM faculty_availability WHERE available = 0")
    print("Unavailable faculty-slots:", cursor.fetchone()[0])
    cursor.execute("SELECT count(*) FROM faculty_preferences")
    print("Total faculty preferences:", cursor.fetchone()[0])
    
    # 5. Rooms & Capacities
    cursor.execute("SELECT room_type, count(*), min(capacity), avg(capacity), max(capacity) FROM rooms GROUP BY room_type")
    print("\nRooms by Type (count, min_cap, avg_cap, max_cap):")
    for r in cursor.fetchall():
        print(r)
        
    # 6. Time slots & Constraints
    cursor.execute("PRAGMA table_info(time_slots)")
    ts_cols = [c[1] for c in cursor.fetchall()]
    print("\nTime slots columns:", ts_cols)
    cursor.execute("SELECT * FROM time_slots")
    for ts in cursor.fetchall():
        print(ts)
        
    cursor.execute("PRAGMA table_info(constraints)")
    print("\nConstraints columns:", [c[1] for c in cursor.fetchall()])
    cursor.execute("SELECT * FROM constraints")
    for row in cursor.fetchall():
        print(row)
        
    # 7. Timetable inputs / expected output / locked slots
    cursor.execute("PRAGMA table_info(timetable_input)")
    print("\nTimetable input columns:", [c[1] for c in cursor.fetchall()])
    cursor.execute("SELECT count(*) FROM timetable_input")
    print("Total timetable inputs:", cursor.fetchone()[0])
    
    conn.close()

if __name__ == '__main__':
    inspect_dataset()
