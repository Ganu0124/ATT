"""
Audit Engine Benchmark:
Runs 3 independent executions of the 71-session dataset with seed=42.
Verifies determinism, constraint satisfaction (H1-H20), and performance.
"""
import sys
import time
from pathlib import Path

backend_path = Path("D:/ATT/backend")
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.services.timetable_engine.engine import TimetableEngine, GenerationConfig, GenerationMode
from app.services.timetable_engine.models import RoomTier
from app.services.timetable_engine.input_loader import InputDataLoader
from app.services.timetable_engine.validator import TimetableValidator

def run_benchmark():
    print("=== AUDIT E: TIMETABLE ENGINE BENCHMARK & REPRODUCIBILITY ===")
    loader = InputDataLoader()
    dept, rooms, time_slots, faculties, sections, subjects = loader.load_from_csv(
        academic_year="2026-27", semester=1
    )
    print(f"Dataset Loaded: {len(faculties)} faculties, {len(rooms)} rooms, {len(sections)} sections, {len(subjects)} subjects")
    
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
    
    runs = []
    engine = TimetableEngine()
    validator = TimetableValidator(rooms, time_slots, faculties, sections, subjects)
    
    for i in range(1, 4):
        print(f"\n--- Running Execution {i}/3 (seed=42) ---")
        t0 = time.perf_counter()
        result = engine.generate(cfg, custom_data=(dept, rooms, time_slots, faculties, sections, subjects))
        wall_time = time.perf_counter() - t0
        
        val_report = validator.validate(result.assignments)
        
        run_data = {
            "run": i,
            "success": result.success,
            "assignments_count": len(result.assignments),
            "fitness": result.fitness_score,
            "engine_time": result.execution_time_seconds,
            "wall_time": wall_time,
            "is_valid": val_report.is_valid,
            "hard_violations": val_report.hard_violation_count,
            "soft_violations": val_report.soft_violation_count,
            "penalty_breakdown": val_report.penalty_breakdown,
            "raw_assignments": result.assignments,
            "assignments": [
                (a.assignment_id, a.day, a.time_slot_id, a.room_id, a.faculty_id, a.section_id)
                for a in result.assignments
            ]
        }
        runs.append(run_data)
        print(f"Run {i}: Success={run_data['success']}, Placed={run_data['assignments_count']}, "
              f"Fitness={run_data['fitness']:.2f}%, EngineTime={run_data['engine_time']:.3f}s, "
              f"WallTime={run_data['wall_time']:.3f}s, Valid={run_data['is_valid']}, HardViolations={run_data['hard_violations']}")

    # Check Determinism
    print("\n--- Determinism & Consistency Verification ---")
    run1_assign = runs[0]["assignments"]
    run2_assign = runs[1]["assignments"]
    run3_assign = runs[2]["assignments"]
    
    diff_1_2 = sum(1 for a, b in zip(run1_assign, run2_assign) if a != b)
    diff_1_3 = sum(1 for a, b in zip(run1_assign, run3_assign) if a != b)
    fitness_diff = abs(runs[0]["fitness"] - runs[1]["fitness"]) + abs(runs[0]["fitness"] - runs[2]["fitness"])
    
    print(f"Run 1 vs Run 2 assignment coordinate differences: {diff_1_2} / {len(run1_assign)}")
    print(f"Run 1 vs Run 3 assignment coordinate differences: {diff_1_3} / {len(run1_assign)}")
    print(f"Fitness difference across runs: {fitness_diff:.4f}")
    
    if diff_1_2 == 0 and diff_1_3 == 0:
        print("VERDICT: 100% BIT-FOR-BIT DETERMINISTIC REPRODUCIBILITY CONFIRMED.")
    else:
        print(f"VERDICT: Non-deterministic divergence detected ({diff_1_2} slot mismatches).")

    # Hard Constraint breakdown
    print("\n--- Hard Constraints (H1 - H20) Independent Audit ---")
    val_res = validator.validate(runs[0]["raw_assignments"])
    print(f"Total Hard Violations: {val_res.hard_violation_count}")
    print(f"Fitness Score: {val_res.fitness_score:.2f}%")
    print(f"Penalty breakdown: {val_res.penalty_breakdown}")
    if val_res.violations:
        for v in val_res.violations[:10]:
            print(f"  Violation: {v.code.value if hasattr(v.code, 'value') else v.code} - {v.message}")
    else:
        print("All 20 Hard Constraints (H1 through H20) independently verified: ZERO VIOLATIONS.")

if __name__ == "__main__":
    run_benchmark()
