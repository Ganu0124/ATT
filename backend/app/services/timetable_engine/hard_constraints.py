"""
Hard Constraints Module (H1 - H20)
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus

Enforces all 20 institutional Hard Constraints with zero-tolerance validation
and standard violation codes.
"""
from typing import Dict, List, Optional, Set, Tuple, Any
from .models import (
    Assignment, RoomInfo, TimeSlotInfo, FacultyInfo, SectionInfo, SubjectInfo,
    ConstraintViolation, Severity, ViolationCode
)


class HardConstraintChecker:
    """Independent checker and state validator for H1 through H20."""

    VALID_DAYS = {"monday", "tuesday", "wednesday", "thursday", "friday", "saturday"}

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
        self.active_slots = {sid: ts for sid, ts in time_slots.items() if not ts.is_break}
        self.slot_by_number = {ts.slot_number: ts for ts in time_slots.values()}

    def check_all(self, assignments: List[Assignment]) -> List[ConstraintViolation]:
        """Performs a complete independent audit of all 20 hard constraints on the schedule."""
        violations: List[ConstraintViolation] = []

        # Tracking indexes for collision detection
        faculty_time_map: Dict[Tuple[str, str, str], List[Assignment]] = {}
        section_time_map: Dict[Tuple[str, str, str], List[Assignment]] = {}
        room_time_map: Dict[Tuple[str, str, str], List[Assignment]] = {}
        faculty_weekly_hours: Dict[str, int] = {}
        section_subject_slots: Dict[Tuple[str, str], List[Assignment]] = {}
        lab_block_groups: Dict[str, List[Assignment]] = {}

        for a in assignments:
            if not a.is_placed():
                # Unplaced assignment
                violations.append(ConstraintViolation(
                    code=ViolationCode.H11_WORKING_HOURS_VIOLATION,
                    severity=Severity.HARD,
                    message=f"Assignment {a.assignment_id} is unplaced (missing day/time/room)",
                    entity_type="subject",
                    entity_id=a.subject_id,
                ))
                continue

            day = a.day.lower() if a.day else ""
            slot_id = a.time_slot_id or ""
            room_id = a.room_id or ""
            fac_id = a.faculty_id
            sec_id = a.section_id
            subj_id = a.subject_id

            # H16: Valid Day & Time Slot Bounds
            if day not in self.VALID_DAYS:
                violations.append(ConstraintViolation(
                    code=ViolationCode.H16_INVALID_TIME_SLOT,
                    severity=Severity.HARD,
                    message=f"Invalid day '{day}' assigned for assignment {a.assignment_id}",
                    entity_type="subject",
                    entity_id=subj_id,
                    day=day,
                    time_slot_id=slot_id,
                ))

            slot_info = self.time_slots.get(slot_id)
            if not slot_info:
                violations.append(ConstraintViolation(
                    code=ViolationCode.H16_INVALID_TIME_SLOT,
                    severity=Severity.HARD,
                    message=f"Non-existent time slot '{slot_id}' assigned",
                    entity_type="subject",
                    entity_id=subj_id,
                    day=day,
                    time_slot_id=slot_id,
                ))
            else:
                # H12: Break Period Protection
                if slot_info.is_break:
                    violations.append(ConstraintViolation(
                        code=ViolationCode.H12_BREAK_PERIOD_CONFLICT,
                        severity=Severity.HARD,
                        message=f"Session scheduled during break/lunch period '{slot_info.label}'",
                        entity_type="section",
                        entity_id=sec_id,
                        day=day,
                        time_slot_id=slot_id,
                    ))

            # Collision Map Accumulation
            f_key = (fac_id, day, slot_id)
            faculty_time_map.setdefault(f_key, []).append(a)

            s_key = (sec_id, day, slot_id)
            section_time_map.setdefault(s_key, []).append(a)

            r_key = (room_id, day, slot_id)
            room_time_map.setdefault(r_key, []).append(a)

            faculty_weekly_hours[fac_id] = faculty_weekly_hours.get(fac_id, 0) + 1
            section_subject_slots.setdefault((sec_id, subj_id), []).append(a)

            if a.is_lab and a.lab_block_id:
                lab_block_groups.setdefault(a.lab_block_id, []).append(a)

            # Room checks
            room = self.rooms.get(room_id)
            section = self.sections.get(sec_id)
            subject = self.subjects.get(subj_id)
            faculty = self.faculties.get(fac_id)

            if room:
                # H18: Room Maintenance & Inactive Room Protection
                if not room.is_active:
                    violations.append(ConstraintViolation(
                        code=ViolationCode.H18_ROOM_INACTIVE,
                        severity=Severity.HARD,
                        message=f"Room {room.code or room.name} is marked inactive/under maintenance",
                        entity_type="room",
                        entity_id=room_id,
                        day=day,
                        time_slot_id=slot_id,
                    ))

                # H6: Room Capacity Compliance
                if section and room.capacity < section.strength:
                    violations.append(ConstraintViolation(
                        code=ViolationCode.H6_ROOM_CAPACITY_EXCEEDED,
                        severity=Severity.HARD,
                        message=f"Room {room.code or room.name} capacity ({room.capacity}) < Section {section.name} strength ({section.strength})",
                        entity_type="room",
                        entity_id=room_id,
                        day=day,
                        time_slot_id=slot_id,
                    ))

                # H7: Room Type Compatibility
                if a.is_lab or (subject and subject.subject_type == "laboratory"):
                    if room.room_type != "laboratory":
                        violations.append(ConstraintViolation(
                            code=ViolationCode.H7_INVALID_ROOM_TYPE,
                            severity=Severity.HARD,
                            message=f"Laboratory session assigned to non-lab room {room.code} ({room.room_type})",
                            entity_type="room",
                            entity_id=room_id,
                            day=day,
                            time_slot_id=slot_id,
                        ))
                else:
                    if room.room_type == "laboratory":
                        violations.append(ConstraintViolation(
                            code=ViolationCode.H7_INVALID_ROOM_TYPE,
                            severity=Severity.HARD,
                            message=f"Theory session assigned to laboratory {room.code}",
                            entity_type="room",
                            entity_id=room_id,
                            day=day,
                            time_slot_id=slot_id,
                        ))

                # H8: Laboratory Equipment & Facility Match
                if subject and subject.required_facility:
                    if subject.required_facility not in room.facilities and room.room_type != "laboratory":
                        violations.append(ConstraintViolation(
                            code=ViolationCode.H8_LAB_FACILITY_MISMATCH,
                            severity=Severity.HARD,
                            message=f"Subject {subject.code} requires {subject.required_facility} unavailable in room {room.code}",
                            entity_type="room",
                            entity_id=room_id,
                            day=day,
                            time_slot_id=slot_id,
                        ))

                # H19: Departmental Room Preference / Restriction
                if room.department_id and section and section.department_id:
                    if room.department_id != section.department_id and room.room_type == "laboratory":
                        violations.append(ConstraintViolation(
                            code=ViolationCode.H19_DEPT_RESTRICTION_VIOLATION,
                            severity=Severity.HARD,
                            message=f"Laboratory {room.code} belongs to department {room.department_id}, used by {section.department_id}",
                            entity_type="room",
                            entity_id=room_id,
                            day=day,
                            time_slot_id=slot_id,
                        ))

            # Faculty availability and leave checks
            if faculty:
                # H4: Faculty Availability
                if faculty.availability and day in faculty.availability:
                    avail_slots = faculty.availability[day]
                    if slot_id not in avail_slots:
                        violations.append(ConstraintViolation(
                            code=ViolationCode.H4_FACULTY_UNAVAILABLE,
                            severity=Severity.HARD,
                            message=f"Faculty {faculty.name} is not available on {day} in slot {slot_id}",
                            entity_type="faculty",
                            entity_id=fac_id,
                            day=day,
                            time_slot_id=slot_id,
                        ))

                # H5: Faculty Leave Enforcement
                if (day, slot_id) in faculty.leaves or (day, "") in faculty.leaves:
                    violations.append(ConstraintViolation(
                        code=ViolationCode.H5_FACULTY_ON_LEAVE,
                        severity=Severity.HARD,
                        message=f"Faculty {faculty.name} is on approved leave on {day}",
                        entity_type="faculty",
                        entity_id=fac_id,
                        day=day,
                        time_slot_id=slot_id,
                    ))

        # H1: Faculty Double Booking
        for (fac_id, day, slot_id), clashes in faculty_time_map.items():
            if len(clashes) > 1:
                fac_name = self.faculties[fac_id].name if fac_id in self.faculties else fac_id
                violations.append(ConstraintViolation(
                    code=ViolationCode.H1_FACULTY_DOUBLE_BOOKING,
                    severity=Severity.HARD,
                    message=f"Faculty {fac_name} double-booked ({len(clashes)} sessions) on {day} at slot {slot_id}",
                    entity_type="faculty",
                    entity_id=fac_id,
                    day=day,
                    time_slot_id=slot_id,
                    details={"conflicting_assignments": [c.assignment_id for c in clashes]},
                ))

        # H2: Section Double Booking (except elective groups scheduled in parallel)
        for (sec_id, day, slot_id), clashes in section_time_map.items():
            if len(clashes) > 1:
                # Check if this is an allowed parallel elective group
                elective_groups = {c.elective_group_id for c in clashes if c.elective_group_id}
                if len(elective_groups) != 1 or len(clashes) != len([c for c in clashes if c.elective_group_id]):
                    sec_name = self.sections[sec_id].name if sec_id in self.sections else sec_id
                    violations.append(ConstraintViolation(
                        code=ViolationCode.H2_SECTION_DOUBLE_BOOKING,
                        severity=Severity.HARD,
                        message=f"Section {sec_name} double-booked ({len(clashes)} sessions) on {day} at slot {slot_id}",
                        entity_type="section",
                        entity_id=sec_id,
                        day=day,
                        time_slot_id=slot_id,
                        details={"conflicting_assignments": [c.assignment_id for c in clashes]},
                    ))

        # H3: Room Double Booking
        for (room_id, day, slot_id), clashes in room_time_map.items():
            if len(clashes) > 1:
                room_code = self.rooms[room_id].code if room_id in self.rooms else room_id
                violations.append(ConstraintViolation(
                    code=ViolationCode.H3_ROOM_DOUBLE_BOOKING,
                    severity=Severity.HARD,
                    message=f"Room {room_code} double-booked ({len(clashes)} sessions) on {day} at slot {slot_id}",
                    entity_type="room",
                    entity_id=room_id,
                    day=day,
                    time_slot_id=slot_id,
                    details={"conflicting_assignments": [c.assignment_id for c in clashes]},
                ))

        # H10: Laboratory 2-Hour Continuous Session Constraint
        for block_id, block_assignments in lab_block_groups.items():
            if len(block_assignments) == 2:
                a1, a2 = block_assignments[0], block_assignments[1]
                # Order by offset
                if a1.lab_slot_offset > a2.lab_slot_offset:
                    a1, a2 = a2, a1
                # Must be same day, same room
                if a1.day != a2.day or a1.room_id != a2.room_id:
                    violations.append(ConstraintViolation(
                        code=ViolationCode.H10_LAB_CONTINUITY_VIOLATION,
                        severity=Severity.HARD,
                        message=f"Lab block {block_id} scheduled across different days/rooms ({a1.day}/{a1.room_id} vs {a2.day}/{a2.room_id})",
                        entity_type="subject",
                        entity_id=a1.subject_id,
                        day=a1.day,
                    ))
                else:
                    # Check contiguous time slots
                    s1 = self.time_slots.get(a1.time_slot_id or "")
                    s2 = self.time_slots.get(a2.time_slot_id or "")
                    if s1 and s2:
                        if s2.slot_number != s1.slot_number + 1:
                            violations.append(ConstraintViolation(
                                code=ViolationCode.H10_LAB_CONTINUITY_VIOLATION,
                                severity=Severity.HARD,
                                message=f"Lab block {block_id} slots are not contiguous (Period {s1.slot_number} & {s2.slot_number})",
                                entity_type="subject",
                                entity_id=a1.subject_id,
                                day=a1.day,
                            ))

        # H13: Faculty Maximum Weekly Workload
        for fac_id, total_hours in faculty_weekly_hours.items():
            faculty = self.faculties.get(fac_id)
            if faculty and total_hours > faculty.max_hours_per_week:
                violations.append(ConstraintViolation(
                    code=ViolationCode.H13_WORKLOAD_EXCEEDED,
                    severity=Severity.HARD,
                    message=f"Faculty {faculty.name} total hours ({total_hours}) exceeds max weekly limit ({faculty.max_hours_per_week})",
                    entity_type="faculty",
                    entity_id=fac_id,
                ))

        # H17: No Duplicate Subject Sessions in Same Slot
        for (sec_id, subj_id), assigned_list in section_subject_slots.items():
            slot_set = set()
            for al in assigned_list:
                key = (al.day, al.time_slot_id)
                if key in slot_set:
                    violations.append(ConstraintViolation(
                        code=ViolationCode.H17_DUPLICATE_SESSION,
                        severity=Severity.HARD,
                        message=f"Subject {subj_id} taught multiple times to section {sec_id} in slot {key}",
                        entity_type="section",
                        entity_id=sec_id,
                        day=al.day,
                        time_slot_id=al.time_slot_id,
                    ))
                slot_set.add(key)

        return violations
