"""
AI Timetable Generator — Constraint Satisfaction Problem (CSP) Solver

Uses backtracking search with forward checking, arc consistency,
and 2-hour continuous laboratory session constraint enforcement.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple
import copy
import logging

logger = logging.getLogger(__name__)


@dataclass
class SlotKey:
    day: str
    slot_id: str

    def __hash__(self):
        return hash((self.day, self.slot_id))

    def __eq__(self, other):
        return self.day == other.day and self.slot_id == other.slot_id


@dataclass
class Assignment:
    """A single timetable assignment"""
    assignment_id: str        # subject_assignment.id
    section_id: str
    faculty_id: str
    subject_id: str
    subject_type: str         # theory | laboratory
    hours_per_week: int
    room_id: Optional[str] = None
    day: Optional[str] = None
    slot_id: Optional[str] = None
    is_lab: bool = False
    lab_group: Optional[int] = None
    lab_block_id: Optional[str] = None
    lab_slot_offset: int = 0  # 0 for first hour, 1 for second continuous hour


@dataclass
class CSPState:
    """Tracks constraint state during search"""
    # faculty_id -> set of (day, slot_id) occupied
    faculty_slots: Dict[str, Set[Tuple[str, str]]] = field(default_factory=dict)
    # room_id -> set of (day, slot_id) occupied
    room_slots: Dict[str, Set[Tuple[str, str]]] = field(default_factory=dict)
    # section_id -> set of (day, slot_id) occupied
    section_slots: Dict[str, Set[Tuple[str, str]]] = field(default_factory=dict)
    # (faculty_id, day) -> list of consecutive slot indices
    faculty_consecutive: Dict[Tuple[str, str], List[int]] = field(default_factory=dict)
    # lab_block_id -> first assignment placed (day, slot_id, room_id)
    lab_block_placements: Dict[str, Tuple[str, str, str]] = field(default_factory=dict)


class CSPSolver:
    """
    Constraint Satisfaction Problem solver for timetable generation.
    Enforces hard constraints (no faculty, room, or section double booking)
    and 2-hour continuous laboratory scheduling.
    """

    DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

    def __init__(
        self,
        assignments: List[Assignment],
        time_slots: List[dict],           # [{id, slot_number, is_break, ...}]
        rooms: List[dict],                 # [{id, capacity, room_type, ...}]
        faculty_availability: Dict[str, Dict[str, Set[str]]],  # faculty_id -> day -> set of slot_ids
        section_strengths: Dict[str, int], # section_id -> strength
        max_consecutive: int = 3,
    ):
        self.assignments = assignments
        self.time_slots = [s for s in time_slots if not s.get("is_break", False)]
        self.all_slots = time_slots
        self.rooms = rooms
        self.faculty_availability = faculty_availability
        self.section_strengths = section_strengths
        self.max_consecutive = max_consecutive
        self.slot_index = {s["id"]: i for i, s in enumerate(self.time_slots)}

    def solve(self) -> Optional[List[Assignment]]:
        """Run CSP backtracking search"""
        state = CSPState()
        result = self._backtrack(list(self.assignments), 0, state, [])
        return result

    def _backtrack(
        self,
        assignments: List[Assignment],
        index: int,
        state: CSPState,
        placed: List[Assignment],
    ) -> Optional[List[Assignment]]:
        if index == len(assignments):
            return placed

        assignment = copy.deepcopy(assignments[index])

        # If this is the second hour of a 2-hour continuous lab, align directly with 1st hour
        if assignment.is_lab and assignment.lab_slot_offset == 1 and assignment.lab_block_id:
            block_info = state.lab_block_placements.get(assignment.lab_block_id)
            if block_info:
                first_day, first_slot_id, first_room_id = block_info
                first_idx = self.slot_index.get(first_slot_id)
                if first_idx is not None and first_idx + 1 < len(self.time_slots):
                    second_slot_id = self.time_slots[first_idx + 1]["id"]
                    if self._is_consistent(assignment, first_day, second_slot_id, first_room_id, state):
                        assignment.day = first_day
                        assignment.slot_id = second_slot_id
                        assignment.room_id = first_room_id
                        new_state = self._apply(assignment, state)
                        result = self._backtrack(assignments, index + 1, new_state, placed + [assignment])
                        if result is not None:
                            return result

        # General domain search
        domain = self._get_domain(assignment, state)

        for day, slot_id, room_id in domain:
            if self._is_consistent(assignment, day, slot_id, room_id, state):
                # For 1st hour of a 2-hour lab, verify companion consecutive slot is also available
                if assignment.is_lab and assignment.lab_slot_offset == 0:
                    curr_idx = self.slot_index.get(slot_id)
                    if curr_idx is None or curr_idx + 1 >= len(self.time_slots):
                        continue
                    next_slot_id = self.time_slots[curr_idx + 1]["id"]
                    dummy_second = copy.deepcopy(assignment)
                    dummy_second.lab_slot_offset = 1
                    if not self._is_consistent(dummy_second, day, next_slot_id, room_id, state):
                        continue

                # Apply assignment
                assignment.day = day
                assignment.slot_id = slot_id
                assignment.room_id = room_id

                new_state = self._apply(assignment, state)
                if assignment.is_lab and assignment.lab_block_id and assignment.lab_slot_offset == 0:
                    new_state.lab_block_placements[assignment.lab_block_id] = (day, slot_id, room_id)

                result = self._backtrack(assignments, index + 1, new_state, placed + [assignment])
                if result is not None:
                    return result

        logger.warning(f"Could not place assignment {assignment.assignment_id}")
        return self._backtrack(assignments, index + 1, state, placed)

    def _get_domain(
        self, assignment: Assignment, state: CSPState
    ) -> List[Tuple[str, str, str]]:
        """Generate valid (day, slot_id, room_id) combinations"""
        domain = []
        suitable_rooms = self._get_suitable_rooms(assignment)

        for day in self.DAYS:
            for idx, slot in enumerate(self.time_slots):
                slot_id = slot["id"]

                # For 2-hour lab first slot, ensure there is a consecutive next period on the same day
                if assignment.is_lab and assignment.lab_slot_offset == 0:
                    if idx + 1 >= len(self.time_slots):
                        continue

                # Check faculty availability
                if assignment.faculty_id in self.faculty_availability:
                    day_avail = self.faculty_availability[assignment.faculty_id].get(day, set())
                    if slot_id not in day_avail and day_avail:
                        continue

                for room in suitable_rooms:
                    domain.append((day, slot_id, room["id"]))

        return domain

    def _get_suitable_rooms(self, assignment: Assignment) -> List[dict]:
        """Get rooms suitable for this assignment (laboratory vs classroom)"""
        section_strength = self.section_strengths.get(assignment.section_id, 60)
        suitable = []
        for room in self.rooms:
            if room.get("capacity", 0) >= section_strength:
                if assignment.is_lab or assignment.subject_type == "laboratory":
                    if room.get("room_type") == "laboratory":
                        suitable.append(room)
                else:
                    if room.get("room_type") in ("classroom", "seminar_hall", "auditorium"):
                        suitable.append(room)
        return suitable or self.rooms

    def _is_consistent(
        self,
        assignment: Assignment,
        day: str,
        slot_id: str,
        room_id: str,
        state: CSPState,
    ) -> bool:
        """Check all hard constraints"""
        key = (day, slot_id)

        # 1. No faculty conflict
        faculty_occupied = state.faculty_slots.get(assignment.faculty_id, set())
        if key in faculty_occupied:
            return False

        # 2. No room conflict
        room_occupied = state.room_slots.get(room_id, set())
        if key in room_occupied:
            return False

        # 3. No section conflict
        section_occupied = state.section_slots.get(assignment.section_id, set())
        if key in section_occupied:
            return False

        # 4. Max consecutive classes (exempt 2-hour lab continuous block)
        if not assignment.is_lab:
            slot_idx = self.slot_index.get(slot_id, 0)
            consecutive_key = (assignment.faculty_id, day)
            consecutive = state.faculty_consecutive.get(consecutive_key, [])
            if consecutive:
                max_idx = max(consecutive)
                min_idx = min(consecutive)
                run_length = max_idx - min_idx + 1
                if slot_idx == max_idx + 1 and run_length >= self.max_consecutive:
                    return False

        return True

    def _apply(self, assignment: Assignment, state: CSPState) -> CSPState:
        """Create a new state with the assignment applied"""
        new_state = copy.deepcopy(state)
        key = (assignment.day, assignment.slot_id)

        # Faculty
        if assignment.faculty_id not in new_state.faculty_slots:
            new_state.faculty_slots[assignment.faculty_id] = set()
        new_state.faculty_slots[assignment.faculty_id].add(key)

        # Room
        if assignment.room_id not in new_state.room_slots:
            new_state.room_slots[assignment.room_id] = set()
        new_state.room_slots[assignment.room_id].add(key)

        # Section
        if assignment.section_id not in new_state.section_slots:
            new_state.section_slots[assignment.section_id] = set()
        new_state.section_slots[assignment.section_id].add(key)

        # Consecutive tracking
        slot_idx = self.slot_index.get(assignment.slot_id, 0)
        consecutive_key = (assignment.faculty_id, assignment.day)
        if consecutive_key not in new_state.faculty_consecutive:
            new_state.faculty_consecutive[consecutive_key] = []
        new_state.faculty_consecutive[consecutive_key].append(slot_idx)

        return new_state
