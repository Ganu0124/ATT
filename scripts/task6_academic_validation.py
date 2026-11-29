import os
import sys
from pathlib import Path
import sqlite3

backend_path = Path("D:/ATT/backend")
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.services.timetable_engine.input_loader import InputDataLoader
from app.services.timetable_engine.validator import TimetableValidator
from app.services.timetable_engine.engine import TimetableEngine, GenerationConfig, GenerationMode
from app.services.timetable_engine.models import RoomTier

def perform_task6_validation():
    print("=== TASK 6: ACADEMIC DATASET FINAL VERIFICATION ===")
    
    # 1. Load institutional dataset via InputDataLoader
    loader = InputDataLoader()
    requirements, rooms, time_slots, faculties, sections, subjects = loader.load_from_csv(
        academic_year="2026-27", semester=1
    )
    
    print(f"Loaded Requirements: {len(requirements)} sessions")
    print(f"Loaded Rooms: {len(rooms)} rooms")
    print(f"Loaded Time Slots: {len(time_slots)} slots")
    print(f"Loaded Faculty: {len(faculties)} faculties")
    print(f"Loaded Sections: {len(sections)} sections")
    print(f"Loaded Subjects: {len(subjects)} subjects")
    
    # Check room types and capacities
    room_types = {}
    for r in rooms.values():
        rt = r.room_type
        room_types.setdefault(rt, []).append(r.capacity)
    print("\nRoom Types Breakdown:")
    for rt, caps in room_types.items():
        print(f"  {rt}: {len(caps)} rooms, min_cap={min(caps)}, max_cap={max(caps)}, avg_cap={sum(caps)/len(caps):.1f}")
        
    # Check subjects: theory vs lab, credits
    subj_types = {}
    for s in subjects.values():
        subj_types.setdefault(s.subject_type, []).append(s.hours_per_week)
    print("\nSubject Types Breakdown:")
    for st, hrs in subj_types.items():
        print(f"  {st}: {len(hrs)} subjects, total_hours={sum(hrs)}, avg_hours={sum(hrs)/len(hrs):.1f}")
        
    # Check faculty workload limits & availability
    print(f"\nFaculty Count: {len(faculties)}")
    max_workload = max(f.max_hours_per_week for f in faculties.values())
    min_workload = min(f.max_hours_per_week for f in faculties.values())
    avg_workload = sum(f.max_hours_per_week for f in faculties.values()) / len(faculties)
    print(f"Faculty Workload: min={min_workload} hrs/wk, max={max_workload} hrs/wk, avg={avg_workload:.1f} hrs/wk")
    
    # Check time slots & break protection
    break_slots = [ts for ts in time_slots.values() if ts.is_break]
    active_slots = [ts for ts in time_slots.values() if not ts.is_break]
    print(f"\nTime Slots Breakdown: {len(active_slots)} teaching slots, {len(break_slots)} break slots")
    for b in break_slots:
        print(f"  Break: {b.label} ({b.start_time} - {b.end_time}, Day={b.day or 'All'})")

    # 2. Run Engine & Validate
    cfg = GenerationConfig(
        mode=GenerationMode.FULL,
        academic_year="2026-27",
        semester=1,
        population_size=40,
        generations=60,
        enable_dynamic_lcv=True,
        enable_adaptive_mutation=True,
        enable_local_search=True,
        filter_room_tier=RoomTier.VERIFIED,
        seed=42,
        timeout_seconds=30.0,
    )
    
    engine = TimetableEngine()
    result = engine.generate(cfg, custom_data=(requirements, rooms, time_slots, faculties, sections, subjects))
    
    validator = TimetableValidator(rooms, time_slots, faculties, sections, subjects)
    val_report = validator.validate(result.assignments)
    
    print("\n=== Validation Report on Generated Schedule ===")
    print(f"Is Valid: {val_report.is_valid}")
    print(f"Total Assignments: {val_report.total_assignments}")
    print(f"Placed Assignments: {val_report.placed_assignments}")
    print(f"Hard Violations: {val_report.hard_violation_count}")
    print(f"Soft Violations: {val_report.soft_violation_count}")
    print(f"Fitness Score: {val_report.fitness_score:.2f}%")
    print(f"Penalty Breakdown: {val_report.penalty_breakdown}")
    
    if val_report.hard_violation_count == 0:
        print("VERDICT: ZERO HARD CONSTRAINT VIOLATIONS CONFIRMED.")
    else:
        print("Hard Violations detail:", [v.message for v in val_report.violations if v.severity.value == 'HARD'])

if __name__ == '__main__':
    perform_task6_validation()
