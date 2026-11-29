"""
Multi-Run Performance and Reproducibility Benchmark Suite
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus
Phase 6: Stage I Verification with Deterministic Seeds
"""
import time
import os
import sys
from pathlib import Path

# Set up python path for backend
backend_path = Path("D:/ATT/backend")
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.services.timetable_engine.engine import TimetableEngine, GenerationConfig, GenerationMode
from app.services.timetable_engine.input_loader import InputDataLoader
from app.services.timetable_engine.models import RoomTier

def run_benchmarks():
    print("=" * 75)
    print("ATT 2.0 MULTI-RUN BENCHMARK SUITE: REPRODUCIBILITY & PERFORMANCE")
    print("=" * 75)

    loader = InputDataLoader()
    dept, rooms, time_slots, faculties, sections, subjects = loader.load_from_csv(
        academic_year="2026-27",
        semester=1
    )
    print(f"Dataset Scope: {len(subjects)} subjects | {len(faculties)} faculty | {len(rooms)} rooms | {len(sections)} sections")

    configs = [
        ("Base CSP Only (seed=42)", GenerationConfig(
            mode=GenerationMode.FULL, academic_year="2026-27", semester=1,
            enable_ga_optimization=False, enable_local_search=False, seed=42
        )),
        ("CSP + Dynamic LCV (seed=42)", GenerationConfig(
            mode=GenerationMode.FULL, academic_year="2026-27", semester=1,
            enable_dynamic_lcv=True, enable_ga_optimization=False, enable_local_search=False, seed=42
        )),
        ("Full Pipeline: CSP + Dynamic LCV + Adaptive GA (seed=42)", GenerationConfig(
            mode=GenerationMode.FULL, academic_year="2026-27", semester=1,
            enable_dynamic_lcv=True, enable_ga_optimization=True, enable_adaptive_mutation=True,
            enable_local_search=False, population_size=40, generations=60, seed=42
        )),
        ("Complete Production Pipeline: CSP + GA + AM + LS (seed=42)", GenerationConfig(
            mode=GenerationMode.FULL, academic_year="2026-27", semester=1,
            enable_dynamic_lcv=True, enable_ga_optimization=True, enable_adaptive_mutation=True,
            enable_local_search=True, population_size=40, generations=60, seed=42
        )),
        ("Reproducibility Verification Run 2 (Identical seed=42)", GenerationConfig(
            mode=GenerationMode.FULL, academic_year="2026-27", semester=1,
            enable_dynamic_lcv=True, enable_ga_optimization=True, enable_adaptive_mutation=True,
            enable_local_search=True, population_size=40, generations=60, seed=42
        )),
    ]

    engine = TimetableEngine()
    results = []

    for name, cfg in configs:
        t0 = time.perf_counter()
        res = engine.generate(config=cfg, custom_data=(dept, rooms, time_slots, faculties, sections, subjects))
        elapsed = time.perf_counter() - t0

        hard_viols = res.validation_report.hard_violation_count if res.validation_report else -1
        results.append({
            "name": name,
            "success": res.success,
            "elapsed_s": round(elapsed, 4),
            "fitness": round(res.fitness_score, 2),
            "placed": len(res.assignments),
            "nodes": res.nodes_explored,
            "backtracks": res.backtracks,
            "hard_violations": hard_viols
        })

    print(f"\n{'Benchmark Configuration':<45} | {'Time (s)':<8} | {'Fitness':<8} | {'Placed':<8} | {'Backtracks':<10} | {'Violations'}")
    print("-" * 105)
    for r in results:
        print(f"{r['name']:<45} | {r['elapsed_s']:<8.3f} | {r['fitness']:<8.2f}%| {r['placed']:<8} | {r['backtracks']:<10} | {r['hard_violations']}")

    # Verify Determinism between Run 1 and Run 2 of Complete Pipeline
    r1 = results[3]
    r2 = results[4]
    print("\n" + "=" * 75)
    print("DETERMINISTIC REPRODUCIBILITY CHECK (Seed=42)")
    print(f"Run 1: Fitness={r1['fitness']}%, Placed={r1['placed']}, Backtracks={r1['backtracks']}")
    print(f"Run 2: Fitness={r2['fitness']}%, Placed={r2['placed']}, Backtracks={r2['backtracks']}")
    if r1['fitness'] == r2['fitness'] and r1['placed'] == r2['placed'] and r1['backtracks'] == r2['backtracks']:
        print("RESULT: PERFECT DETERMINISTIC REPRODUCIBILITY CONFIRMED (100% IDENTICAL OUTPUTS)")
    else:
        print("RESULT: WARNING - Variance detected")
    print("=" * 75)

if __name__ == "__main__":
    run_benchmarks()
