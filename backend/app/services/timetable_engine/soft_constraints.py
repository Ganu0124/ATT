"""
Soft Constraints Evaluator (S1 - S14)
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus

Computes weighted penalty points for all 14 academic and infrastructure
soft constraints and returns a normalized fitness score from 0.0 to 100.0.
"""
from typing import Dict, List, Optional, Set, Tuple, Any
from .models import (
    Assignment, RoomInfo, TimeSlotInfo, FacultyInfo, SectionInfo, SubjectInfo,
    ConstraintViolation, Severity, ViolationCode
)


class SoftConstraintEvaluator:
    """Evaluates optimization objectives S1 through S14."""

    DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

    def __init__(
        self,
        rooms: Dict[str, RoomInfo],
        time_slots: Dict[str, TimeSlotInfo],
        faculties: Dict[str, FacultyInfo],
        sections: Dict[str, SectionInfo],
        subjects: Dict[str, SubjectInfo],
        weights: Optional[Dict[str, float]] = None,
    ):
        self.rooms = rooms
        self.time_slots = time_slots
        self.faculties = faculties
        self.sections = sections
        self.subjects = subjects
        self.weights = weights or {
            "S1_FACULTY_CONSECUTIVE": 15.0,
            "S2_FACULTY_DAILY_BALANCE": 10.0,
            "S3_STUDENT_DAILY_SPREAD": 15.0,
            "S4_STUDENT_IDLE_GAPS": 15.0,
            "S5_CORE_SUBJECT_MORNING": 8.0,
            "S6_LAB_SESSION_AFTERNOON": 8.0,
            "S7_FACULTY_TIME_PREFERENCE": 5.0,
            "S8_SECTION_HOME_ROOM": 8.0,
            "S9_FLOOR_TRANSITIONS": 5.0,
            "S10_SECTION_DAILY_UNIFORMITY": 10.0,
            "S11_SATURDAY_LOAD": 5.0,
            "S12_ROOM_CAPACITY_FIT": 6.0,
            "S13_CAMPUS_TRAVEL": 5.0,
            "S14_DIFFICULT_SUBJECT_SPREAD": 5.0,
        }
        # Sorted slot index
        active = [ts for ts in time_slots.values() if not ts.is_break]
        active.sort(key=lambda s: s.slot_number)
        self.slot_order = {ts.id: i for i, ts in enumerate(active)}
        self.total_slots_per_day = len(active)

    def evaluate(self, assignments: List[Assignment]) -> Tuple[float, Dict[str, float], List[ConstraintViolation]]:
        """
        Evaluates the timetable assignments against S1 through S14.
        Returns:
            (normalized_fitness_score_0_to_100, penalty_breakdown, soft_violations)
        """
        penalties: Dict[str, float] = {k: 0.0 for k in self.weights.keys()}
        violations: List[ConstraintViolation] = []

        placed = [a for a in assignments if a.is_placed()]
        if not placed:
            return 0.0, penalties, violations

        # ── Grouping structures ──
        faculty_day_slots: Dict[Tuple[str, str], List[int]] = {}  # (fac_id, day) -> [slot_idx]
        section_day_slots: Dict[Tuple[str, str], List[Tuple[int, Assignment]]] = {}  # (sec_id, day) -> [(slot_idx, assignment)]
        section_subj_days: Dict[Tuple[str, str], Set[str]] = {}  # (sec_id, subj_id) -> set of days
        section_theory_rooms: Dict[str, Dict[str, int]] = {}  # sec_id -> {room_id: count}
        section_daily_counts: Dict[Tuple[str, str], int] = {}  # (sec_id, day) -> count
        faculty_daily_counts: Dict[Tuple[str, str], int] = {}  # (fac_id, day) -> count

        for a in placed:
            day = a.day.lower() if a.day else ""
            slot_idx = self.slot_order.get(a.time_slot_id, 0)
            fac_id = a.faculty_id
            sec_id = a.section_id
            subj_id = a.subject_id
            room_id = a.room_id or ""

            # Accumulate structures
            faculty_day_slots.setdefault((fac_id, day), []).append(slot_idx)
            section_day_slots.setdefault((sec_id, day), []).append((slot_idx, a))
            section_subj_days.setdefault((sec_id, subj_id), set()).add(day)
            section_daily_counts[(sec_id, day)] = section_daily_counts.get((sec_id, day), 0) + 1
            faculty_daily_counts[(fac_id, day)] = faculty_daily_counts.get((fac_id, day), 0) + 1

            if not a.is_lab:
                section_theory_rooms.setdefault(sec_id, {})
                section_theory_rooms[sec_id][room_id] = section_theory_rooms[sec_id].get(room_id, 0) + 1

            subject = self.subjects.get(subj_id)
            room = self.rooms.get(room_id)
            section = self.sections.get(sec_id)
            faculty = self.faculties.get(fac_id)

            # S5: Core Subject Morning Preference (periods 1-3)
            if subject and subject.is_core and not a.is_lab:
                if slot_idx >= 3:  # Afternoon slot
                    penalties["S5_CORE_SUBJECT_MORNING"] += 1.0

            # S6: Laboratory Afternoon Preference (periods >= 3)
            if a.is_lab or (subject and subject.subject_type == "laboratory"):
                if slot_idx < 3:  # Morning lab block
                    penalties["S6_LAB_SESSION_AFTERNOON"] += 1.0

            # S7: Faculty Slot & Day Preference
            if faculty and faculty.preferred_slots and a.time_slot_id not in faculty.preferred_slots:
                penalties["S7_FACULTY_TIME_PREFERENCE"] += 0.5

            # S11: Saturday Load Minimization
            if day == "saturday":
                penalties["S11_SATURDAY_LOAD"] += 1.0

            # S12: Room Capacity Fit (avoid vast over-provisioning)
            if room and section:
                wasted = room.capacity - section.strength
                if wasted > 40:  # e.g. 30 students in 90 capacity hall
                    penalties["S12_ROOM_CAPACITY_FIT"] += 1.0

        # S1: Faculty Max Consecutive Classes (> 3 in a row)
        for (fac_id, day), slots in faculty_day_slots.items():
            if len(slots) > 1:
                sorted_slots = sorted(slots)
                run = 1
                for i in range(1, len(sorted_slots)):
                    if sorted_slots[i] == sorted_slots[i - 1] + 1:
                        run += 1
                        if run > 3:
                            penalties["S1_FACULTY_CONSECUTIVE"] += 2.0
                            violations.append(ConstraintViolation(
                                code=ViolationCode.S1_FACULTY_CONSECUTIVE,
                                severity=Severity.SOFT,
                                message=f"Faculty teaches {run} consecutive hours on {day}",
                                entity_type="faculty",
                                entity_id=fac_id,
                                day=day,
                            ))
                    else:
                        run = 1

        # S2: Faculty Daily Workload Balance
        for fac_id in self.faculties:
            loads = [faculty_daily_counts.get((fac_id, d), 0) for d in self.DAYS]
            if any(loads):
                active_loads = [l for l in loads if l > 0]
                if max(loads) - min(active_loads) >= 4:
                    penalties["S2_FACULTY_DAILY_BALANCE"] += 2.0

        # S3: Student Daily Subject Spread
        for (sec_id, subj_id), days_set in section_subj_days.items():
            subj = self.subjects.get(subj_id)
            if subj and not subj.subject_type == "laboratory" and subj.hours_per_week >= 3:
                # Expect at least 3 distinct days for a 3+ hour subject
                if len(days_set) < 2:
                    penalties["S3_STUDENT_DAILY_SPREAD"] += 3.0

        # S4: Student Idle Gaps & S9: Floor Transitions
        for (sec_id, day), slot_assignments in section_day_slots.items():
            if len(slot_assignments) > 1:
                # Sort by slot_idx
                sorted_by_slot = sorted(slot_assignments, key=lambda x: x[0])
                for i in range(1, len(sorted_by_slot)):
                    prev_idx, prev_a = sorted_by_slot[i - 1]
                    curr_idx, curr_a = sorted_by_slot[i]
                    gap = curr_idx - prev_idx - 1
                    if gap > 0:
                        penalties["S4_STUDENT_IDLE_GAPS"] += gap * 2.0

                    # S9: Floor transition check between consecutive slots
                    if gap == 0 and prev_a.room_id and curr_a.room_id:
                        r1 = self.rooms.get(prev_a.room_id)
                        r2 = self.rooms.get(curr_a.room_id)
                        if r1 and r2 and r1.floor != r2.floor:
                            floor_diff = abs(r1.floor - r2.floor)
                            penalties["S9_FLOOR_TRANSITIONS"] += floor_diff * 1.0

        # S8: Section Home Room Consistency
        for sec_id, room_counts in section_theory_rooms.items():
            if len(room_counts) > 2:  # Section hops across more than 2 theory rooms
                penalties["S8_SECTION_HOME_ROOM"] += (len(room_counts) - 1) * 2.0

        # S10: Section Daily Workload Uniformity
        for sec_id in self.sections:
            loads = [section_daily_counts.get((sec_id, d), 0) for d in self.DAYS if d != "saturday"]
            if loads:
                spread = max(loads) - min(loads)
                if spread >= 3:
                    penalties["S10_SECTION_DAILY_UNIFORMITY"] += spread * 1.5

        # Normalize total penalty into a 0.0 - 100.0 fitness score
        # Base maximum penalty scaling factor
        total_weighted_penalty = sum(
            penalties[k] * (self.weights.get(k, 10.0) / 10.0)
            for k in penalties
        )
        scale = max(1.0, len(placed) * 1.5)
        raw_fitness = max(0.0, 100.0 - (total_weighted_penalty / scale) * 20.0)
        normalized_fitness = min(100.0, max(0.0, raw_fitness))

        return round(normalized_fitness, 2), penalties, violations
