"""
Optimization Metrics Calculator
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus
Phase 4: Standardized Academic & Infrastructure Metrics
"""
import math
from typing import Dict, List, Optional, Set, Tuple
from .models import (
    Assignment, RoomInfo, TimeSlotInfo, FacultyInfo, SectionInfo, SubjectInfo,
    OptimizationMetrics, ValidationReport
)


class OptimizationMetricsCalculator:
    """Calculates 12 standardized academic and infrastructure optimization metrics."""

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
        self.active_slots.sort(key=lambda s: s.slot_number)
        self.slot_order = {ts.id: i for i, ts in enumerate(self.active_slots)}
        self.total_slots_per_week = len(self.active_slots) * len(self.DAYS)

    def calculate(
        self,
        assignments: List[Assignment],
        validation_report: Optional[ValidationReport] = None,
        execution_time_seconds: float = 0.0,
        baseline_assignments: Optional[List[Assignment]] = None,
        population_diversity: float = 0.0,
    ) -> OptimizationMetrics:
        """Computes all 12 metrics from scheduled assignments."""
        placed = [a for a in assignments if a.is_placed()]
        unscheduled_count = len(assignments) - len(placed)

        # 1. Hard violations & Soft fitness
        hard_count = validation_report.hard_violation_count if validation_report else 0
        soft_fitness = validation_report.fitness_score if validation_report else 0.0

        # 2. Room & Lab Utilization
        total_active_rooms = len([r for r in self.rooms.values() if r.is_active])
        total_active_labs = len([r for r in self.rooms.values() if r.is_active and r.room_type == "laboratory"])

        total_room_capacity_slots = max(1, total_active_rooms * self.total_slots_per_week)
        total_lab_capacity_slots = max(1, total_active_labs * self.total_slots_per_week)

        occupied_room_slots = len(placed)
        occupied_lab_slots = len([a for a in placed if a.is_lab or (self.subjects.get(a.subject_id) and self.subjects[a.subject_id].subject_type == "laboratory")])

        room_utilization = (occupied_room_slots / total_room_capacity_slots) * 100.0
        lab_utilization = (occupied_lab_slots / total_lab_capacity_slots) * 100.0

        # 3. Faculty Workload Variance & Faculty Gaps
        faculty_hours: Dict[str, int] = {fid: 0 for fid in self.faculties}
        faculty_day_slots: Dict[Tuple[str, str], List[int]] = {}

        for a in placed:
            faculty_hours[a.faculty_id] = faculty_hours.get(a.faculty_id, 0) + 1
            slot_idx = self.slot_order.get(a.time_slot_id, 0)
            faculty_day_slots.setdefault((a.faculty_id, a.day.lower() if a.day else ""), []).append(slot_idx)

        # Variance: mean and variance of weekly teaching hours across faculty
        active_faculty_hrs = [h for h in faculty_hours.values() if h > 0]
        if active_faculty_hrs:
            mean_hrs = sum(active_faculty_hrs) / len(active_faculty_hrs)
            fac_variance = sum((h - mean_hrs) ** 2 for h in active_faculty_hrs) / len(active_faculty_hrs)
        else:
            fac_variance = 0.0

        # Faculty gaps: holes between classes on any day
        faculty_gap_count = 0
        for (fid, day), slots in faculty_day_slots.items():
            if len(slots) > 1:
                sorted_slots = sorted(slots)
                for i in range(1, len(sorted_slots)):
                    gap = sorted_slots[i] - sorted_slots[i - 1] - 1
                    if gap > 0:
                        faculty_gap_count += gap

        # 4. Section Gaps & Room Movements
        section_day_slots: Dict[Tuple[str, str], List[Tuple[int, Assignment]]] = {}
        for a in placed:
            slot_idx = self.slot_order.get(a.time_slot_id, 0)
            section_day_slots.setdefault((a.section_id, a.day.lower() if a.day else ""), []).append((slot_idx, a))

        section_gap_count = 0
        room_movement_count = 0
        section_daily_loads: Dict[str, List[int]] = {sid: [] for sid in self.sections}

        for (sid, day), slots_list in section_day_slots.items():
            section_daily_loads.setdefault(sid, []).append(len(slots_list))
            if len(slots_list) > 1:
                slots_sorted = sorted(slots_list, key=lambda x: x[0])
                for i in range(1, len(slots_sorted)):
                    prev_idx, prev_a = slots_sorted[i - 1]
                    curr_idx, curr_a = slots_sorted[i]
                    gap = curr_idx - prev_idx - 1
                    if gap > 0:
                        section_gap_count += gap

                    # Room movement: section hops rooms on same day
                    if prev_a.room_id and curr_a.room_id and prev_a.room_id != curr_a.room_id:
                        room_movement_count += 1

        # Daily workload balance: average spread across non-empty days
        daily_spreads = []
        for sid, loads in section_daily_loads.items():
            if len(loads) > 1:
                daily_spreads.append(max(loads) - min(loads))
        avg_daily_spread = sum(daily_spreads) / len(daily_spreads) if daily_spreads else 0.0

        # 5. Perturbation metrics (if comparing against baseline schedule)
        sessions_moved = 0
        rooms_changed = 0
        affected_sections: Set[str] = set()

        if baseline_assignments:
            baseline_map = {b.assignment_id: b for b in baseline_assignments}
            for a in assignments:
                b = baseline_map.get(a.assignment_id)
                if b:
                    moved = (a.day != b.day or a.time_slot_id != b.time_slot_id)
                    room_chg = (a.room_id != b.room_id)
                    if moved:
                        sessions_moved += 1
                        affected_sections.add(a.section_id)
                    if room_chg:
                        rooms_changed += 1
                        affected_sections.add(a.section_id)

        total_perturbation = sessions_moved + rooms_changed

        return OptimizationMetrics(
            hard_violations_count=hard_count,
            soft_fitness_score=soft_fitness,
            room_utilization_percent=room_utilization,
            lab_utilization_percent=lab_utilization,
            faculty_workload_variance=fac_variance,
            section_gap_score=section_gap_count,
            faculty_gap_score=faculty_gap_count,
            daily_workload_balance=avg_daily_spread,
            room_movement_count=room_movement_count,
            unscheduled_session_count=unscheduled_count,
            execution_time_seconds=execution_time_seconds,
            repair_perturbation_count=total_perturbation,
            sessions_moved=sessions_moved,
            rooms_changed=rooms_changed,
            affected_sections_count=len(affected_sections),
            population_diversity=population_diversity,
        )
