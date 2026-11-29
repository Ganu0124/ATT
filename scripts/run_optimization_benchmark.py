import time
import copy
import random
import json
import sys
from pathlib import Path

backend_path = Path("D:/ATT/backend")
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.services.timetable_engine.input_loader import InputDataLoader
from app.services.timetable_engine.models import (
    GenerationConfig, GenerationMode, RoomTier, Assignment
)
from app.services.timetable_engine.csp_solver import EnhancedCSPSolver
from app.services.timetable_engine.genetic_algorithm import EnhancedGeneticAlgorithm
from app.services.timetable_engine.validator import TimetableValidator
from app.services.timetable_engine.room_allocator import RoomAllocator

def run_4_variation_benchmark():
    print("=== EXECUTING 4-ENGINE OPTIMIZATION BENCHMARK ===")
    loader = InputDataLoader()
    reqs, rooms, time_slots, faculties, sections, subjects = loader.load_from_csv(
        academic_year="2026-27", semester=1
    )
    print(f"Loaded: {len(reqs)} requirements, {len(rooms)} rooms, {len(time_slots)} slots, {len(faculties)} faculties")
    
    validator = TimetableValidator(rooms, time_slots, faculties, sections, subjects)
    results = {}
    
    # -------------------------------------------------------------
    # VARIATION 1: CSP ONLY (Pure Constraint Satisfaction)
    # -------------------------------------------------------------
    print("\n--- Running Variation 1: Pure CSP Solver ---")
    t0 = time.perf_counter()
    csp = EnhancedCSPSolver(
        session_requirements=reqs,
        rooms=rooms,
        time_slots=time_slots,
        faculties=faculties,
        sections=sections,
        subjects=subjects,
        max_consecutive_faculty_hours=3,
        enable_dynamic_lcv=True,
        timeout_seconds=30.0,
    )
    csp_solution, nodes, backtracks, csp_time = csp.solve()
    t_csp = time.perf_counter() - t0
    report_v1 = validator.validate(csp_solution)
    results["Variation 1: CSP Only"] = {
        "execution_time_sec": round(t_csp, 4),
        "hard_violations": report_v1.hard_violation_count,
        "soft_violations": report_v1.soft_violation_count,
        "fitness_score": round(report_v1.fitness_score, 2),
        "placed_count": report_v1.placed_assignments,
        "total_count": report_v1.total_assignments,
        "placement_rate_pct": round((report_v1.placed_assignments / report_v1.total_assignments) * 100, 2),
        "notes": f"Backtracks={backtracks}, Nodes={nodes}"
    }
    print(f"V1 Results: Time={t_csp:.3f}s, HardViolations={report_v1.hard_violation_count}, Fitness={report_v1.fitness_score:.2f}%")

    # -------------------------------------------------------------
    # VARIATION 2: GA ONLY (Pure Genetic Algorithm with Random Seed)
    # -------------------------------------------------------------
    print("\n--- Running Variation 2: Pure GA (Random Initial Seed) ---")
    random.seed(42)
    # Generate random initial unguided seed
    days = ["monday", "tuesday", "wednesday", "thursday", "friday"]
    active_slot_ids = [ts.id for ts in time_slots.values() if not ts.is_break]
    room_ids = list(rooms.keys())
    
    random_seed_assignments = []
    for r in reqs:
        # Create unguided assignments
        random_seed_assignments.append(Assignment(
            assignment_id=f"RAND_{r.session_id}",
            section_id=r.section_id,
            faculty_id=r.faculty_id,
            subject_id=r.subject_id,
            subject_type=r.subject_type,
            hours_per_week=r.hours_per_week,
            day=random.choice(days),
            time_slot_id=random.choice(active_slot_ids),
            room_id=random.choice(room_ids),
            is_lab=r.is_lab,
            lab_block_id=r.lab_block_id,
            lab_slot_offset=r.lab_slot_offset,
            lab_duration=r.lab_duration,
        ))
        
    cfg_ga_only = GenerationConfig(
        population_size=40,
        generations=60,
        enable_adaptive_mutation=True,
        enable_local_search=False,
        random_seed=42,
    )
    ga_pure = EnhancedGeneticAlgorithm(rooms, time_slots, faculties, sections, subjects, cfg_ga_only)
    t0 = time.perf_counter()
    ga_pure_sol, fit_v2, gens_v2, div_v2 = ga_pure.optimize(random_seed_assignments)
    t_ga = time.perf_counter() - t0
    report_v2 = validator.validate(ga_pure_sol)
    results["Variation 2: GA Only"] = {
        "execution_time_sec": round(t_ga, 4),
        "hard_violations": report_v2.hard_violation_count,
        "soft_violations": report_v2.soft_violation_count,
        "fitness_score": round(report_v2.fitness_score, 2),
        "placed_count": report_v2.placed_assignments,
        "total_count": report_v2.total_assignments,
        "placement_rate_pct": round((report_v2.placed_assignments / report_v2.total_assignments) * 100, 2),
        "notes": f"Generations={gens_v2}, FinalDiversity={div_v2:.3f}"
    }
    print(f"V2 Results: Time={t_ga:.3f}s, HardViolations={report_v2.hard_violation_count}, Fitness={report_v2.fitness_score:.2f}%")

    # -------------------------------------------------------------
    # VARIATION 3: CSP + GA (Hybrid, No Local Search)
    # -------------------------------------------------------------
    print("\n--- Running Variation 3: CSP + GA Hybrid ---")
    cfg_v3 = GenerationConfig(
        population_size=40,
        generations=60,
        enable_adaptive_mutation=True,
        enable_local_search=False,
        random_seed=42,
    )
    ga_v3 = EnhancedGeneticAlgorithm(rooms, time_slots, faculties, sections, subjects, cfg_v3)
    t0 = time.perf_counter()
    # CSP seed
    v3_sol, fit_v3, gens_v3, div_v3 = ga_v3.optimize(copy.deepcopy(csp_solution))
    t_v3 = t_csp + (time.perf_counter() - t0)
    report_v3 = validator.validate(v3_sol)
    results["Variation 3: CSP + GA"] = {
        "execution_time_sec": round(t_v3, 4),
        "hard_violations": report_v3.hard_violation_count,
        "soft_violations": report_v3.soft_violation_count,
        "fitness_score": round(report_v3.fitness_score, 2),
        "placed_count": report_v3.placed_assignments,
        "total_count": report_v3.total_assignments,
        "placement_rate_pct": round((report_v3.placed_assignments / report_v3.total_assignments) * 100, 2),
        "notes": f"Generations={gens_v3}, FinalDiversity={div_v3:.3f}"
    }
    print(f"V3 Results: Time={t_v3:.3f}s, HardViolations={report_v3.hard_violation_count}, Fitness={report_v3.fitness_score:.2f}%")

    # -------------------------------------------------------------
    # VARIATION 4: CSP + GA + LOCAL SEARCH (Full Pipeline)
    # -------------------------------------------------------------
    print("\n--- Running Variation 4: CSP + GA + Local Search ---")
    cfg_v4 = GenerationConfig(
        population_size=40,
        generations=60,
        enable_adaptive_mutation=True,
        enable_local_search=True,
        local_search_iterations=30,
        random_seed=42,
    )
    ga_v4 = EnhancedGeneticAlgorithm(rooms, time_slots, faculties, sections, subjects, cfg_v4)
    t0 = time.perf_counter()
    v4_sol, fit_v4, gens_v4, div_v4 = ga_v4.optimize(copy.deepcopy(csp_solution))
    t_v4 = t_csp + (time.perf_counter() - t0)
    report_v4 = validator.validate(v4_sol)
    results["Variation 4: CSP + GA + LS"] = {
        "execution_time_sec": round(t_v4, 4),
        "hard_violations": report_v4.hard_violation_count,
        "soft_violations": report_v4.soft_violation_count,
        "fitness_score": round(report_v4.fitness_score, 2),
        "placed_count": report_v4.placed_assignments,
        "total_count": report_v4.total_assignments,
        "placement_rate_pct": round((report_v4.placed_assignments / report_v4.total_assignments) * 100, 2),
        "notes": f"Generations={gens_v4}, FinalDiversity={div_v4:.3f}, LS=Enabled"
    }
    print(f"V4 Results: Time={t_v4:.3f}s, HardViolations={report_v4.hard_violation_count}, Fitness={report_v4.fitness_score:.2f}%")

    # Save raw benchmark data
    with open("D:/ATT/final_execution/optimization_benchmark_data.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nSaved raw benchmark data to D:/ATT/final_execution/optimization_benchmark_data.json")
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    run_4_variation_benchmark()
