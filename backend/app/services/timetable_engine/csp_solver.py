"""
Enhanced Constraint Satisfaction Problem (CSP) Solver
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus
Phase 4: Dynamic LCV Heuristic, Configurable Lab Duration, and Enhanced Propagation
"""
import time
import copy
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple, Any

from .models import (
    Assignment, SessionRequirement, RoomInfo, TimeSlotInfo, FacultyInfo,
    SectionInfo, SubjectInfo
)
from .room_allocator import RoomAllocator

logger = logging.getLogger(__name__)


@dataclass
class CSPState:
    """Tracks resource occupancy state during CSP backtracking search."""
    # (faculty_id, day, slot_id) -> bool
    faculty_slots: Set[Tuple[str, str, str]] = field(default_factory=set)
    # (room_id, day, slot_id) -> bool
    room_slots: Set[Tuple[str, str, str]] = field(default_factory=set)
    # (section_id, day, slot_id) -> bool
    section_slots: Set[Tuple[str, str, str]] = field(default_factory=set)
    # (faculty_id, day) -> list of slot numbers
    faculty_consecutive: Dict[Tuple[str, str], List[int]] = field(default_factory=dict)
    # lab_block_id -> (day, slot_id, room_id, slot_number, duration)
    lab_block_placements: Dict[str, Tuple[str, str, str, int, int]] = field(default_factory=dict)


class EnhancedCSPSolver:
    """Intelligent CSP solver implementing MRV, Dynamic LCV, and Configurable Lab Duration."""

    DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

    def __init__(
        self,
        session_requirements: List[SessionRequirement],
        rooms: Dict[str, RoomInfo],
        time_slots: Dict[str, TimeSlotInfo],
        faculties: Dict[str, FacultyInfo],
        sections: Dict[str, SectionInfo],
        subjects: Dict[str, SubjectInfo],
        max_consecutive_faculty_hours: int = 3,
        enable_dynamic_lcv: bool = True,
        timeout_seconds: float = 45.0,
    ):
        self.requirements = session_requirements
        self.rooms = rooms
        self.time_slots = time_slots
        self.faculties = faculties
        self.sections = sections
        self.subjects = subjects
        self.max_consecutive = max_consecutive_faculty_hours
        self.enable_dynamic_lcv = enable_dynamic_lcv
        self.timeout_seconds = timeout_seconds

        # Precompute active teaching slots (ignore breaks)
        self.active_slots = [s for s in time_slots.values() if not s.is_break]
        self.active_slots.sort(key=lambda s: s.slot_number)
        self.slot_by_id = {s.id: s for s in self.active_slots}
        self.slot_by_number = {s.slot_number: s for s in self.active_slots}

        self.room_allocator = RoomAllocator(rooms)

        # Performance metrics
        self.nodes_explored = 0
        self.backtracks = 0
        self.start_time = 0.0

    def solve(self) -> Tuple[List[Assignment], int, int, float]:
        """
        Executes MRV backtracking search with Dynamic LCV.
        Returns:
            (assignments, nodes_explored, backtracks, elapsed_time)
        """
        self.nodes_explored = 0
        self.backtracks = 0
        self.start_time = time.time()

        initial_state = CSPState()
        assignments_map: Dict[str, Assignment] = {}

        # 1. First lock any pre-existing locked requirements
        unplaced_reqs: List[SessionRequirement] = []
        for req in self.requirements:
            if req.is_locked and req.locked_day and req.locked_slot_id and req.locked_room_id:
                asgn = Assignment(
                    assignment_id=req.assignment_id,
                    section_id=req.section_id,
                    faculty_id=req.faculty_id,
                    subject_id=req.subject_id,
                    subject_type=req.subject_type,
                    hours_per_week=req.hours_per_week,
                    day=req.locked_day,
                    time_slot_id=req.locked_slot_id,
                    room_id=req.locked_room_id,
                    room_code=self.rooms[req.locked_room_id].code if req.locked_room_id in self.rooms else "",
                    room_name=self.rooms[req.locked_room_id].name if req.locked_room_id in self.rooms else "",
                    is_lab=req.is_lab,
                    lab_block_id=req.lab_block_id,
                    lab_slot_offset=req.lab_slot_offset,
                    lab_duration=getattr(req, "lab_duration", 2),
                    is_locked=True,
                )
                assignments_map[req.session_id] = asgn
                self._apply_to_state(asgn, initial_state)
            else:
                unplaced_reqs.append(req)

        # 2. Run backtracking search
        solution = self._backtrack(unplaced_reqs, initial_state, assignments_map)
        elapsed = time.time() - self.start_time

        if solution is not None:
            result_list = list(solution.values())
            return result_list, self.nodes_explored, self.backtracks, elapsed

        # Fallback partial placement
        logger.warning("CSP solver did not find full solution within constraints, returning best effort.")
        return list(assignments_map.values()), self.nodes_explored, self.backtracks, elapsed

    def _backtrack(
        self,
        remaining_reqs: List[SessionRequirement],
        state: CSPState,
        placed_map: Dict[str, Assignment],
    ) -> Optional[Dict[str, Assignment]]:
        if not remaining_reqs:
            return placed_map

        # Timeout check
        if time.time() - self.start_time > self.timeout_seconds:
            logger.warning("CSP search timeout reached.")
            return placed_map

        self.nodes_explored += 1

        # MRV Heuristic: Choose variable with the smallest valid domain
        best_req_idx = -1
        best_domain = None
        min_domain_size = float("inf")

        for i, req in enumerate(remaining_reqs):
            # If lab block subsequent hour (offset > 0), domain is uniquely determined by 1st hour
            if req.is_lab and req.lab_slot_offset > 0 and req.lab_block_id in state.lab_block_placements:
                best_req_idx = i
                best_domain = self._get_subsequent_lab_hour_domain(req, state)
                break

            domain = self._compute_domain(req, state)
            if len(domain) < min_domain_size:
                min_domain_size = len(domain)
                best_req_idx = i
                best_domain = domain
                if min_domain_size == 0:
                    break  # Forward checking: Dead end found, prune branch immediately

        if best_domain is None or len(best_domain) == 0:
            self.backtracks += 1
            return None

        req = remaining_reqs[best_req_idx]
        next_remaining = remaining_reqs[:best_req_idx] + remaining_reqs[best_req_idx + 1:]

        # Apply Dynamic LCV (Least Constraining Value) ordering if enabled
        ordered_domain = self._order_values_lcv(req, best_domain, next_remaining, state) if self.enable_dynamic_lcv else best_domain

        for day, slot_id, room_id in ordered_domain:
            if not self._is_consistent(req, day, slot_id, room_id, state):
                continue

            # If placing 1st hour of continuous lab, verify all subsequent periods exist and are consistent
            lab_dur = getattr(req, "lab_duration", 2)
            if req.is_lab and req.lab_slot_offset == 0 and lab_dur > 1:
                slot_info = self.slot_by_id.get(slot_id)
                if not slot_info:
                    continue
                
                # Check that all consecutive slots s_0 + k are valid
                can_place_full_lab = True
                for offset in range(1, lab_dur):
                    next_s_num = slot_info.slot_number + offset
                    next_slot = self.slot_by_number.get(next_s_num)
                    if not next_slot or next_slot.is_break:
                        can_place_full_lab = False
                        break
                    dummy_req = copy.deepcopy(req)
                    dummy_req.lab_slot_offset = offset
                    if not self._is_consistent(dummy_req, day, next_slot.id, room_id, state):
                        can_place_full_lab = False
                        break

                if not can_place_full_lab:
                    continue

            # Apply assignment
            room = self.rooms.get(room_id)
            asgn = Assignment(
                assignment_id=req.assignment_id,
                section_id=req.section_id,
                faculty_id=req.faculty_id,
                subject_id=req.subject_id,
                subject_type=req.subject_type,
                hours_per_week=req.hours_per_week,
                day=day,
                time_slot_id=slot_id,
                room_id=room_id,
                room_code=room.code if room else "",
                room_name=room.name if room else "",
                is_lab=req.is_lab,
                lab_block_id=req.lab_block_id,
                lab_slot_offset=req.lab_slot_offset,
                lab_duration=lab_dur,
                elective_group_id=req.elective_group_id,
            )

            new_state = copy.deepcopy(state)
            self._apply_to_state(asgn, new_state)
            placed_map[req.session_id] = asgn

            result = self._backtrack(next_remaining, new_state, placed_map)
            if result is not None:
                return result

            # Backtrack
            del placed_map[req.session_id]
            self.backtracks += 1

        return None

    def _order_values_lcv(
        self,
        req: SessionRequirement,
        domain: List[Tuple[str, str, str]],
        remaining_reqs: List[SessionRequirement],
        state: CSPState,
    ) -> List[Tuple[str, str, str]]:
        """
        Ranks candidate values by Least Constraining Value (LCV) heuristic.
        Measures the number of choices eliminated from remaining unassigned neighbor variables.
        Lower impact score = less constraining = tried first.
        Preserves deterministic tie-breaking.
        """
        if len(domain) <= 1 or not remaining_reqs:
            return domain

        # Identify neighbor variables sharing faculty or section
        fac_neighbors = [r for r in remaining_reqs if r.faculty_id == req.faculty_id]
        sec_neighbors = [r for r in remaining_reqs if r.section_id == req.section_id]

        scored_values: List[Tuple[int, int, Tuple[str, str, str]]] = []

        for idx, (day, slot_id, room_id) in enumerate(domain):
            impact = 0

            # 1. Faculty neighbor domain reduction: every remaining session for this faculty loses (day, slot_id)
            impact += len(fac_neighbors)

            # 2. Section neighbor domain reduction: every remaining session for this section loses (day, slot_id)
            impact += len(sec_neighbors)

            # 3. Room conflict reduction: any assignment that might want this room at (day, slot_id)
            for r in remaining_reqs:
                if (room_id, day, slot_id) in state.room_slots:
                    impact += 1

            # idx preserves deterministic tie-breaker (favors highest suitability room)
            scored_values.append((impact, idx, (day, slot_id, room_id)))

        # Sort ascending by impact (least constraining first)
        scored_values.sort(key=lambda x: (x[0], x[1]))
        return [item[2] for item in scored_values]

    def _compute_domain(self, req: SessionRequirement, state: CSPState) -> List[Tuple[str, str, str]]:
        """Generates candidate (day, slot_id, room_id) values."""
        section = self.sections.get(req.section_id)
        subject = self.subjects.get(req.subject_id)
        suitable_rooms = self.room_allocator.get_suitable_rooms(section, subject, is_lab=req.is_lab)

        lab_dur = getattr(req, "lab_duration", 2)
        domain = []
        for day in self.DAYS:
            for slot in self.active_slots:
                # If 1st hour of continuous lab block, skip periods that don't have enough remaining slots
                if req.is_lab and req.lab_slot_offset == 0 and lab_dur > 1:
                    if slot.slot_number + (lab_dur - 1) not in self.slot_by_number:
                        continue

                # Faculty availability filter
                faculty = self.faculties.get(req.faculty_id)
                if faculty and faculty.availability and day in faculty.availability:
                    if slot.id not in faculty.availability[day]:
                        continue
                if faculty and (day, slot.id) in faculty.leaves:
                    continue

                # Forward checking: prune values occupied in current partial state
                if (req.faculty_id, day, slot.id) in state.faculty_slots:
                    continue
                if (req.section_id, day, slot.id) in state.section_slots:
                    continue

                for room in suitable_rooms[:3]:  # Top 3 ranked rooms for search efficiency
                    if (room.id, day, slot.id) in state.room_slots:
                        continue
                    domain.append((day, slot.id, room.id))

        return domain

    def _get_subsequent_lab_hour_domain(self, req: SessionRequirement, state: CSPState) -> List[Tuple[str, str, str]]:
        """Computes deterministic continuous slot domain for offset > 0 of a lab block."""
        if not req.lab_block_id or req.lab_block_id not in state.lab_block_placements:
            return []
        first_day, first_slot_id, first_room_id, first_slot_num, _ = state.lab_block_placements[req.lab_block_id]
        target_slot_num = first_slot_num + req.lab_slot_offset
        next_slot = self.slot_by_number.get(target_slot_num)
        if next_slot and not next_slot.is_break:
            return [(first_day, next_slot.id, first_room_id)]
        return []

    def _is_consistent(self, req: SessionRequirement, day: str, slot_id: str, room_id: str, state: CSPState) -> bool:
        # H1: Faculty clash
        if (req.faculty_id, day, slot_id) in state.faculty_slots:
            return False

        # H2: Section clash
        if (req.section_id, day, slot_id) in state.section_slots:
            return False

        # H3: Room clash
        if (room_id, day, slot_id) in state.room_slots:
            return False

        # S1/H: Max consecutive non-lab classes per faculty
        if not req.is_lab:
            slot_info = self.slot_by_id.get(slot_id)
            if slot_info:
                consec_key = (req.faculty_id, day)
                consecutive = state.faculty_consecutive.get(consec_key, [])
                if consecutive:
                    consec_sorted = sorted(consecutive)
                    run = 1
                    for s_num in consec_sorted:
                        if abs(s_num - slot_info.slot_number) == 1:
                            run += 1
                    if run > self.max_consecutive:
                        return False

        return True

    def _apply_to_state(self, asgn: Assignment, state: CSPState):
        day = asgn.day or ""
        slot_id = asgn.time_slot_id or ""
        room_id = asgn.room_id or ""

        state.faculty_slots.add((asgn.faculty_id, day, slot_id))
        state.section_slots.add((asgn.section_id, day, slot_id))
        state.room_slots.add((room_id, day, slot_id))

        slot_info = self.slot_by_id.get(slot_id)
        if slot_info:
            state.faculty_consecutive.setdefault((asgn.faculty_id, day), []).append(slot_info.slot_number)

            if asgn.is_lab and asgn.lab_block_id and asgn.lab_slot_offset == 0:
                dur = getattr(asgn, "lab_duration", 2)
                state.lab_block_placements[asgn.lab_block_id] = (day, slot_id, room_id, slot_info.slot_number, dur)
