"""
Comprehensive Test Suite & Benchmark for ATT 2.0 Timetable Generation Engine
Amrita Vishwa Vidyapeetham, Mysuru Campus
"""
import sys
import os
import unittest
import time

# Ensure backend root is on sys.path
backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from app.services.timetable_engine import (
    Assignment, SessionRequirement, RoomInfo, TimeSlotInfo, FacultyInfo,
    SectionInfo, SubjectInfo, HardConstraintChecker, SoftConstraintEvaluator,
    RoomAllocator, EnhancedCSPSolver, EnhancedGeneticAlgorithm,
    TimetableValidator, DiagnosticEngine, TimetableEngine, GenerationConfig,
    GenerationMode, ViolationCode
)


class TestTimetableEngine(unittest.TestCase):
    """Systematic test suite verifying H1-H20, S1-S14, room allocation, CSP, GA, and benchmarks."""

    def setUp(self):
        # Base fixtures
        self.rooms = {
            "r_cls_101": RoomInfo(id="r_cls_101", code="CR-101", name="Classroom 101", room_type="classroom", capacity=60, floor=1, building="Block 1"),
            "r_cls_102": RoomInfo(id="r_cls_102", code="CR-102", name="Classroom 102", room_type="classroom", capacity=40, floor=1, building="Block 1"),
            "r_lab_cl101": RoomInfo(id="r_lab_cl101", code="CL-101", name="Computing Lab 1", room_type="laboratory", capacity=60, floor=0, building="Block 1", facilities=["computers"]),
            "r_lab_vm201": RoomInfo(id="r_lab_vm201", code="VM-201", name="Visual Media Lab", room_type="laboratory", capacity=40, floor=1, building="Block 1", facilities=["multimedia"]),
            "r_inact": RoomInfo(id="r_inact", code="CR-999", name="Renovation Room", room_type="classroom", capacity=60, floor=3, is_active=False),
        }

        self.time_slots = {
            "ts_1": TimeSlotInfo(id="ts_1", slot_number=1, label="Period 1", start_time="09:00", end_time="10:00", is_break=False),
            "ts_2": TimeSlotInfo(id="ts_2", slot_number=2, label="Period 2", start_time="10:00", end_time="11:00", is_break=False),
            "ts_brk": TimeSlotInfo(id="ts_brk", slot_number=3, label="Tea Break", start_time="11:00", end_time="11:15", is_break=True),
            "ts_3": TimeSlotInfo(id="ts_3", slot_number=4, label="Period 3", start_time="11:15", end_time="12:15", is_break=False),
            "ts_4": TimeSlotInfo(id="ts_4", slot_number=5, label="Period 4", start_time="12:15", end_time="13:15", is_break=False),
            "ts_lunch": TimeSlotInfo(id="ts_lunch", slot_number=6, label="Lunch Break", start_time="13:15", end_time="14:00", is_break=True),
            "ts_5": TimeSlotInfo(id="ts_5", slot_number=7, label="Period 5", start_time="14:00", end_time="15:00", is_break=False),
            "ts_6": TimeSlotInfo(id="ts_6", slot_number=8, label="Period 6", start_time="15:00", end_time="16:00", is_break=False),
        }

        self.faculties = {
            "f1": FacultyInfo(id="f1", name="Dr. Anand", department_id="dept_cs", max_hours_per_week=16),
            "f2": FacultyInfo(id="f2", name="Prof. Bharath", department_id="dept_cs", max_hours_per_week=16),
            "f3": FacultyInfo(
                id="f3", name="Dr. Chitra", department_id="dept_cs", max_hours_per_week=10,
                availability={"monday": {"ts_1", "ts_2", "ts_3"}, "tuesday": set()},
                leaves={("wednesday", "ts_1")}
            ),
        }

        self.sections = {
            "sec_cse_a": SectionInfo(id="sec_cse_a", name="CSE Sem 1 Sec A", department_id="dept_cs", semester=1, strength=55),
            "sec_cse_b": SectionInfo(id="sec_cse_b", name="CSE Sem 1 Sec B", department_id="dept_cs", semester=1, strength=35),
        }

        self.subjects = {
            "sub_algo": SubjectInfo(id="sub_algo", code="21CS101", name="Design and Analysis of Algorithms", department_id="dept_cs", subject_type="theory", hours_per_week=3, is_core=True, is_difficult=True),
            "sub_db": SubjectInfo(id="sub_db", code="21CS102", name="Database Management Systems", department_id="dept_cs", subject_type="theory", hours_per_week=3, is_core=True),
            "sub_algo_lab": SubjectInfo(id="sub_algo_lab", code="21CS181", name="Algorithms Lab", department_id="dept_cs", subject_type="laboratory", hours_per_week=2, required_facility="computer_lab"),
        }

        self.checker = HardConstraintChecker(self.rooms, self.time_slots, self.faculties, self.sections, self.subjects)
        self.evaluator = SoftConstraintEvaluator(self.rooms, self.time_slots, self.faculties, self.sections, self.subjects)

    # ─── Hard Constraint Tests (H1 - H20) ─────────────────────────

    def test_h1_faculty_double_booking(self):
        """H1: A faculty cannot be scheduled in two places simultaneously."""
        assignments = [
            Assignment("a1", "sec_cse_a", "f1", "sub_algo", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_cls_101"),
            Assignment("a2", "sec_cse_b", "f1", "sub_db", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_cls_102"),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H1_FACULTY_DOUBLE_BOOKING, codes)

    def test_h2_section_double_booking(self):
        """H2: A section cannot have two non-elective classes at the same slot."""
        assignments = [
            Assignment("a1", "sec_cse_a", "f1", "sub_algo", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_cls_101"),
            Assignment("a2", "sec_cse_a", "f2", "sub_db", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_cls_102"),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H2_SECTION_DOUBLE_BOOKING, codes)

    def test_h3_room_double_booking(self):
        """H3: A physical room cannot host two classes simultaneously."""
        assignments = [
            Assignment("a1", "sec_cse_a", "f1", "sub_algo", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_cls_101"),
            Assignment("a2", "sec_cse_b", "f2", "sub_db", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_cls_101"),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H3_ROOM_DOUBLE_BOOKING, codes)

    def test_h4_faculty_availability(self):
        """H4: Faculty can only be scheduled when available."""
        # f3 is only available on monday ts_1, ts_2, ts_3
        assignments = [
            Assignment("a1", "sec_cse_a", "f3", "sub_algo", "theory", 1, day="tuesday", time_slot_id="ts_1", room_id="r_cls_101"),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H4_FACULTY_UNAVAILABLE, codes)

    def test_h5_faculty_leave(self):
        """H5: Faculty on leave cannot be scheduled."""
        # f3 is on leave on wednesday ts_1
        assignments = [
            Assignment("a1", "sec_cse_a", "f3", "sub_algo", "theory", 1, day="wednesday", time_slot_id="ts_1", room_id="r_cls_101"),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H5_FACULTY_ON_LEAVE, codes)

    def test_h6_room_capacity_compliance(self):
        """H6: Room capacity must be >= section strength."""
        # sec_cse_a has strength 55, r_cls_102 has capacity 40
        assignments = [
            Assignment("a1", "sec_cse_a", "f1", "sub_algo", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_cls_102"),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H6_ROOM_CAPACITY_EXCEEDED, codes)

    def test_h7_room_type_compatibility(self):
        """H7: Laboratory classes must be in laboratories; theory in classrooms."""
        assignments = [
            Assignment("a1", "sec_cse_b", "f1", "sub_algo", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_lab_cl101"),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H7_INVALID_ROOM_TYPE, codes)

    def test_h10_lab_continuous_2hour_block(self):
        """H10: Practical 2-hour lab sessions must be adjacent on same day/room."""
        # Broken lab block: period 1 and period 4 (non-contiguous)
        assignments = [
            Assignment("a1", "sec_cse_b", "f1", "sub_algo_lab", "laboratory", 2, day="monday", time_slot_id="ts_1", room_id="r_lab_cl101", is_lab=True, lab_block_id="b1", lab_slot_offset=0),
            Assignment("a2", "sec_cse_b", "f1", "sub_algo_lab", "laboratory", 2, day="monday", time_slot_id="ts_4", room_id="r_lab_cl101", is_lab=True, lab_block_id="b1", lab_slot_offset=1),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H10_LAB_CONTINUITY_VIOLATION, codes)

    def test_h12_break_period_conflict(self):
        """H12: No classes during lunch or tea break periods."""
        assignments = [
            Assignment("a1", "sec_cse_b", "f1", "sub_algo", "theory", 1, day="monday", time_slot_id="ts_brk", room_id="r_cls_102"),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H12_BREAK_PERIOD_CONFLICT, codes)

    def test_h18_room_inactive(self):
        """H18: Inactive or maintenance rooms cannot be used."""
        assignments = [
            Assignment("a1", "sec_cse_b", "f1", "sub_algo", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_inact"),
        ]
        violations = self.checker.check_all(assignments)
        codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H18_ROOM_INACTIVE, codes)

    # ─── Soft Constraints & Room Allocator ────────────────────────

    def test_soft_constraints_scoring(self):
        """S1-S14: Soft constraints return normalized fitness score (0-100)."""
        assignments = [
            Assignment("a1", "sec_cse_b", "f1", "sub_algo", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_cls_102"),
            Assignment("a2", "sec_cse_b", "f1", "sub_algo", "theory", 1, day="wednesday", time_slot_id="ts_2", room_id="r_cls_102"),
            Assignment("a3", "sec_cse_b", "f1", "sub_algo", "theory", 1, day="friday", time_slot_id="ts_3", room_id="r_cls_102"),
        ]
        score, penalties, _ = self.evaluator.evaluate(assignments)
        self.assertGreaterEqual(score, 70.0)
        self.assertLessEqual(score, 100.0)

    def test_room_allocator_ranking(self):
        """RoomAllocator correctly matches capacity and room type."""
        alloc = RoomAllocator(self.rooms)
        suitable_for_a = alloc.get_suitable_rooms(self.sections["sec_cse_a"], self.subjects["sub_algo"])
        self.assertEqual(suitable_for_a[0].id, "r_cls_101")  # capacity 60 >= 55

        suitable_lab = alloc.get_suitable_rooms(self.sections["sec_cse_b"], self.subjects["sub_algo_lab"], is_lab=True)
        self.assertTrue(all(r.room_type == "laboratory" for r in suitable_lab))

    # ─── Diagnostic Engine ────────────────────────────────────────

    def test_diagnostic_engine_oversubscription(self):
        """DiagnosticEngine flags impossible requirements before execution."""
        diag_engine = DiagnosticEngine(self.rooms, self.time_slots, self.faculties, self.sections, self.subjects)
        # Assign 25 hours to f1 whose max is 16
        bad_reqs = [
            SessionRequirement(f"req_{i}", f"a_{i}", "sec_cse_a", "f1", "sub_algo", "theory", 25)
            for i in range(25)
        ]
        messages = diag_engine.analyze_feasibility(bad_reqs)
        self.assertTrue(any("FACULTY OVERLOAD" in m for m in messages))

    # ─── CSP Solver & Genetic Algorithm Integration ──────────────

    def test_csp_solver_2hour_continuous_lab(self):
        """CSP solver places 2-hour laboratory block in strictly adjacent time slots."""
        reqs = [
            SessionRequirement("lab_0", "a_lab", "sec_cse_b", "f1", "sub_algo_lab", "laboratory", 2, is_lab=True, lab_block_id="blk1", lab_slot_offset=0),
            SessionRequirement("lab_1", "a_lab", "sec_cse_b", "f1", "sub_algo_lab", "laboratory", 2, is_lab=True, lab_block_id="blk1", lab_slot_offset=1),
        ]
        solver = EnhancedCSPSolver(reqs, self.rooms, self.time_slots, self.faculties, self.sections, self.subjects)
        solution, nodes, backtracks, elapsed = solver.solve()

        self.assertEqual(len(solution), 2)
        a1 = [a for a in solution if a.lab_slot_offset == 0][0]
        a2 = [a for a in solution if a.lab_slot_offset == 1][0]

        # Verify same day, same room, adjacent slots
        self.assertEqual(a1.day, a2.day)
        self.assertEqual(a1.room_id, a2.room_id)
        s1 = self.time_slots[a1.time_slot_id]
        s2 = self.time_slots[a2.time_slot_id]
        self.assertEqual(s2.slot_number, s1.slot_number + 1)

    def test_partial_repair_mode(self):
        """TimetableEngine repair mode fixes conflicts while locking valid slots."""
        engine = TimetableEngine()
        # Seed with 1 valid assignment and 2 clashing assignments
        current = [
            Assignment("good_1", "sec_cse_a", "f1", "sub_algo", "theory", 1, day="monday", time_slot_id="ts_1", room_id="r_cls_101"),
            # Clash on Tuesday ts_2: both f2 and sec_cse_b in r_cls_102
            Assignment("clash_1", "sec_cse_a", "f2", "sub_db", "theory", 1, day="tuesday", time_slot_id="ts_2", room_id="r_cls_102"),
            Assignment("clash_2", "sec_cse_b", "f2", "sub_algo", "theory", 1, day="tuesday", time_slot_id="ts_2", room_id="r_cls_102"),
        ]
        config = GenerationConfig(mode=GenerationMode.REPAIR, population_size=10, generations=10)
        res = engine.repair(current, config, self.rooms, self.time_slots, self.faculties, self.sections, self.subjects)

        self.assertTrue(res.success)
        self.assertEqual(res.validation_report.hard_violation_count, 0)

    # ─── Comprehensive End-to-End Benchmark ──────────────────────

    def test_full_sample_data_generation_benchmark(self):
        """Full end-to-end benchmark on official validated dataset."""
        engine = TimetableEngine()
        config = GenerationConfig(
            academic_year="2026-27",
            semester=1,
            population_size=30,
            generations=50,
            max_consecutive_faculty_hours=3,
            enable_ga_optimization=True,
            timeout_seconds=30.0,
        )
        t0 = time.time()
        result = engine.generate(config)
        elapsed = time.time() - t0

        print(f"\n=======================================================")
        print(f"BENCHMARK RESULTS: ATT 2.0 TIMETABLE ENGINE")
        print(f"=======================================================")
        print(f"Status:              {'SUCCESS' if result.success else 'FAILED'}")
        print(f"Execution Time:      {elapsed:.3f} seconds")
        print(f"Total Slots Placed:  {result.validation_report.placed_assignments}/{result.validation_report.total_assignments}")
        print(f"Hard Violations:     {result.validation_report.hard_violation_count}")
        print(f"Soft Fitness Score:  {result.fitness_score:.2f}%")
        print(f"CSP Nodes Explored:  {result.nodes_explored}")
        print(f"CSP Backtracks:      {result.backtracks}")
        print(f"=======================================================\n")

        self.assertTrue(result.success, f"Timetable generation failed: {result.message}")
        self.assertEqual(result.validation_report.hard_violation_count, 0)
        self.assertGreaterEqual(result.fitness_score, 75.0)


if __name__ == "__main__":
    unittest.main()
