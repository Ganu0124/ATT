import httpx

url = "https://yhiiteyspeigttsbopbi.supabase.co"
publishable_key = "sb_publishable_ypR7jEvkT-9lyWYnxx_Xug_U3Ao5daL"

tables_21 = [
    "academic_years",
    "departments",
    "programs",
    "semesters",
    "sections",
    "rooms",
    "time_slots",
    "faculty",
    "subjects",
    "faculty_subjects",
    "faculty_availability",
    "faculty_leaves",
    "faculty_preferences",
    "timetable_versions",
    "timetable_entries",
    "conflicts",
    "notifications",
    "audit_logs",
    "admin_activity",
    "student_enrollments",
    "attendance"
]

def check_all_tables():
    headers = {
        "apikey": publishable_key,
        "Authorization": f"Bearer {publishable_key}",
        "Content-Type": "application/json"
    }
    
    results = {}
    with httpx.Client(timeout=10.0) as client:
        for t in tables_21:
            try:
                r = client.get(f"{url}/rest/v1/{t}?limit=1", headers=headers)
                results[t] = {
                    "status_code": r.status_code,
                    "response": r.text[:200]
                }
                print(f"{t}: {r.status_code} - {r.text[:120]}")
            except Exception as e:
                results[t] = {"error": str(e)}
                print(f"{t}: Error {e}")
                
    return results

if __name__ == '__main__':
    check_all_tables()
