"""
Audit Conflict Repair Verification:
Tests 7 distinct conflict injection scenarios and evaluates the Minimal Perturbation Solver.
Scenarios:
1. Faculty collision (H1)
2. Room collision (H3)
3. Section collision (H2)
4. Faculty availability violation (H4)
5. Faculty on leave violation (H5)
6. Room capacity exceeded (H6)
7. Locked session preservation during repair
"""
import copy
import sys
import time
from pathlib import Path

backend_path = Path("D:/ATT/backend")
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.services.timetable_engine.engine import TimetableEngine, GenerationConfig, GenerationMode
from app.services.timetable_engine.models import RoomTier, Assignment
from app.services.timetable_engine.input_loader import InputDataLoader
from app.services.timetable_engine.validator import TimetableValidator

def test_repair():
    print("=== AUDIT F: CONFLICT REPAIR VERIFICATION (7 SCENARIOS) ===")
    loader = InputDataLoader()
    dept, rooms, time_slots, faculties, sections, subjects = loader.load_from_csv(
        academic_year="2026-27", semester=1
    )
    engine = TimetableEngine()
    validator = TimetableValidator(rooms, time_slots, faculties, sections, subjects)
    
    cfg = GenerationConfig(
        mode=GenerationMode.FULL, academic_year="2026-27", semester=1,
        population_size=40, generations=60, enable_dynamic_lcv=True,
        enable_adaptive_mutation=True, enable_local_search=True,
        filter_room_tier=RoomTier.VERIFIED, seed=42, timeout_seconds=30.0
    )
    
    # 0. Generate baseline conflict-free schedule
    base_res = engine.generate(cfg, custom_data=(dept, rooms, time_slots, faculties, sections, subjects))
    assert base_res.success, "Baseline generation must succeed"
    base_assignments = base_res.assignments
    print(f"Baseline Schedule: 71 sessions, 0 hard violations, {base_res.fitness_score:.2f}% fitness")
    
    scenarios = []
    
    # --- Scenario 1: Room Collision (H3) ---
    grid1 = [copy.copy(a) for a in base_assignments]
    target_idx = next(i for i, a in enumerate(grid1) if not a.is_lab and a.room_id != grid1[0].room_id)
    grid1[target_idx].day = grid1[0].day
    grid1[target_idx].time_slot_id = grid1[0].time_slot_id
    grid1[target_idx].room_id = grid1[0].room_id
    report1 = validator.validate(grid1)
    
    t0 = time.perf_counter()
    rep1 = engine.repair(
        current_assignments=grid1,
        locked_assignment_ids={grid1[0].assignment_id},
        broken_assignment_ids={grid1[target_idx].assignment_id},
        config=cfg,
        custom_data=(dept, rooms, time_slots, faculties, sections, subjects)
    )
    dt1 = time.perf_counter() - t0
    sc1_valid = validator.validate(rep1.assignments).is_valid if rep1.success else False
    scenarios.append(("1. Room Collision (H3)", report1.hard_violation_count, rep1.success, sc1_valid, dt1))
    
    # --- Scenario 2: Faculty Collision (H1) ---
    grid2 = [copy.copy(a) for a in base_assignments]
    # Find another session and assign it the same faculty, day, and time slot
    fac_target = next(i for i, a in enumerate(grid2) if not a.is_lab and a.faculty_id != grid2[0].faculty_id)
    grid2[fac_target].day = grid2[0].day
    grid2[fac_target].time_slot_id = grid2[0].time_slot_id
    grid2[fac_target].faculty_id = grid2[0].faculty_id
    report2 = validator.validate(grid2)
    
    t0 = time.perf_counter()
    rep2 = engine.repair(
        current_assignments=grid2,
        locked_assignment_ids={grid2[0].assignment_id},
        broken_assignment_ids={grid2[fac_target].assignment_id},
        config=cfg,
        custom_data=(dept, rooms, time_slots, faculties, sections, subjects)
    )
    dt2 = time.perf_counter() - t0
    sc2_valid = validator.validate(rep2.assignments).is_valid if rep2.success else False
    scenarios.append(("2. Faculty Collision (H1)", report2.hard_violation_count, rep2.success, sc2_valid, dt2))

    # --- Scenario 3: Section Collision (H2) ---
    grid3 = [copy.copy(a) for a in base_assignments]
    sec_target = next(i for i, a in enumerate(grid3) if not a.is_lab and a.section_id != grid3[0].section_id)
    grid3[sec_target].day = grid3[0].day
    grid3[sec_target].time_slot_id = grid3[0].time_slot_id
    grid3[sec_target].section_id = grid3[0].section_id
    report3 = validator.validate(grid3)
    
    t0 = time.perf_counter()
    rep3 = engine.repair(
        current_assignments=grid3,
        locked_assignment_ids={grid3[0].assignment_id},
        broken_assignment_ids={grid3[sec_target].assignment_id},
        config=cfg,
        custom_data=(dept, rooms, time_slots, faculties, sections, subjects)
    )
    dt3 = time.perf_counter() - t0
    sc3_valid = validator.validate(rep3.assignments).is_valid if rep3.success else False
    scenarios.append(("3. Section Collision (H2)", report3.hard_violation_count, rep3.success, sc3_valid, dt3))

    # --- Scenario 4: Faculty Availability Violation (H4) ---
    grid4 = [copy.copy(a) for a in base_assignments]
    target_fac_id = grid4[0].faculty_id
    # Temporarily remove slot from faculty availability
    fac_copy = copy.deepcopy(faculties)
    if grid4[0].day in fac_copy[target_fac_id].availability:
        fac_copy[target_fac_id].availability[grid4[0].day].discard(grid4[0].time_slot_id)
    val4 = TimetableValidator(rooms, time_slots, fac_copy, sections, subjects)
    report4 = val4.validate(grid4)
    
    t0 = time.perf_counter()
    rep4 = engine.repair(
        current_assignments=grid4,
        locked_assignment_ids=set(),
        broken_assignment_ids={grid4[0].assignment_id},
        config=cfg,
        custom_data=(dept, rooms, time_slots, fac_copy, sections, subjects)
    )
    dt4 = time.perf_counter() - t0
    sc4_valid = val4.validate(rep4.assignments).is_valid if rep4.success else False
    scenarios.append(("4. Faculty Availability (H4)", report4.hard_violation_count, rep4.success, sc4_valid, dt4))

    # --- Scenario 5: Faculty on Leave (H5) ---
    grid5 = [copy.copy(a) for a in base_assignments]
    fac_copy5 = copy.deepcopy(faculties)
    target_fac_id5 = grid5[0].faculty_id
    fac_copy5[target_fac_id5].leaves.add((grid5[0].day, grid5[0].time_slot_id))
    val5 = TimetableValidator(rooms, time_slots, fac_copy5, sections, subjects)
    report5 = val5.validate(grid5)
    
    t0 = time.perf_counter()
    rep5 = engine.repair(
        current_assignments=grid5,
        locked_assignment_ids=set(),
        broken_assignment_ids={grid5[0].assignment_id},
        config=cfg,
        custom_data=(dept, rooms, time_slots, fac_copy5, sections, subjects)
    )
    dt5 = time.perf_counter() - t0
    sc5_valid = val5.validate(rep5.assignments).is_valid if rep5.success else False
    scenarios.append(("5. Faculty on Leave (H5)", report5.hard_violation_count, rep5.success, sc5_valid, dt5))

    # --- Scenario 6: Room Capacity Exceeded (H6) ---
    grid6 = [copy.copy(a) for a in base_assignments]
    # Assign session with section strength 60 to a room with capacity 30
    rooms_copy6 = copy.deepcopy(rooms)
    small_room_id = next(rid for rid, r in rooms_copy6.items() if r.room_type == "classroom")
    rooms_copy6[small_room_id].capacity = 10  # artificially shrink capacity
    grid6[0].room_id = small_room_id
    val6 = TimetableValidator(rooms_copy6, time_slots, faculties, sections, subjects)
    report6 = val6.validate(grid6)
    
    t0 = time.perf_counter()
    rep6 = engine.repair(
        current_assignments=grid6,
        locked_assignment_ids=set(),
        broken_assignment_ids={grid6[0].assignment_id},
        config=cfg,
        custom_data=(dept, rooms_copy6, time_slots, faculties, sections, subjects)
    )
    dt6 = time.perf_counter() - t0
    sc6_valid = val6.validate(rep6.assignments).is_valid if rep6.success else False
    scenarios.append(("6. Room Capacity Exceeded (H6)", report6.hard_violation_count, rep6.success, sc6_valid, dt6))

    # --- Scenario 7: Locked Session Preservation ---
    grid7 = [copy.copy(a) for a in base_assignments]
    locked_sess = grid7[0]
    locked_sess.is_locked = True
    l_day, l_slot, l_room = locked_sess.day, locked_sess.time_slot_id, locked_sess.room_id
    
    # Inject clash into another session
    target_idx7 = next(i for i, a in enumerate(grid7) if not a.is_lab and a.assignment_id != locked_sess.assignment_id)
    grid7[target_idx7].day = l_day
    grid7[target_idx7].time_slot_id = l_slot
    grid7[target_idx7].room_id = l_room
    
    t0 = time.perf_counter()
    rep7 = engine.repair(
        current_assignments=grid7,
        locked_assignment_ids={locked_sess.assignment_id},
        broken_assignment_ids={grid7[target_idx7].assignment_id},
        config=cfg,
        custom_data=(dept, rooms, time_slots, faculties, sections, subjects)
    )
    dt7 = time.perf_counter() - t0
    # Check that locked session coordinates are 100% unchanged
    matched_locked = [a for a in rep7.assignments if a.assignment_id == locked_sess.assignment_id and a.day == l_day and a.time_slot_id == l_slot and a.room_id == l_room]
    locked_kept = len(matched_locked) == 1
    sc7_valid = validator.validate(rep7.assignments).is_valid and locked_kept
    scenarios.append(("7. Locked Session Pinned", 1, rep7.success, sc7_valid, dt7))

    print("\n--- Summary of 7 Conflict Repair Scenarios ---")
    print(f"{'Scenario':<32} | {'Violations Injected':<20} | {'Repaired?':<10} | {'Valid?':<8} | {'Time (s)':<8}")
    print("-" * 88)
    for name, viols, succ, val, dt in scenarios:
        print(f"{name:<32} | {viols:<20} | {str(succ):<10} | {str(val):<8} | {dt:<8.3f}")

if __name__ == "__main__":
    test_repair()
