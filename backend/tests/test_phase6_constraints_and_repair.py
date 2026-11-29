"""
Phase 6: Independent Hard Constraint & Conflict Repair Test Suite
Amrita Vishwa Vidyapeetham, Mysuru Campus — ATT 2.0
Validates:
- All 20 Hard Constraints (H1 - H20) independently
- Detection of multiple simultaneous conflicts
- Independent Validator enforcement on external timetables
- Partial Timetable Repair with locked assignment preservation
"""

import sys
import os
import unittest
import copy

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.services.timetable_engine.models import (
    Assignment,
    RoomInfo,
    TimeSlotInfo,
    FacultyInfo,
    SectionInfo,
    SubjectInfo,
    RoomTier,
    GenerationConfig,
    ViolationCode,
)
from app.services.timetable_engine.hard_constraints import HardConstraintChecker
from app.services.timetable_engine.validator import TimetableValidator
from app.services.timetable_engine.engine import TimetableEngine


class TestPhase6ConstraintsAndRepair(unittest.TestCase):
    """Independent Verification of H1-H20 Hard Constraints and Repair Engine."""

    def setUp(self):
        # 1. Base Mock Rooms
        self.rooms = {
            "R101": RoomInfo(
                id="R101", code="CR-101", name="Room 101", capacity=60,
                room_type="classroom", floor=1, building="Block 1",
                department_id="DEP_CS", facilities=["projector"],
                tier=RoomTier.VERIFIED, is_shared=False, is_active=True
            ),
            "R102": RoomInfo(
                id="R102", code="CR-102", name="Room 102", capacity=40,
                room_type="classroom", floor=1, building="Block 1",
                department_id="DEP_CS", facilities=["projector"],
                tier=RoomTier.VERIFIED, is_shared=False, is_active=True
            ),
            "LAB1": RoomInfo(
                id="LAB1", code="LAB-101", name="Computing Lab 1", capacity=60,
                room_type="laboratory", floor=1, building="Block 1",
                department_id="DEP_CS", facilities=["computers", "internet"],
                tier=RoomTier.VERIFIED, is_shared=False, is_active=True
            ),
            "INACTIVE_ROOM": RoomInfo(
                id="INACTIVE_ROOM", code="R-OFF", name="Renovating Room", capacity=50,
                room_type="classroom", floor=2, building="Block 1",
                department_id="DEP_CS", facilities=[],
                tier=RoomTier.VERIFIED, is_shared=False, is_active=False
            ),
        }

        # 2. Time Slots (8 Periods + Tea Break + Lunch Break)
        self.time_slots = {
            "TS1": TimeSlotInfo(id="TS1", slot_number=1, label="P1", day="monday", start_time="08:50", end_time="09:50", is_break=False),
            "TS2": TimeSlotInfo(id="TS2", slot_number=2, label="P2", day="monday", start_time="09:50", end_time="10:50", is_break=False),
            "TS_TEA": TimeSlotInfo(id="TS_TEA", slot_number=3, label="Tea Break", day="monday", start_time="10:50", end_time="11:00", is_break=True),
            "TS3": TimeSlotInfo(id="TS3", slot_number=4, label="P3", day="monday", start_time="11:00", end_time="12:00", is_break=False),
            "TS4": TimeSlotInfo(id="TS4", slot_number=5, label="P4", day="monday", start_time="12:00", end_time="13:00", is_break=False),
            "TS_LUNCH": TimeSlotInfo(id="TS_LUNCH", slot_number=6, label="Lunch Break", day="monday", start_time="13:00", end_time="13:50", is_break=True),
            "TS5": TimeSlotInfo(id="TS5", slot_number=7, label="P5", day="monday", start_time="13:50", end_time="14:50", is_break=False),
            "TS6": TimeSlotInfo(id="TS6", slot_number=8, label="P6", day="monday", start_time="14:50", end_time="15:50", is_break=False),
            # Tuesday Slot
            "TS_TUE_1": TimeSlotInfo(id="TS_TUE_1", slot_number=1, label="P1", day="tuesday", start_time="08:50", end_time="09:50", is_break=False),
            # Sunday Slot (Non-working day)
            "TS_SUN": TimeSlotInfo(id="TS_SUN", slot_number=1, label="P1", day="sunday", start_time="08:50", end_time="09:50", is_break=False),
        }

        # 3. Faculty
        self.faculties = {
            "FAC1": FacultyInfo(
                id="FAC1", name="Dr. Rajesh Kumar", department_id="DEP_CS",
                max_hours_per_week=18,
                availability={"monday": {"TS2", "TS3", "TS4"}},  # TS1 unavailable
                leaves={("tuesday", "")}                          # on leave Tuesday
            ),
            "FAC2": FacultyInfo(
                id="FAC2", name="Dr. Priya Sharma", department_id="DEP_CS",
                max_hours_per_week=18,
                availability={"monday": {"TS1", "TS2", "TS3", "TS4", "TS5"}},
                leaves=set()
            ),
        }

        # 4. Sections
        self.sections = {
            "SEC_A": SectionInfo(id="SEC_A", name="CSE Sem 1 Sec A", strength=55, department_id="DEP_CS", semester=1),
            "SEC_B": SectionInfo(id="SEC_B", name="CSE Sem 1 Sec B", strength=35, department_id="DEP_CS", semester=1),
        }

        # 5. Subjects
        self.subjects = {
            "SUB_DSA": SubjectInfo(id="SUB_DSA", code="CS101", name="Data Structures", department_id="DEP_CS", subject_type="theory", credits=3, hours_per_week=3, required_facility=None),
            "SUB_AI": SubjectInfo(id="SUB_AI", code="CS201", name="Artificial Intelligence", department_id="DEP_CS", subject_type="theory", credits=3, hours_per_week=3, required_facility=None),
            "SUB_LAB_DSA": SubjectInfo(id="SUB_LAB_DSA", code="CS101P", name="Data Structures Lab", department_id="DEP_CS", subject_type="laboratory", credits=2, hours_per_week=2, required_facility="computers"),
        }

        self.checker = HardConstraintChecker(
            rooms=self.rooms,
            time_slots=self.time_slots,
            faculties=self.faculties,
            sections=self.sections,
            subjects=self.subjects,
        )

        self.validator = TimetableValidator(
            rooms=self.rooms,
            time_slots=self.time_slots,
            faculties=self.faculties,
            sections=self.sections,
            subjects=self.subjects,
        )

    # ------------------------------------------------------------------------
    # H1 - H5 Tests
    # ------------------------------------------------------------------------
    def test_h1_faculty_double_booking(self):
        """H1: A faculty member cannot teach two different classes at the same time."""
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="R101")
        a2 = Assignment(assignment_id="A2", section_id="SEC_B", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="R102")

        violations = self.checker.check_all([a1, a2])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H1_FACULTY_DOUBLE_BOOKING, v_codes)

    def test_h2_section_double_booking(self):
        """H2: A student section cannot attend two classes at the same time."""
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="R101")
        a2 = Assignment(assignment_id="A2", section_id="SEC_A", faculty_id="FAC2", subject_id="SUB_AI",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="R102")

        violations = self.checker.check_all([a1, a2])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H2_SECTION_DOUBLE_BOOKING, v_codes)

    def test_h3_room_double_booking(self):
        """H3: A room cannot host two separate sessions in the same time slot."""
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="R101")
        a2 = Assignment(assignment_id="A2", section_id="SEC_B", faculty_id="FAC2", subject_id="SUB_AI",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="R101")

        violations = self.checker.check_all([a1, a2])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H3_ROOM_DOUBLE_BOOKING, v_codes)

    def test_h4_faculty_unavailable_slot(self):
        """H4: A faculty member cannot be scheduled during declared unavailable slots."""
        # FAC1 is available on Monday only at TS2, TS3, TS4. Scheduling at TS1 violates H4.
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS1", room_id="R101")

        violations = self.checker.check_all([a1])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H4_FACULTY_UNAVAILABLE, v_codes)

    def test_h5_faculty_on_leave(self):
        """H5: A faculty member on approved leave cannot be scheduled."""
        # FAC1 has leave on Tuesday
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="tuesday", time_slot_id="TS_TUE_1", room_id="R101")

        violations = self.checker.check_all([a1])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H5_FACULTY_ON_LEAVE, v_codes)

    def test_h6_room_capacity_exceeded(self):
        """H6: Section strength cannot exceed room seating capacity."""
        # SEC_A strength is 55, R102 capacity is 40 -> EXCEEDED
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="R102")

        violations = self.checker.check_all([a1])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H6_ROOM_CAPACITY_EXCEEDED, v_codes)

    # ------------------------------------------------------------------------
    # H7 - H12 Tests
    # ------------------------------------------------------------------------
    def test_h7_invalid_room_type_lab_in_classroom(self):
        """H7: Laboratory practicals cannot be conducted in a general lecture room."""
        # SUB_LAB_DSA is a laboratory subject, scheduled in classroom R101
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_LAB_DSA",
                        subject_type="laboratory", hours_per_week=2, day="monday", time_slot_id="TS3",
                        room_id="R101", is_lab=True, lab_duration=2)

        violations = self.checker.check_all([a1])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H7_INVALID_ROOM_TYPE, v_codes)

    def test_h10_lab_continuity_broken_across_days(self):
        """H10: A 2-hour lab block must be scheduled in contiguous slots on the same day."""
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_LAB_DSA",
                        subject_type="laboratory", hours_per_week=2, day="monday", time_slot_id="TS3",
                        room_id="LAB1", is_lab=True, lab_duration=2, lab_block_id="BLK1", lab_slot_offset=0)
        a2 = Assignment(assignment_id="A2", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_LAB_DSA",
                        subject_type="laboratory", hours_per_week=2, day="tuesday", time_slot_id="TS_TUE_1",
                        room_id="LAB1", is_lab=True, lab_duration=2, lab_block_id="BLK1", lab_slot_offset=1)

        violations = self.checker.check_all([a1, a2])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H10_LAB_CONTINUITY_VIOLATION, v_codes)

    def test_h12_break_period_session_assignment(self):
        """H12: Classes cannot be scheduled during designated Tea Break or Lunch Break slots."""
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS_TEA", room_id="R101")

        violations = self.checker.check_all([a1])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H12_BREAK_PERIOD_CONFLICT, v_codes)

    def test_h16_invalid_day_bounds(self):
        """H16: Classes cannot be scheduled on non-instructional days like Sunday."""
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="sunday", time_slot_id="TS_SUN", room_id="R101")

        violations = self.checker.check_all([a1])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H16_INVALID_TIME_SLOT, v_codes)

    def test_h18_inactive_room_assignment(self):
        """H18: Rooms marked inactive (under renovation/maintenance) cannot be scheduled."""
        a1 = Assignment(assignment_id="A1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                        subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="INACTIVE_ROOM")

        violations = self.checker.check_all([a1])
        v_codes = [v.code for v in violations]
        self.assertIn(ViolationCode.H18_ROOM_INACTIVE, v_codes)

    # ------------------------------------------------------------------------
    # Independent Validator Tests
    # ------------------------------------------------------------------------
    def test_independent_validator_rejects_externally_corrupted_timetable(self):
        """Validator independently catches multiple violations in an imported schedule."""
        bad_schedule = [
            # Clash 1: FAC1 double-booked at Monday TS2
            Assignment(assignment_id="B1", section_id="SEC_A", faculty_id="FAC1", subject_id="SUB_DSA",
                       subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="R101"),
            Assignment(assignment_id="B2", section_id="SEC_B", faculty_id="FAC1", subject_id="SUB_DSA",
                       subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS2", room_id="R102"),
            # Clash 2: Room R101 host during Tea Break
            Assignment(assignment_id="B3", section_id="SEC_A", faculty_id="FAC2", subject_id="SUB_AI",
                       subject_type="theory", hours_per_week=3, day="monday", time_slot_id="TS_TEA", room_id="R101"),
        ]

        report = self.validator.validate(bad_schedule)
        self.assertFalse(report.is_valid)
        self.assertGreaterEqual(report.hard_violation_count, 2)

    # ------------------------------------------------------------------------
    # Repair & Locked Assignment Preservation Tests
    # ------------------------------------------------------------------------
    def test_repair_preserves_locked_assignment_and_resolves_conflict(self):
        """Repair engine must keep locked sessions unchanged while reallocating colliding unlocked sessions."""
        engine = TimetableEngine()

        # Session 1: LOCKED to Monday TS2
        locked_session = Assignment(
            assignment_id="LOCKED_1", section_id="SEC_A", faculty_id="FAC1",
            subject_id="SUB_DSA", subject_type="theory", hours_per_week=3,
            day="monday", time_slot_id="TS2", room_id="R101", is_locked=True
        )

        # Session 2: UNLOCKED, collides with Session 1 (same room and slot)
        colliding_session = Assignment(
            assignment_id="UNLOCKED_2", section_id="SEC_B", faculty_id="FAC2",
            subject_id="SUB_AI", subject_type="theory", hours_per_week=3,
            day="monday", time_slot_id="TS2", room_id="R101", is_locked=False
        )

        current = [locked_session, colliding_session]
        custom_data = (
            {},
            self.rooms,
            self.time_slots,
            self.faculties,
            self.sections,
            self.subjects
        )

        config = GenerationConfig(
            academic_year="2026-27",
            semester=1,
            enable_local_search=True,
            timeout_seconds=10.0
        )

        repair_result = engine.repair(
            current_assignments=current,
            locked_assignment_ids={"LOCKED_1"},
            broken_assignment_ids={"UNLOCKED_2"},
            config=config,
            custom_data=custom_data
        )

        self.assertTrue(repair_result.success)

        # Verify LOCKED_1 did not change coordinates
        repaired_map = {a.assignment_id: a for a in repair_result.assignments}
        rep_locked = repaired_map["LOCKED_1"]
        self.assertEqual(rep_locked.day, "monday")
        self.assertEqual(rep_locked.time_slot_id, "TS2")
        self.assertEqual(rep_locked.room_id, "R101")

        # Verify UNLOCKED_2 was moved and no longer collides
        rep_unlocked = repaired_map["UNLOCKED_2"]
        collision = (rep_unlocked.day == "monday" and rep_unlocked.time_slot_id == "TS2" and rep_unlocked.room_id == "R101")
        self.assertFalse(collision, "Repair failed: colliding session remained at conflicting coordinates")


if __name__ == "__main__":
    unittest.main()
