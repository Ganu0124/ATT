"""
Diagnostic Explanation Engine for Timetable Unsatisfiability
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus

Identifies root causes when a feasible schedule cannot be found:
- Capacity bottlenecks
- Workload oversubscription
- Room starvation
- Mutual unavailability deadlocks
"""
from typing import Dict, List, Optional, Set, Tuple
from .models import (
    SessionRequirement, RoomInfo, TimeSlotInfo, FacultyInfo, SectionInfo, SubjectInfo
)


class DiagnosticEngine:
    """Analyzes requirements against resource limits to diagnose unsatisfiability."""

    DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

    def __init__(
        self,
        rooms: Dict[str, RoomInfo],
        time_slots: Dict[str, TimeSlotInfo],
        faculties: Dict[str, FacultyInfo],
        sections: Dict[str, SectionInfo],
        subjects: Dict[str, SubjectInfo],
    ):
        self.rooms = rooms
        self.time_slots = time_slots
        self.faculties = faculties
        self.sections = sections
        self.subjects = subjects
        self.active_slots = [ts for ts in time_slots.values() if not ts.is_break]
        self.weekly_teaching_slots = len(self.active_slots) * len(self.DAYS)

    def analyze_feasibility(self, requirements: List[SessionRequirement]) -> List[str]:
        """
        Pre-flight diagnostic check: verifies if requirements are mathematically satisfiable
        given available time slots, rooms, and faculty capacity.
        """
        diagnostics: List[str] = []

        # 1. Section weekly load vs weekly capacity
        section_req_count: Dict[str, int] = {}
        for r in requirements:
            section_req_count[r.section_id] = section_req_count.get(r.section_id, 0) + 1

        for sec_id, total_hrs in section_req_count.items():
            sec_name = self.sections[sec_id].name if sec_id in self.sections else sec_id
            if total_hrs > self.weekly_teaching_slots:
                diagnostics.append(
                    f"SECTION OVERSATURATION: Section '{sec_name}' requires {total_hrs} weekly hours, "
                    f"which exceeds the maximum available active periods ({self.weekly_teaching_slots})."
                )

        # 2. Faculty workload vs weekly max limit
        faculty_req_count: Dict[str, int] = {}
        for r in requirements:
            faculty_req_count[r.faculty_id] = faculty_req_count.get(r.faculty_id, 0) + 1

        for fac_id, total_hrs in faculty_req_count.items():
            faculty = self.faculties.get(fac_id)
            if faculty:
                if total_hrs > faculty.max_hours_per_week:
                    diagnostics.append(
                        f"FACULTY OVERLOAD: Faculty '{faculty.name}' assigned {total_hrs} hours, "
                        f"exceeding max allowed {faculty.max_hours_per_week} hours/week."
                    )
                # Check faculty availability slots
                if faculty.availability:
                    avail_count = sum(len(slots) for slots in faculty.availability.values())
                    if total_hrs > avail_count:
                        diagnostics.append(
                            f"FACULTY UNAVAILABILITY: Faculty '{faculty.name}' requires {total_hrs} hours, "
                            f"but has only marked {avail_count} available slots in the system."
                        )

        # 3. Laboratory room capacity
        lab_requirements = [r for r in requirements if r.is_lab]
        active_labs = [r for r in self.rooms.values() if r.is_active and r.room_type == "laboratory"]
        total_lab_slot_capacity = len(active_labs) * self.weekly_teaching_slots

        if len(lab_requirements) > total_lab_slot_capacity:
            diagnostics.append(
                f"LABORATORY STARVATION: Total laboratory session hours ({len(lab_requirements)}) "
                f"exceeds total institutional lab capacity ({total_lab_slot_capacity} slot-hours across {len(active_labs)} labs)."
            )

        # 4. Classroom capacity vs Section strength
        active_classrooms = [r for r in self.rooms.values() if r.is_active and r.room_type != "laboratory"]
        max_classroom_capacity = max([r.capacity for r in active_classrooms], default=0)

        for sec_id in section_req_count:
            sec = self.sections.get(sec_id)
            if sec and sec.strength > max_classroom_capacity:
                diagnostics.append(
                    f"CLASSROOM CAPACITY DEFICIT: Section '{sec.name}' strength ({sec.strength}) "
                    f"exceeds largest available classroom capacity ({max_classroom_capacity})."
                )

        return diagnostics
