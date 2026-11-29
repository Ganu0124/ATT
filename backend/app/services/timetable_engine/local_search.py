"""
Local Search Optimization Engine
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus
Phase 4: Swap, Relocation, and Room Reassignment Neighborhood Search
"""
import copy
import random
import logging
from typing import Dict, List, Optional, Set, Tuple

from .models import (
    Assignment, RoomInfo, TimeSlotInfo, FacultyInfo, SectionInfo, SubjectInfo
)
from .hard_constraints import HardConstraintChecker
from .soft_constraints import SoftConstraintEvaluator
from .room_allocator import RoomAllocator

logger = logging.getLogger(__name__)


class LocalSearchOptimizer:
    """Explores local neighborhood moves (swaps, relocations, room refinements) to optimize soft fitness."""

    DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

    def __init__(
        self,
        rooms: Dict[str, RoomInfo],
        time_slots: Dict[str, TimeSlotInfo],
        faculties: Dict[str, FacultyInfo],
        sections: Dict[str, SectionInfo],
        subjects: Dict[str, SubjectInfo],
        soft_weights: Optional[Dict[str, float]] = None,
        max_iterations: int = 50,
    ):
        self.rooms = rooms
        self.time_slots = time_slots
        self.faculties = faculties
        self.sections = sections
        self.subjects = subjects
        self.max_iterations = max_iterations

        self.hard_checker = HardConstraintChecker(rooms, time_slots, faculties, sections, subjects)
        self.soft_evaluator = SoftConstraintEvaluator(rooms, time_slots, faculties, sections, subjects, soft_weights)
        self.room_allocator = RoomAllocator(rooms)

        self.active_slots = [ts for ts in time_slots.values() if not ts.is_break]
        self.active_slots.sort(key=lambda s: s.slot_number)

    def optimize(
        self,
        assignments: List[Assignment],
        random_seed: Optional[int] = None,
        max_iterations: Optional[int] = None,
    ) -> Tuple[List[Assignment], float, int]:
        """
        Runs hill-climbing neighborhood local search.
        Accepts moves if:
        1. Hard violations == 0.
        2. Soft fitness improves (or delta >= 0 with slight exploration).
        Returns:
            (optimized_assignments, final_fitness, moves_accepted)
        """
        if random_seed is not None:
            random.seed(random_seed)

        current = copy.deepcopy(assignments)
        current_hard = len(self.hard_checker.check_all(current))
        current_score, _, _ = self.soft_evaluator.evaluate(current)

        moves_accepted = 0
        iters = max_iterations if max_iterations is not None else self.max_iterations

        # Local search operators: Room Polish, Slot Swap, Single Slot Relocation
        for it in range(iters):
            improved = False
            # Choose move operator
            op = random.choice(["room_polish", "slot_swap", "slot_relocate"])

            candidate = copy.deepcopy(current)

            if op == "room_polish":
                # Operator 1: Re-evaluate room allocation to favor home room or better capacity fit
                theory_genes = [g for g in candidate if not g.is_lab and not g.is_locked and g.is_placed()]
                if theory_genes:
                    gene = random.choice(theory_genes)
                    sec = self.sections.get(gene.section_id)
                    subj = self.subjects.get(gene.subject_id)
                    suitable = self.room_allocator.get_suitable_rooms(sec, subj, is_lab=False)
                    if suitable:
                        new_room = suitable[0]
                        if new_room.id != gene.room_id:
                            gene.room_id = new_room.id
                            gene.room_code = new_room.code
                            gene.room_name = new_room.name

            elif op == "slot_swap":
                # Operator 2: Swap slots between two theory classes of the same section to reduce gaps
                sections_list = list(self.sections.keys())
                sec_id = random.choice(sections_list)
                sec_genes = [g for g in candidate if g.section_id == sec_id and not g.is_lab and not g.is_locked and g.is_placed()]
                if len(sec_genes) >= 2:
                    g1, g2 = random.sample(sec_genes, 2)
                    # Swap days & slots
                    g1.day, g2.day = g2.day, g1.day
                    g1.time_slot_id, g2.time_slot_id = g2.time_slot_id, g1.time_slot_id

            elif op == "slot_relocate":
                # Operator 3: Relocate an isolated theory lecture to a preferred morning slot
                theory_genes = [g for g in candidate if not g.is_lab and not g.is_locked and g.is_placed()]
                if theory_genes:
                    gene = random.choice(theory_genes)
                    gene.day = random.choice(self.DAYS)
                    gene.time_slot_id = random.choice(self.active_slots).id

            # Evaluate candidate
            candidate_hard = len(self.hard_checker.check_all(candidate))
            if candidate_hard == 0:
                candidate_score, _, _ = self.soft_evaluator.evaluate(candidate)
                if candidate_score > current_score:
                    current = candidate
                    current_score = candidate_score
                    moves_accepted += 1
                    improved = True

        return current, current_score, moves_accepted
