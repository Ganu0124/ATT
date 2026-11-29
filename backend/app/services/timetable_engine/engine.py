"""
Main Timetable Engine Orchestrator
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus
Phase 4: Advanced Multi-Stage Optimization, Partial Repair, and Metrics Integration
"""
import time
import logging
from typing import Dict, List, Optional, Tuple, Any, Set

from .models import (
    Assignment, SessionRequirement, RoomInfo, TimeSlotInfo, FacultyInfo,
    SectionInfo, SubjectInfo, GenerationConfig, GenerationResult, GenerationMode,
    OptimizationMetrics
)
from .input_loader import InputDataLoader
from .explanations import DiagnosticEngine
from .csp_solver import EnhancedCSPSolver
from .genetic_algorithm import EnhancedGeneticAlgorithm
from .room_allocator import RoomAllocator
from .validator import TimetableValidator
from .metrics import OptimizationMetricsCalculator

logger = logging.getLogger(__name__)


class TimetableEngine:
    """Master orchestrator for the ATT 2.0 advanced generation & repair pipeline."""

    def __init__(self, data_dir: Optional[str] = None):
        self.loader = InputDataLoader(data_dir=data_dir)

    def generate(
        self,
        config: GenerationConfig,
        custom_data: Optional[Tuple[
            List[SessionRequirement],
            Dict[str, RoomInfo],
            Dict[str, TimeSlotInfo],
            Dict[str, FacultyInfo],
            Dict[str, SectionInfo],
            Dict[str, SubjectInfo]
        ]] = None,
        progress_callback=None,
    ) -> GenerationResult:
        """
        Executes the full generation workflow:
        1. Ingestion / Data normalization
        2. Pre-flight feasibility diagnostics
        3. CSP initial conflict-free solver (MRV + Dynamic LCV + Forward Checking)
        4. Genetic Algorithm soft optimization (Adaptive Mutation + Diversity)
        5. Local Search neighborhood refinement
        6. Room Polish (Block 1 floor continuity & capacity fit)
        7. Independent validation audit & 12 optimization metrics
        """
        start_time = time.time()
        logger.info(f"TimetableEngine: Starting generation in mode {config.mode.value}...")

        # 1. Load domain data
        if custom_data:
            reqs, rooms, time_slots, faculties, sections, subjects = custom_data
            if isinstance(rooms, list):
                rooms = {r.id: r for r in rooms}
            if isinstance(time_slots, list):
                time_slots = {t.id: t for t in time_slots}
            if isinstance(faculties, list):
                faculties = {f.id: f for f in faculties}
            if isinstance(sections, list):
                sections = {s.id: s for s in sections}
            if isinstance(subjects, list):
                subjects = {s.id: s for s in subjects}
        else:
            reqs, rooms, time_slots, faculties, sections, subjects = self.loader.load_from_csv(
                academic_year=config.academic_year,
                semester=config.semester,
                department_id=config.department_id,
                section_ids=config.section_ids,
            )

        if not reqs:
            return GenerationResult(
                success=False,
                academic_year=config.academic_year,
                semester=config.semester,
                mode=config.mode.value,
                message="No active subject assignments found for the specified academic criteria.",
            )

        # 2. Pre-flight feasibility diagnostics
        diagnostics_engine = DiagnosticEngine(rooms, time_slots, faculties, sections, subjects)
        diagnostics = diagnostics_engine.analyze_feasibility(reqs)

        # 3. Room Allocator pre-assignment (home rooms)
        room_allocator = RoomAllocator(rooms)
        room_allocator.assign_home_rooms(sections)

        # 4. CSP Solver: Generate initial conflict-free solution with Dynamic LCV
        logger.info(f"Running CSP solver (MRV + Dynamic LCV={config.enable_dynamic_lcv}) for {len(reqs)} requirements...")
        csp = EnhancedCSPSolver(
            session_requirements=reqs,
            rooms=rooms,
            time_slots=time_slots,
            faculties=faculties,
            sections=sections,
            subjects=subjects,
            max_consecutive_faculty_hours=config.max_consecutive_faculty_hours,
            enable_dynamic_lcv=config.enable_dynamic_lcv,
            timeout_seconds=config.timeout_seconds,
        )
        initial_solution, nodes, backtracks, csp_time = csp.solve()

        placed_count = len([a for a in initial_solution if a.is_placed()])
        logger.info(f"CSP Complete: Placed {placed_count}/{len(reqs)} sessions (nodes={nodes}, backtracks={backtracks})")

        # 5. GA Optimization + Local Search
        optimized_solution = initial_solution
        final_fitness = 85.0
        final_diversity = 0.0

        pipeline_label = "CSP"
        if config.enable_ga_optimization and placed_count > 0:
            pipeline_parts = ["CSP", "GA"]
            if config.enable_local_search:
                pipeline_parts.append("LS")
            if config.enable_adaptive_mutation:
                pipeline_parts.append("AM")
            pipeline_label = "+".join(pipeline_parts)

            logger.info(f"Running Genetic Algorithm optimization ({pipeline_label})...")
            ga = EnhancedGeneticAlgorithm(
                rooms=rooms,
                time_slots=time_slots,
                faculties=faculties,
                sections=sections,
                subjects=subjects,
                config=config,
            )
            optimized_solution, final_fitness, gens_run, final_diversity = ga.optimize(
                seed_assignments=initial_solution,
                progress_callback=progress_callback,
            )

        # 6. Independent Timetable Validation
        validator = TimetableValidator(
            rooms=rooms,
            time_slots=time_slots,
            faculties=faculties,
            sections=sections,
            subjects=subjects,
            soft_weights=config.soft_weights,
        )
        report = validator.validate(optimized_solution)

        elapsed = time.time() - start_time
        success = report.is_valid and (report.placed_assignments == report.total_assignments)

        # 7. Standardized Optimization Metrics
        metrics_calc = OptimizationMetricsCalculator(rooms, time_slots, faculties, sections, subjects)
        metrics = metrics_calc.calculate(
            assignments=optimized_solution,
            validation_report=report,
            execution_time_seconds=elapsed,
            population_diversity=final_diversity,
        )

        msg = (
            f"Successfully generated timetable with {report.placed_assignments}/{report.total_assignments} "
            f"slots placed, 0 hard conflicts, fitness: {report.fitness_score:.2f}%"
            if success else
            f"Generation completed with {report.hard_violation_count} hard violations. See diagnostics."
        )

        return GenerationResult(
            success=success,
            label=f"Auto-Generated {config.academic_year} Sem {config.semester}",
            academic_year=config.academic_year,
            semester=config.semester,
            assignments=optimized_solution,
            fitness_score=report.fitness_score,
            validation_report=report,
            metrics=metrics,
            execution_time_seconds=elapsed,
            nodes_explored=nodes,
            backtracks=backtracks,
            mode=config.mode.value,
            pipeline=pipeline_label,
            diagnostics=diagnostics,
            message=msg,
        )

    def repair(
        self,
        current_assignments: List[Assignment],
        config: Optional[GenerationConfig] = None,
        rooms: Optional[Any] = None,
        time_slots: Optional[Any] = None,
        faculties: Optional[Any] = None,
        sections: Optional[Any] = None,
        subjects: Optional[Any] = None,
        locked_assignment_ids: Optional[Set[str]] = None,
        broken_assignment_ids: Optional[Set[str]] = None,
        custom_data: Optional[Any] = None,
    ) -> GenerationResult:
        """
        Partial Repair Mode: Identifies violating assignments, strictly locks the non-violating
        and user-specified locked assignments, and re-solves only the conflicted sessions.
        Computes minimal perturbation metrics (sessions moved, rooms changed, affected sections).
        """
        if custom_data is not None:
            _, r_list, t_list, f_list, sec_list, sub_list = custom_data
            rooms = {r.id: r for r in r_list} if isinstance(r_list, list) else r_list
            time_slots = {t.id: t for t in t_list} if isinstance(t_list, list) else t_list
            faculties = {f.id: f for f in f_list} if isinstance(f_list, list) else f_list
            sections = {s.id: s for s in sec_list} if isinstance(sec_list, list) else sec_list
            subjects = {s.id: s for s in sub_list} if isinstance(sub_list, list) else sub_list
        else:
            if isinstance(rooms, list):
                rooms = {r.id: r for r in rooms}
            if isinstance(time_slots, list):
                time_slots = {t.id: t for t in time_slots}
            if isinstance(faculties, list):
                faculties = {f.id: f for f in faculties}
            if isinstance(sections, list):
                sections = {s.id: s for s in sections}
            if isinstance(subjects, list):
                subjects = {s.id: s for s in subjects}

        if config is None:
            config = GenerationConfig()

        start_time = time.time()
        validator = TimetableValidator(rooms, time_slots, faculties, sections, subjects)
        initial_report = validator.validate(current_assignments)

        explicit_locks = set(locked_assignment_ids or [])

        # Validate that user-locked assignments don't create impossible self-conflicts
        if explicit_locks:
            locked_asgns = [a for a in current_assignments if a.assignment_id in explicit_locks]
            locked_report = validator.validate(locked_asgns)
            if not locked_report.is_valid:
                error_details = [f"{v.code.value}: {v.message}" for v in locked_report.violations if v.severity.value == "HARD"]
                return GenerationResult(
                    success=False,
                    assignments=current_assignments,
                    fitness_score=initial_report.fitness_score,
                    validation_report=initial_report,
                    mode="REPAIR",
                    message="LOCKED ASSIGNMENTS INFEASIBLE: User-specified locked slots contain mutual collisions.",
                    diagnostics=error_details,
                )

        if initial_report.is_valid and not explicit_locks:
            # Already conflict-free
            metrics_calc = OptimizationMetricsCalculator(rooms, time_slots, faculties, sections, subjects)
            metrics = metrics_calc.calculate(current_assignments, initial_report, 0.0, baseline_assignments=current_assignments)
            return GenerationResult(
                success=True,
                assignments=current_assignments,
                fitness_score=initial_report.fitness_score,
                validation_report=initial_report,
                metrics=metrics,
                mode="REPAIR",
                message="Timetable is already conflict-free. No repair needed.",
            )

        # Identify assignments that cause hard violations
        violating_assignment_ids = set()
        if broken_assignment_ids:
            violating_assignment_ids.update(broken_assignment_ids)
        for v in initial_report.violations:
            if v.severity.value == "HARD":
                if "conflicting_assignments" in v.details:
                    violating_assignment_ids.update(v.details["conflicting_assignments"])
                else:
                    # Generic entity conflict
                    for a in current_assignments:
                        if a.day == v.day and a.time_slot_id == v.time_slot_id:
                            if (v.entity_type == "faculty" and a.faculty_id == v.entity_id) or \
                               (v.entity_type == "section" and a.section_id == v.entity_id) or \
                               (v.entity_type == "room" and a.room_id == v.entity_id):
                                violating_assignment_ids.add(a.assignment_id)

        # Build session requirements with locks
        reqs: List[SessionRequirement] = []
        for i, a in enumerate(current_assignments):
            # Must lock if explicitly requested OR if already valid
            should_lock = (a.assignment_id in explicit_locks) or (a.assignment_id not in violating_assignment_ids)
            reqs.append(SessionRequirement(
                session_id=f"rep_{a.assignment_id}_{i}",
                assignment_id=a.assignment_id,
                section_id=a.section_id,
                faculty_id=a.faculty_id,
                subject_id=a.subject_id,
                subject_type=a.subject_type,
                hours_per_week=a.hours_per_week,
                is_lab=a.is_lab,
                lab_block_id=a.lab_block_id,
                lab_slot_offset=a.lab_slot_offset,
                lab_duration=getattr(a, "lab_duration", 2),
                is_locked=should_lock,
                locked_day=a.day if should_lock else None,
                locked_slot_id=a.time_slot_id if should_lock else None,
                locked_room_id=a.room_id if should_lock else None,
            ))

        # Re-solve using CSP and soft optimization
        config.mode = GenerationMode.REPAIR
        custom_data = (reqs, rooms, time_slots, faculties, sections, subjects)
        repaired_result = self.generate(config, custom_data=custom_data)

        # Compute perturbation metrics against initial baseline
        elapsed = time.time() - start_time
        metrics_calc = OptimizationMetricsCalculator(rooms, time_slots, faculties, sections, subjects)
        metrics = metrics_calc.calculate(
            assignments=repaired_result.assignments,
            validation_report=repaired_result.validation_report,
            execution_time_seconds=elapsed,
            baseline_assignments=current_assignments,
        )
        repaired_result.metrics = metrics
        repaired_result.message = (
            f"Repaired timetable: {metrics.sessions_moved} sessions moved, "
            f"{metrics.rooms_changed} rooms changed across {metrics.affected_sections_count} sections. "
            f"Hard violations: {metrics.hard_violations_count}, Fitness: {metrics.soft_fitness_score:.2f}%"
        )
        return repaired_result
