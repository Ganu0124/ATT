import sqlite3
import json

def audit_academic_dataset():
    conn = sqlite3.connect('D:/ATT/att.db')
    cursor = conn.cursor()
    
    report = {}
    
    # 1. Departments & Programs
    cursor.execute("SELECT department_id, department_name, school, hod_name FROM departments")
    depts = cursor.fetchall()
    report['departments'] = [{"id": d[0], "name": d[1], "school": d[2], "hod": d[3]} for d in depts]
    
    cursor.execute("SELECT program_id, program_name, department, duration, number_of_semesters FROM programs")
    progs = cursor.fetchall()
    report['programs_count'] = len(progs)
    report['programs'] = [{"id": p[0], "name": p[1], "dept": p[2], "duration": p[3], "semesters": p[4]} for p in progs]
    
    # 2. Semesters & Sections
    cursor.execute("SELECT count(*) FROM semesters")
    report['semesters_count'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT count(*) FROM sections")
    report['sections_count'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT min(CAST(student_count AS INT)), avg(CAST(student_count AS INT)), max(CAST(student_count AS INT)) FROM sections")
    sec_stats = cursor.fetchone()
    report['section_student_stats'] = {"min": sec_stats[0], "avg": round(sec_stats[1], 1), "max": sec_stats[2]}
    
    # 3. Subjects
    cursor.execute("SELECT count(*) FROM subjects")
    report['subjects_count'] = cursor.fetchone()[0]
    cursor.execute("SELECT subject_type, count(*) FROM subjects GROUP BY subject_type")
    report['subjects_by_type'] = dict(cursor.fetchall())
    cursor.execute("SELECT credits, count(*) FROM subjects GROUP BY credits ORDER BY CAST(credits AS INT)")
    report['subjects_by_credits'] = dict(cursor.fetchall())
    cursor.execute("SELECT avg(CAST(lecture_hours AS INT)), avg(CAST(tutorial_hours AS INT)), avg(CAST(practical_hours AS INT)), avg(CAST(lab_hours AS INT)), avg(CAST(weekly_hours AS INT)) FROM subjects")
    hrs = cursor.fetchone()
    report['subject_avg_hours'] = {
        "lecture": round(hrs[0], 2), "tutorial": round(hrs[1], 2),
        "practical": round(hrs[2], 2), "lab": round(hrs[3], 2), "weekly": round(hrs[4], 2)
    }
    
    # 4. Faculty
    cursor.execute("SELECT count(*) FROM faculty")
    report['faculty_count'] = cursor.fetchone()[0]
    cursor.execute("SELECT designation, count(*) FROM faculty GROUP BY designation")
    report['faculty_by_designation'] = dict(cursor.fetchall())
    cursor.execute("SELECT qualification, count(*) FROM faculty GROUP BY qualification")
    report['faculty_by_qualification'] = dict(cursor.fetchall())
    cursor.execute("SELECT department, count(*) FROM faculty GROUP BY department")
    report['faculty_by_dept'] = dict(cursor.fetchall())
    
    # 5. Rooms
    cursor.execute("SELECT count(*) FROM rooms")
    report['rooms_count'] = cursor.fetchone()[0]
    cursor.execute("SELECT room_type, count(*), min(CAST(capacity AS INT)), avg(CAST(capacity AS INT)), max(CAST(capacity AS INT)) FROM rooms GROUP BY room_type")
    report['rooms_by_type'] = {
        r[0]: {"count": r[1], "min_capacity": r[2], "avg_capacity": round(r[3], 1), "max_capacity": r[4]}
        for r in cursor.fetchall()
    }
    
    # 6. Time slots & Breaks
    cursor.execute("SELECT slot_id, slot_number, start_time, end_time, duration_minutes, is_break, break_name FROM time_slots ORDER BY slot_number")
    slots = cursor.fetchall()
    report['time_slots'] = [
        {"id": s[0], "num": s[1], "start": s[2], "end": s[3], "duration": s[4], "is_break": s[5], "break_name": s[6]}
        for s in slots
    ]
    
    # 7. Constraints
    cursor.execute("SELECT constraint_id, constraint_type, name, description, penalty_weight, scope FROM constraints")
    cons = cursor.fetchall()
    report['constraints'] = [
        {"id": c[0], "type": c[1], "name": c[2], "desc": c[3], "penalty": c[4], "scope": c[5]}
        for c in cons
    ]
    
    # 8. Check timetable_input constraint violations
    cursor.execute("SELECT count(*) FROM timetable_input")
    cnt_in = cursor.fetchone()[0]
    cursor.execute("SELECT faculty_id, day, slot_id, count(*) FROM timetable_input GROUP BY faculty_id, day, slot_id HAVING count(*) > 1")
    fac_conf_in = cursor.fetchall()
    cursor.execute("SELECT room_id, day, slot_id, count(*) FROM timetable_input GROUP BY room_id, day, slot_id HAVING count(*) > 1")
    rm_conf_in = cursor.fetchall()
    cursor.execute("SELECT section, day, slot_id, count(*) FROM timetable_input GROUP BY section, day, slot_id HAVING count(*) > 1")
    sec_conf_in = cursor.fetchall()
    report['timetable_input_audit'] = {
        "total_entries": cnt_in,
        "faculty_conflicts": len(fac_conf_in),
        "room_conflicts": len(rm_conf_in),
        "section_conflicts": len(sec_conf_in)
    }

    cursor.execute("SELECT count(*) FROM expected_timetable_output")
    cnt_out = cursor.fetchone()[0]
    cursor.execute("SELECT faculty, day, slot, count(*) FROM expected_timetable_output GROUP BY faculty, day, slot HAVING count(*) > 1")
    fac_conf_out = cursor.fetchall()
    cursor.execute("SELECT room, day, slot, count(*) FROM expected_timetable_output GROUP BY room, day, slot HAVING count(*) > 1")
    rm_conf_out = cursor.fetchall()
    cursor.execute("SELECT section, day, slot, count(*) FROM expected_timetable_output GROUP BY section, day, slot HAVING count(*) > 1")
    sec_conf_out = cursor.fetchall()
    cursor.execute("SELECT sum(CAST(hard_constraint_violations AS INT)) FROM expected_timetable_output")
    total_hard_violations = cursor.fetchone()[0]
    cursor.execute("SELECT avg(CAST(fitness_score AS FLOAT)) FROM expected_timetable_output")
    avg_fitness = cursor.fetchone()[0]
    
    report['expected_timetable_output_audit'] = {
        "total_entries": cnt_out,
        "faculty_conflicts": len(fac_conf_out),
        "room_conflicts": len(rm_conf_out),
        "section_conflicts": len(sec_conf_out),
        "total_hard_violations": total_hard_violations,
        "average_fitness_score": round(avg_fitness, 4) if avg_fitness is not None else None
    }
        
    conn.close()
    
    print(json.dumps(report, indent=2))
    return report

if __name__ == '__main__':
    audit_academic_dataset()
