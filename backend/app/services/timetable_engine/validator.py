"""
Independent Timetable Validator
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus

Provides a decoupled validation layer for any timetable schedule (generated or manual).
Audits H1–H20 and S1–S14 without relying on solver internal state.
"""
from typing import Dict, List, Optional, Any
from .models import (
    Assignment, RoomInfo, TimeSlotInfo, FacultyInfo, SectionInfo, SubjectInfo,
    ValidationReport
)
from .hard_constraints import HardConstraintChecker
from .soft_constraints import SoftConstraintEvaluator


class TimetableValidator:
    """Independent auditor for timetable validity and optimization scoring."""

    def __init__(
        self,
        rooms: Dict[str, RoomInfo],
        time_slots: Dict[str, TimeSlotInfo],
        faculties: Dict[str, FacultyInfo],
        sections: Dict[str, SectionInfo],
        subjects: Dict[str, SubjectInfo],
        soft_weights: Optional[Dict[str, float]] = None,
    ):
        self.hard_checker = HardConstraintChecker(rooms, time_slots, faculties, sections, subjects)
        self.soft_evaluator = SoftConstraintEvaluator(rooms, time_slots, faculties, sections, subjects, soft_weights)

    def validate(self, assignments: List[Assignment]) -> ValidationReport:
        """Runs complete independent audit and returns a ValidationReport."""
        hard_violations = self.hard_checker.check_all(assignments)
        soft_score, penalties, soft_violations = self.soft_evaluator.evaluate(assignments)

        is_valid = len(hard_violations) == 0
        total_count = len(assignments)
        placed_count = len([a for a in assignments if a.is_placed()])

        all_violations = hard_violations + soft_violations

        # If there are hard violations, adjust fitness score downwards
        fitness_score = soft_score if is_valid else max(0.0, soft_score - (len(hard_violations) * 20.0))

        return ValidationReport(
            is_valid=is_valid,
            total_assignments=total_count,
            placed_assignments=placed_count,
            hard_violation_count=len(hard_violations),
            soft_violation_count=len(soft_violations),
            fitness_score=fitness_score,
            violations=all_violations,
            penalty_breakdown=penalties,
        )
