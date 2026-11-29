"""
Phase 4 Advanced Optimization & Room Allocation Test Suite
Amrita Vishwa Vidyapeetham, Mysuru Campus — ATT 2.0
"""

import sys
import os
import unittest
import copy

# Ensure backend directory is in python path
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.services.timetable_engine.models import (
    Assignment,
    SessionRequirement,
    RoomInfo,
    TimeSlotInfo,
    FacultyInfo,
    SectionInfo,
    SubjectInfo,
    RoomTier,
    GenerationConfig,
    GenerationMode,
    Severity,
    ViolationCode,
)
from app.services.timetable_engine.hard_constraints import HardConstraintChecker
from app.services.timetable_engine.soft_constraints import SoftConstraintEvaluator
from app.services.timetable_engine.room_allocator import RoomAllocator
from app.services.timetable_engine.csp_solver import EnhancedCSPSolver, CSPState
from app.services.timetable_engine.local_search import LocalSearchOptimizer
from app.services.timetable_engine.genetic_algorithm import EnhancedGeneticAlgorithm, Chromosome
from app.services.timetable_engine.metrics import OptimizationMetricsCalculator
from app.services.timetable_engine.validator import TimetableValidator
from app.services.timetable_engine.explanations import DiagnosticEngine
from app.services.timetable_engine.engine import TimetableEngine


class TestPhase4Advanced(unittest.TestCase):
    """Comprehensive Unit & Integration Tests for Phase 4 Enhancements."""

    def setUp(self):
        # Base mock fixtures
        self.rooms = {
            "R_C1": RoomInfo(
                id="R_C1",
                code="CR-101",
                name="Classroom 101",
                capacity=60,
                room_type="classroom",
                floor=1,
                building="Main",
                department_id="DEP_CS",
                facilities=["projector", "whiteboard"],
                tier=RoomTier.VERIFIED,
                is_shared=False,
            ),
            "R_C2": RoomInfo(
                id="R_C2",
                code="CR-102",
                name="Classroom 102",
                capacity=40,
                room_type="classroom",
                floor=2,
                building="Main",
                department_id="DEP_CS",
                facilities=["whiteboard"],
                tier=RoomTier.BENCHMARK,
                is_shared=False,
            ),
            "R_L1": RoomInfo(
                id="R_L1",
                code="CL-101",
                name="Computer Lab 1",
                capacity=40,
                room_type="laboratory",
                floor=1,
                building="Main",
                department_id="DEP_CS",
                facilities=["computers", "projector", "ac", "gpu"],
                tier=RoomTier.VERIFIED,
                is_shared=False,
            ),
            "R_SHARED": RoomInfo(
                id="R_SHARED",
                code="SH-01",
                name="Seminar Hall",
                capacity=120,
                room_type="seminar_hall",
                floor=0,
                building="Main",
                department_id=None,
                facilities=["projector", "mic", "sound_system"],
                is_shared=True,
                tier=RoomTier.VERIFIED,
            ),
        }

        self.time_slots = {
            "TS_1": TimeSlotInfo(id="TS_1", slot_number=1, label="Period 1", start_time="09:00", end_time="09:55", is_break=False),
            "TS_2": TimeSlotInfo(id="TS_2", slot_number=2, label="Period 2", start_time="09:55", end_time="10:50", is_break=False),
            "TS_3": TimeSlotInfo(id="TS_3", slot_number=3, label="Period 3", start_time="11:05", end_time="12:00", is_break=False),
            "TS_4": TimeSlotInfo(id="TS_4", slot_number=4, label="Period 4", start_time="12:00", end_time="12:55", is_break=False),
            "TS_5": TimeSlotInfo(id="TS_5", slot_number=5, label="Period 5", start_time="13:45", end_time="14:40", is_break=False),
            "TS_6": TimeSlotInfo(id="TS_6", slot_number=6, label="Period 6", start_time="14:40", end_time="15:35", is_break=False),
        }

        self.faculties = {
            "F_1": FacultyInfo(
                id="F_1",
                name="Dr. CS Faculty",
                department_id="DEP_CS",
                max_hours_per_week=18,
            ),
            "F_2": FacultyInfo(
                id="F_2",
                name="Prof. Lab Faculty",
                department_id="DEP_CS",
                max_hours_per_week=20,
            ),
        }

        self.sections = {
            "SEC_A": SectionInfo(
                id="SEC_A",
                name="MCA Sem 1 A",
                department_id="DEP_CS",
                semester=1,
                strength=50,
            ),
            "SEC_B": SectionInfo(
                id="SEC_B",
                name="BCA Sem 1 B",
                department_id="DEP_CS",
                semester=1,
                strength=35,
            ),
        }

        self.subjects = {
            "SUB_T": SubjectInfo(
                id="SUB_T",
                code="21MCA101",
                name="Advanced Algorithms",
                department_id="DEP_CS",
                subject_type="theory",
                hours_per_week=3,
            ),
            "SUB_L": SubjectInfo(
                id="SUB_L",
                code="21MCA181",
                name="Computing Lab",
                department_id="DEP_CS",
                subject_type="laboratory",
                hours_per_week=2,
                required_facility="computers",
            ),
            "SUB_GPU": SubjectInfo(
                id="SUB_GPU",
                code="21MCA182",
                name="Deep Learning Lab",
                department_id="DEP_CS",
                subject_type="laboratory",
                hours_per_week=2,
                required_facility="gpu",
            ),
        }

    # =========================================================================
    # Test 1: Dynamic LCV Heuristic
    # =========================================================================
    def test_dynamic_lcv_ordering(self):
        """Verify dynamic LCV calculates domain reductions and orders values properly."""
        reqs = [
            SessionRequirement("S_1", "A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, False),
            SessionRequirement("S_2", "A_2", "SEC_A", "F_2", "SUB_T", "theory", 3, False),
            SessionRequirement("S_3", "A_3", "SEC_B", "F_1", "SUB_T", "theory", 3, False),
        ]
        solver = EnhancedCSPSolver(
            reqs, self.rooms, self.time_slots, self.faculties, self.sections, self.subjects, enable_dynamic_lcv=True
        )
        values = [
            ("monday", "TS_1", "R_C1"),
            ("monday", "TS_2", "R_C1"),
            ("tuesday", "TS_1", "R_C1"),
        ]
        state = CSPState()
        ordered = solver._order_values_lcv(reqs[0], values, reqs[1:], state)
        self.assertEqual(len(ordered), 3)
        self.assertTrue(all(val in values for val in ordered))

    # =========================================================================
    # Test 2: Constraint Propagation / Forward Checking
    # =========================================================================
    def test_constraint_propagation_and_domain_pruning(self):
        """Verify forward checking prunes incompatible domain values."""
        req1 = SessionRequirement("S_1", "A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, False)
        req2 = SessionRequirement("S_2", "A_2", "SEC_A", "F_2", "SUB_T", "theory", 3, False)
        solver = EnhancedCSPSolver(
            [req1, req2], self.rooms, self.time_slots, self.faculties, self.sections, self.subjects
        )
        state = CSPState()
        initial_domain_s2 = solver._compute_domain(req2, state)

        # Place S_1 in monday TS_1 in R_C1
        asgn1 = Assignment("A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1")
        solver._apply_to_state(asgn1, state)

        # Forward checking on S_2: since S_2 shares SEC_A, monday TS_1 must be pruned
        pruned_domain_s2 = solver._compute_domain(req2, state)
        self.assertIn(("monday", "TS_1", "R_C1"), initial_domain_s2)
        self.assertNotIn(("monday", "TS_1", "R_C1"), pruned_domain_s2)

    # =========================================================================
    # Test 3: Advanced Room Suitability Scoring & Strict Equipment Gating
    # =========================================================================
    def test_room_suitability_and_strict_equipment_gate(self):
        """Test multi-criteria scoring and strict equipment requirement gating."""
        allocator = RoomAllocator(self.rooms)
        sec_a = self.sections["SEC_A"]  # strength=50
        sub_gpu = self.subjects["SUB_GPU"]  # requires gpu

        # Score Computer Lab 1 (has gpu, capacity 40 vs 50 students: tight/fit lab)
        score_l1 = allocator.score_room(self.rooms["R_L1"], sub_gpu, sec_a)
        # Room capacity 40 < section strength 50 disqualifies by capacity hard gate
        self.assertFalse(score_l1.is_eligible)
        self.assertIn("Capacity", score_l1.disqualification_reason)

        # For Section B (strength 35 <= capacity 40), Computer Lab 1 is eligible
        sec_b = self.sections["SEC_B"]
        score_l1_b = allocator.score_room(self.rooms["R_L1"], sub_gpu, sec_b)
        self.assertTrue(score_l1_b.is_eligible)
        self.assertEqual(score_l1_b.equipment_score, 25.0)

        # Classroom 101 has no gpu and is not lab -> disqualified immediately
        score_c1 = allocator.score_room(self.rooms["R_C1"], sub_gpu, sec_b)
        self.assertFalse(score_c1.is_eligible)

        # Test shared room accessibility across departments
        shared_room = self.rooms["R_SHARED"]
        sub_t = self.subjects["SUB_T"]
        score_shared = allocator.score_room(shared_room, sub_t, sec_a)
        self.assertTrue(score_shared.is_eligible)
        self.assertEqual(score_shared.department_score, 15.0)  # Shared rooms get 15 pts approved resource

        # Test room tier filtering
        verified_rooms = allocator.get_suitable_rooms(
            sec_a, sub_t, filter_tier=RoomTier.VERIFIED
        )
        self.assertTrue(all(r.tier == RoomTier.VERIFIED for r in verified_rooms))
        self.assertNotIn("R_C2", [r.id for r in verified_rooms])

    # =========================================================================
    # Test 4: Configurable Lab Duration (Consecutive Periods)
    # =========================================================================
    def test_configurable_lab_duration_scheduling(self):
        """Verify lab sessions schedule across consecutive time periods."""
        # 3-period lab requirement
        reqs = [
            SessionRequirement(
                session_id="S_LAB_1",
                assignment_id="A_LAB_1",
                section_id="SEC_B",
                faculty_id="F_2",
                subject_id="SUB_L",
                subject_type="laboratory",
                hours_per_week=3,
                is_lab=True,
                lab_block_id="LAB_BLOCK_1",
                lab_duration=3,
                lab_slot_offset=0,
            ),
            SessionRequirement(
                session_id="S_LAB_2",
                assignment_id="A_LAB_1",
                section_id="SEC_B",
                faculty_id="F_2",
                subject_id="SUB_L",
                subject_type="laboratory",
                hours_per_week=3,
                is_lab=True,
                lab_block_id="LAB_BLOCK_1",
                lab_duration=3,
                lab_slot_offset=1,
            ),
            SessionRequirement(
                session_id="S_LAB_3",
                assignment_id="A_LAB_1",
                section_id="SEC_B",
                faculty_id="F_2",
                subject_id="SUB_L",
                subject_type="laboratory",
                hours_per_week=3,
                is_lab=True,
                lab_block_id="LAB_BLOCK_1",
                lab_duration=3,
                lab_slot_offset=2,
            ),
        ]
        solver = EnhancedCSPSolver(
            reqs, self.rooms, self.time_slots, self.faculties, self.sections, self.subjects
        )
        assignments, nodes, backtracks, elapsed = solver.solve()
        self.assertEqual(len(assignments), 3)

        # Verify all 3 sessions are scheduled on the same day in the same room consecutively
        day = assignments[0].day
        room_id = assignments[0].room_id
        for a in assignments:
            self.assertEqual(a.day, day)
            self.assertEqual(a.room_id, room_id)

        slot_numbers = sorted([self.time_slots[a.time_slot_id].slot_number for a in assignments])
        self.assertEqual(slot_numbers[1] - slot_numbers[0], 1)
        self.assertEqual(slot_numbers[2] - slot_numbers[1], 1)

    # =========================================================================
    # Test 5: Faculty Workload Variance & Gap Scoring
    # =========================================================================
    def test_faculty_workload_variance_and_gaps(self):
        """Verify faculty daily variance and gaps are computed correctly."""
        assignments = [
            Assignment("A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1"),
            Assignment("A_2", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_3", "R_C1"),  # gap at TS_2
            Assignment("A_3", "SEC_B", "F_1", "SUB_T", "theory", 3, "monday", "TS_5", "R_C1"),  # gap at TS_4
            Assignment("A_4", "SEC_B", "F_2", "SUB_T", "theory", 3, "tuesday", "TS_1", "R_C1"),
        ]
        calc = OptimizationMetricsCalculator(
            self.rooms, self.time_slots, self.faculties, self.sections, self.subjects
        )
        metrics = calc.calculate(assignments)
        self.assertGreater(metrics.faculty_gap_score, 0)
        self.assertGreater(metrics.faculty_workload_variance, 0.0)

    # =========================================================================
    # Test 6: Section Gap Reduction
    # =========================================================================
    def test_section_gap_scoring(self):
        """Verify section timetable gaps are identified."""
        assignments = [
            Assignment("A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1"),
            Assignment("A_2", "SEC_A", "F_2", "SUB_T", "theory", 3, "monday", "TS_3", "R_C1"),
        ]
        calc = OptimizationMetricsCalculator(
            self.rooms, self.time_slots, self.faculties, self.sections, self.subjects
        )
        metrics = calc.calculate(assignments)
        self.assertEqual(metrics.section_gap_score, 1)

    # =========================================================================
    # Test 7: Adaptive Mutation & Population Diversity Tracking
    # =========================================================================
    def test_adaptive_mutation_and_diversity(self):
        """Verify population diversity calculation and dynamic mutation rate adjustment."""
        ga = EnhancedGeneticAlgorithm(
            self.rooms, self.time_slots, self.faculties, self.sections, self.subjects
        )
        chrom1 = [
            Assignment("A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1"),
            Assignment("A_2", "SEC_B", "F_2", "SUB_T", "theory", 3, "monday", "TS_2", "R_C1"),
        ]
        chrom2 = [
            Assignment("A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1"),
            Assignment("A_2", "SEC_B", "F_2", "SUB_T", "theory", 3, "monday", "TS_2", "R_C1"),
        ]
        diversity_identical = ga._calculate_diversity([chrom1, chrom2])
        self.assertAlmostEqual(diversity_identical, 0.0, places=4)

        chrom3 = [
            Assignment("A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "tuesday", "TS_5", "R_C2"),
            Assignment("A_2", "SEC_B", "F_2", "SUB_T", "theory", 3, "tuesday", "TS_6", "R_C2"),
        ]
        diversity_diverse = ga._calculate_diversity([chrom1, chrom3])
        self.assertGreater(diversity_diverse, 0.5)

        config = GenerationConfig(mutation_rate=0.08, enable_adaptive_mutation=True)
        adapted_low = ga._adapt_mutation_rate(config, diversity=0.05, stagnation_count=5)
        self.assertGreater(adapted_low, 0.08)

        adapted_high = ga._adapt_mutation_rate(config, diversity=0.45, stagnation_count=0)
        self.assertLess(adapted_high, 0.08)

    # =========================================================================
    # Test 8: Local Search Neighborhood Improvement
    # =========================================================================
    def test_local_search_zero_hard_violation_guarantee(self):
        """Verify local search optimizes soft score without introducing hard violations."""
        initial = [
            Assignment("A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1"),
            Assignment("A_2", "SEC_B", "F_2", "SUB_T", "theory", 3, "monday", "TS_2", "R_C1"),
        ]
        ls = LocalSearchOptimizer(
            self.rooms, self.time_slots, self.faculties, self.sections, self.subjects
        )
        improved, improved_fitness, moves = ls.optimize(initial, max_iterations=50)

        checker = HardConstraintChecker(
            self.rooms, self.time_slots, self.faculties, self.sections, self.subjects
        )
        violations = checker.check_all(improved)
        self.assertEqual(len(violations), 0)
        self.assertGreaterEqual(improved_fitness, 0.0)

    # =========================================================================
    # Test 9: Partial Repair with Locked Assignments & Perturbation Tracking
    # =========================================================================
    def test_partial_repair_preserves_locked_assignments(self):
        """Verify repair preserves locked assignments and returns perturbation metrics."""
        engine = TimetableEngine()
        custom_data = (
            [
                SessionRequirement("S_1", "A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, False),
                SessionRequirement("S_2", "A_2", "SEC_A", "F_1", "SUB_T", "theory", 3, False),
                SessionRequirement("S_3", "A_3", "SEC_B", "F_2", "SUB_T", "theory", 3, False),
            ],
            list(self.rooms.values()),
            list(self.time_slots.values()),
            list(self.faculties.values()),
            list(self.sections.values()),
            list(self.subjects.values()),
        )
        # S_1 is locked to monday TS_1
        # S_2 is intentionally conflicting with S_1 at monday TS_1
        current_assignments = [
            Assignment("S_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1"),
            Assignment("S_2", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1"),
            Assignment("S_3", "SEC_B", "F_2", "SUB_T", "theory", 3, "tuesday", "TS_6", "R_C2"),
        ]
        result = engine.repair(
            current_assignments=current_assignments,
            locked_assignment_ids={"S_1"},
            broken_assignment_ids={"S_2"},
            custom_data=custom_data,
        )
        self.assertTrue(result.success)
        repaired_map = {a.assignment_id: a for a in result.assignments}

        # S_1 must remain EXACTLY at monday TS_1 in R_C1!
        self.assertEqual(repaired_map["S_1"].day, "monday")
        self.assertEqual(repaired_map["S_1"].time_slot_id, "TS_1")
        self.assertEqual(repaired_map["S_1"].room_id, "R_C1")

        # S_2 must have been moved to resolve the conflict
        self.assertNotEqual(
            (repaired_map["S_2"].day, repaired_map["S_2"].time_slot_id),
            ("monday", "TS_1"),
        )
        self.assertIsNotNone(result.metrics)
        self.assertGreaterEqual(result.metrics.sessions_moved, 1)

    # =========================================================================
    # Test 10: Infeasible Locked Assignments Diagnostic
    # =========================================================================
    def test_infeasible_locked_assignments_detected(self):
        """Verify DiagnosticEngine flags inherently conflicting locked assignments."""
        engine = TimetableEngine()
        custom_data = (
            [
                SessionRequirement("S_1", "A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, False),
                SessionRequirement("S_2", "A_2", "SEC_B", "F_1", "SUB_T", "theory", 3, False),
            ],
            list(self.rooms.values()),
            list(self.time_slots.values()),
            list(self.faculties.values()),
            list(self.sections.values()),
            list(self.subjects.values()),
        )
        # Both S_1 and S_2 have SAME faculty F_1, and both are LOCKED to monday TS_1!
        conflicting_locked = [
            Assignment("S_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1"),
            Assignment("S_2", "SEC_B", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C2"),
        ]
        result = engine.repair(
            current_assignments=conflicting_locked,
            locked_assignment_ids={"S_1", "S_2"},
            custom_data=custom_data,
        )
        self.assertFalse(result.success)
        self.assertIn("LOCKED ASSIGNMENTS INFEASIBLE", result.message)
        self.assertGreater(len(result.diagnostics), 0)

    # =========================================================================
    # Test 11: Complete Optimization Metrics Engine
    # =========================================================================
    def test_twelve_optimization_metrics_calculation(self):
        """Verify all 12 optimization metrics are populated accurately."""
        assignments = [
            Assignment("A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_1", "R_C1"),
            Assignment("A_2", "SEC_A", "F_1", "SUB_T", "theory", 3, "monday", "TS_2", "R_C1"),
            Assignment("A_3", "SEC_B", "F_2", "SUB_L", "laboratory", 2, "tuesday", "TS_6", "R_L1", is_lab=True),
        ]
        calc = OptimizationMetricsCalculator(
            self.rooms, self.time_slots, self.faculties, self.sections, self.subjects
        )
        metrics = calc.calculate(assignments)
        d = metrics.to_dict()

        expected_keys = [
            "hard_violations_count",
            "soft_fitness_score",
            "room_utilization_percent",
            "lab_utilization_percent",
            "faculty_workload_variance",
            "section_gap_score",
            "faculty_gap_score",
            "daily_workload_balance",
            "room_movement_count",
            "unscheduled_session_count",
            "execution_time_seconds",
            "repair_perturbation_count",
            "sessions_moved",
            "rooms_changed",
            "affected_sections_count",
            "population_diversity",
        ]
        for key in expected_keys:
            self.assertIn(key, d)
            self.assertIsNotNone(d[key])

    # =========================================================================
    # Test 12: End-to-End Engine Generation with Phase 4 Pipeline Flags
    # =========================================================================
    def test_full_pipeline_generation(self):
        """Verify full CSP + GA + LS + AM pipeline execution on test fixtures."""
        engine = TimetableEngine()
        custom_data = (
            [
                SessionRequirement("S_1", "A_1", "SEC_A", "F_1", "SUB_T", "theory", 3, False),
                SessionRequirement("S_2", "A_2", "SEC_A", "F_1", "SUB_T", "theory", 3, False),
                SessionRequirement("S_3", "A_3", "SEC_B", "F_2", "SUB_L", "laboratory", 2, True),
            ],
            list(self.rooms.values()),
            list(self.time_slots.values()),
            list(self.faculties.values()),
            list(self.sections.values()),
            list(self.subjects.values()),
        )
        config = GenerationConfig(
            enable_dynamic_lcv=True,
            enable_adaptive_mutation=True,
            enable_local_search=True,
            local_search_iterations=20,
            population_size=10,
            generations=5,
            random_seed=42,
        )
        result = engine.generate(config, custom_data=custom_data)
        self.assertTrue(result.success)
        self.assertEqual(len(result.assignments), 3)
        self.assertEqual(result.pipeline, "CSP+GA+LS+AM")
        self.assertIsNotNone(result.metrics)
        self.assertEqual(result.metrics.hard_violations_count, 0)


if __name__ == "__main__":
    unittest.main()
