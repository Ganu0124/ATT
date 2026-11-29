"""
Advanced Room Allocation and Suitability Engine
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus
Phase 4: Multi-Criteria Suitability Scoring, Equipment Gates, and Tier Segregation
"""
from typing import Dict, List, Optional, Set, Tuple
from .models import (
    RoomInfo, SectionInfo, SubjectInfo, RoomSuitabilityScore, RoomTier
)


class RoomAllocator:
    """Intelligently matches and ranks rooms using a multi-criteria suitability engine."""

    def __init__(self, rooms: Dict[str, RoomInfo]):
        self.rooms = rooms
        self.active_rooms = {rid: r for rid, r in rooms.items() if r.is_active}
        self.labs = [r for r in self.active_rooms.values() if r.room_type == "laboratory"]
        self.classrooms = [r for r in self.active_rooms.values() if r.room_type in ("classroom", "seminar_hall", "auditorium")]
        # Floor groupings
        self.rooms_by_floor: Dict[int, List[RoomInfo]] = {}
        for r in self.active_rooms.values():
            self.rooms_by_floor.setdefault(r.floor, []).append(r)

    def score_room(
        self,
        room: RoomInfo,
        subject: Optional[SubjectInfo] = None,
        section: Optional[SectionInfo] = None,
        is_lab: bool = False,
        preferred_floor: Optional[int] = None,
        filter_tier: Optional[RoomTier] = None,
    ) -> RoomSuitabilityScore:
        """Alias for evaluate_room_suitability."""
        return self.evaluate_room_suitability(
            room=room,
            section=section,
            subject=subject,
            is_lab=is_lab,
            preferred_floor=preferred_floor,
            filter_tier=filter_tier,
        )

    def evaluate_room_suitability(
        self,
        room: RoomInfo,
        section: Optional[SectionInfo],
        subject: Optional[SubjectInfo],
        is_lab: bool = False,
        preferred_floor: Optional[int] = None,
        filter_tier: Optional[RoomTier] = None,
    ) -> RoomSuitabilityScore:
        """
        Computes structured multi-criteria suitability score (0-100) with strict gating.
        Components:
        - Capacity suitability (30 pts)
        - Equipment suitability (25 pts) - Strict Gate: missing required facility = disqualified
        - Department preference & shared room status (20 pts)
        - Floor / Building continuity (15 pts)
        - Room utilization / headroom efficiency (10 pts)
        """
        if not room.is_active:
            return RoomSuitabilityScore(
                room_id=room.id,
                room_code=room.code,
                total_score=-1.0,
                is_eligible=False,
                disqualification_reason="Room is inactive or under maintenance",
            )

        # Tier filter
        if filter_tier is not None and getattr(room, "tier", RoomTier.VERIFIED) != filter_tier:
            return RoomSuitabilityScore(
                room_id=room.id,
                room_code=room.code,
                total_score=-1.0,
                is_eligible=False,
                disqualification_reason=f"Room tier '{getattr(room, 'tier', 'VERIFIED')}' does not match required tier '{filter_tier.value}'",
            )

        # Room type compatibility check
        is_subject_lab = is_lab or (subject is not None and subject.subject_type == "laboratory")
        if is_subject_lab and room.room_type != "laboratory":
            return RoomSuitabilityScore(
                room_id=room.id,
                room_code=room.code,
                total_score=-1.0,
                is_eligible=False,
                disqualification_reason=f"Laboratory session cannot be held in {room.room_type}",
            )
        if not is_subject_lab and room.room_type == "laboratory":
            return RoomSuitabilityScore(
                room_id=room.id,
                room_code=room.code,
                total_score=-1.0,
                is_eligible=False,
                disqualification_reason="Theory session cannot be scheduled in a laboratory",
            )

        required_strength = section.strength if section else 60

        # Hard Gate: Capacity must be sufficient
        if room.capacity < required_strength:
            return RoomSuitabilityScore(
                room_id=room.id,
                room_code=room.code,
                total_score=-1.0,
                is_eligible=False,
                capacity_score=0.0,
                disqualification_reason=f"Capacity ({room.capacity}) < Section strength ({required_strength})",
            )

        # Hard Gate: Required specialized equipment must be present
        if subject and subject.required_facility:
            req_fac = subject.required_facility.lower()
            room_facs = [f.lower() for f in room.facilities]
            if req_fac not in room_facs and room.room_type != "laboratory":
                return RoomSuitabilityScore(
                    room_id=room.id,
                    room_code=room.code,
                    total_score=-1.0,
                    is_eligible=False,
                    disqualification_reason=f"Missing mandatory required facility: {subject.required_facility}",
                )

        # 1. Capacity Suitability (max 30 pts)
        wasted_seats = room.capacity - required_strength
        if 5 <= wasted_seats <= 15:
            cap_score = 30.0  # Ideal headroom
        elif wasted_seats < 5:
            cap_score = 25.0  # Tight fit
        else:
            # Penalize vast over-allocation (e.g. 30 students in 120-seat hall)
            cap_score = max(5.0, 30.0 - (wasted_seats - 15) * 0.5)

        # 2. Equipment Suitability (max 25 pts)
        eq_score = 15.0
        if subject and subject.required_facility:
            if subject.required_facility.lower() in [f.lower() for f in room.facilities]:
                eq_score = 25.0
        elif room.facilities:
            eq_score += min(10.0, len(room.facilities) * 3.0)

        # 3. Department Preference & Shared Status (max 20 pts)
        dept_score = 10.0
        if section and room.department_id:
            if room.department_id == section.department_id:
                dept_score = 20.0
            elif getattr(room, "is_shared", True):
                dept_score = 12.0  # Shared room across departments
            else:
                dept_score = 5.0   # Foreign department room
        else:
            dept_score = 15.0  # Central/shared pool

        # 4. Floor / Building Preference (max 15 pts)
        floor_score = 5.0
        if preferred_floor is not None:
            floor_diff = abs(room.floor - preferred_floor)
            floor_score = max(0.0, 15.0 - floor_diff * 5.0)

        # 5. Room Utilization Headroom (max 10 pts)
        util_score = 10.0 if wasted_seats <= 25 else 5.0

        total = cap_score + eq_score + dept_score + floor_score + util_score

        return RoomSuitabilityScore(
            room_id=room.id,
            room_code=room.code,
            total_score=total,
            is_eligible=True,
            capacity_score=cap_score,
            equipment_score=eq_score,
            department_score=dept_score,
            floor_score=floor_score,
            utilization_score=util_score,
        )

    def get_suitable_rooms(
        self,
        section: Optional[SectionInfo],
        subject: Optional[SubjectInfo],
        is_lab: bool = False,
        preferred_floor: Optional[int] = None,
        filter_tier: Optional[RoomTier] = None,
    ) -> List[RoomInfo]:
        """Returns sorted list of eligible candidate rooms ranked by suitability score."""
        pool = self.labs if is_lab or (subject and subject.subject_type == "laboratory") else self.classrooms
        scored: List[Tuple[float, RoomInfo]] = []

        for r in pool:
            suitability = self.evaluate_room_suitability(
                room=r,
                section=section,
                subject=subject,
                is_lab=is_lab,
                preferred_floor=preferred_floor,
                filter_tier=filter_tier,
            )
            if suitability.is_eligible:
                scored.append((suitability.total_score, r))

        if not scored:
            # Fallback to capacity-sorted active rooms of appropriate type
            fallback = [r for r in pool if r.is_active]
            return sorted(fallback, key=lambda r: r.capacity, reverse=True)

        scored.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored]

    def assign_home_rooms(self, sections: Dict[str, SectionInfo]) -> Dict[str, str]:
        """
        Assigns dedicated home classrooms to sections to avoid room-hopping.
        Returns map: section_id -> room_id
        """
        home_map: Dict[str, str] = {}
        assigned_rooms: Set[str] = set()

        for sec_id, section in sections.items():
            candidates = self.get_suitable_rooms(section, None, is_lab=False)
            unassigned = [r for r in candidates if r.id not in assigned_rooms]
            chosen = unassigned[0] if unassigned else (candidates[0] if candidates else None)
            if chosen:
                home_map[sec_id] = chosen.id
                assigned_rooms.add(chosen.id)
                section.home_room_id = chosen.id

        return home_map
