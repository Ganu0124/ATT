"""
Input Data Loader for Timetable Generation Engine
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus

Supports loading from:
1. Supabase PostgREST async client (production)
2. Local CSV sample datasets (development & testing)
3. In-memory dictionary / mock structures (unit testing)
"""
import csv
import os
import logging
from typing import Dict, List, Optional, Set, Tuple, Any
from .models import (
    SubjectInfo, FacultyInfo, RoomInfo, SectionInfo, TimeSlotInfo,
    SessionRequirement, GenerationConfig
)

logger = logging.getLogger(__name__)


class InputDataLoader:
    """Loads and standardizes timetable domain data from heterogeneous sources."""

    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = data_dir or os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "supabase_sample_data")
        )

    def load_from_csv(
        self,
        academic_year: str = "2026-27",
        semester: Optional[int] = None,
        department_id: Optional[str] = None,
        section_ids: Optional[List[str]] = None,
    ) -> Tuple[
        List[SessionRequirement],
        Dict[str, RoomInfo],
        Dict[str, TimeSlotInfo],
        Dict[str, FacultyInfo],
        Dict[str, SectionInfo],
        Dict[str, SubjectInfo],
    ]:
        """Loads and normalizes all domain entities directly from local CSV files."""
        # 1. Subjects
        subjects: Dict[str, SubjectInfo] = {}
        subj_file = os.path.join(self.data_dir, "subjects.csv")
        if os.path.exists(subj_file):
            with open(subj_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    sid = row["id"]
                    hours = int(row.get("hours_per_week") or row.get("credits") or 3)
                    stype = row.get("subject_type", "theory").lower()
                    code = row.get("code", "")
                    # Identify difficult core subjects by code/keywords
                    is_diff = any(k in row.get("name", "").lower() for k in ["math", "algorithm", "operating system", "data structure", "compiler"])
                    req_fac = "computer_lab" if "lab" in stype or "lab" in row.get("name", "").lower() else None
                    subjects[sid] = SubjectInfo(
                        id=sid,
                        code=code,
                        name=row.get("name", ""),
                        department_id=row.get("department_id", ""),
                        subject_type=stype,
                        hours_per_week=hours,
                        credits=int(row.get("credits", 3)),
                        is_core=stype == "theory",
                        is_difficult=is_diff,
                        required_facility=req_fac,
                    )

        # 2. Rooms
        rooms: Dict[str, RoomInfo] = {}
        room_file = os.path.join(self.data_dir, "rooms.csv")
        if os.path.exists(room_file):
            with open(room_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    rid = row["id"]
                    is_act = str(row.get("is_active", "true")).lower() in ("true", "1", "t")
                    floor_val = int(row.get("floor", 1)) if row.get("floor") and row.get("floor").isdigit() else 1
                    rtype = row.get("room_type", "classroom").lower()
                    facils = []
                    if rtype == "laboratory":
                        facils.append("computers")
                    rooms[rid] = RoomInfo(
                        id=rid,
                        code=row.get("code", ""),
                        name=row.get("name", ""),
                        room_type=rtype,
                        capacity=int(row.get("capacity", 60)),
                        floor=floor_val,
                        building=row.get("building", "Block 1"),
                        department_id=row.get("department_id"),
                        is_active=is_act,
                        facilities=facils,
                    )

        # 3. Time Slots
        time_slots: Dict[str, TimeSlotInfo] = {}
        slot_file = os.path.join(self.data_dir, "time_slots.csv")
        if os.path.exists(slot_file):
            with open(slot_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    tsid = row["id"]
                    is_brk = str(row.get("is_break", "false")).lower() in ("true", "1", "t")
                    time_slots[tsid] = TimeSlotInfo(
                        id=tsid,
                        slot_number=int(row.get("slot_number", 1)),
                        label=row.get("label", f"Period {row.get('slot_number')}"),
                        start_time=row.get("start_time", "09:00"),
                        end_time=row.get("end_time", "10:00"),
                        is_break=is_brk,
                    )

        # 4. Sections
        sections: Dict[str, SectionInfo] = {}
        sec_file = os.path.join(self.data_dir, "sections.csv")
        if os.path.exists(sec_file):
            with open(sec_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    sec_id = row["id"]
                    sec_sem = int(row.get("semester", 1)) if row.get("semester") and row.get("semester").isdigit() else 1
                    sections[sec_id] = SectionInfo(
                        id=sec_id,
                        name=row.get("name", ""),
                        department_id=row.get("department_id", ""),
                        program_id=row.get("program_id"),
                        semester=sec_sem,
                        academic_year=academic_year,
                        strength=int(row.get("strength", 60)),
                    )

        # 5. Faculty & Availability & Leaves
        faculties: Dict[str, FacultyInfo] = {}
        prof_file = os.path.join(self.data_dir, "profiles.csv")
        if os.path.exists(prof_file):
            with open(prof_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get("role") == "faculty":
                        fid = row["id"]
                        faculties[fid] = FacultyInfo(
                            id=fid,
                            name=row.get("name", "Faculty Member"),
                            department_id=row.get("department_id", ""),
                            email=row.get("email"),
                            max_hours_per_week=18,
                            availability={},
                            leaves=set(),
                        )

        # Load faculty details for max hours
        fac_det_file = os.path.join(self.data_dir, "faculty_details.csv")
        if os.path.exists(fac_det_file):
            with open(fac_det_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    pid = row.get("profile_id")
                    if pid in faculties:
                        max_h = row.get("max_hours_per_week")
                        if max_h and max_h.isdigit():
                            faculties[pid].max_hours_per_week = int(max_h)

        # Load availability
        avail_file = os.path.join(self.data_dir, "faculty_availability.csv")
        if os.path.exists(avail_file):
            with open(avail_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    fid = row.get("faculty_id")
                    if fid in faculties:
                        day = row.get("day", "").lower()
                        slot_id = row.get("time_slot_id")
                        is_avail = str(row.get("is_available", "true")).lower() in ("true", "1", "t")
                        if day not in faculties[fid].availability:
                            faculties[fid].availability[day] = set()
                        if is_avail and slot_id:
                            faculties[fid].availability[day].add(slot_id)

        # Load leaves
        leave_file = os.path.join(self.data_dir, "faculty_leaves.csv")
        if os.path.exists(leave_file):
            with open(leave_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    fid = row.get("faculty_id")
                    status = row.get("status", "approved").lower()
                    if fid in faculties and status in ("approved", "confirmed"):
                        day = row.get("day", "").lower()
                        slot_id = row.get("time_slot_id", "")
                        if day:
                            faculties[fid].leaves.add((day, slot_id))

        # 6. Subject Assignments -> SessionRequirements
        session_requirements: List[SessionRequirement] = []
        assign_file = os.path.join(self.data_dir, "subject_assignments.csv")
        if os.path.exists(assign_file):
            with open(assign_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    sa_id = row["id"]
                    sec_id = row.get("section_id", "")
                    sub_id = row.get("subject_id", "")
                    fac_id = row.get("faculty_id", "")
                    is_active = str(row.get("is_active", "true")).lower() in ("true", "1", "t")

                    if not is_active:
                        continue

                    # Filter checks
                    if department_id and subjects.get(sub_id) and subjects[sub_id].department_id != department_id:
                        continue
                    if section_ids and sec_id not in section_ids:
                        continue
                    if semester and sections.get(sec_id) and sections[sec_id].semester != semester:
                        continue

                    subj = subjects.get(sub_id)
                    hours = subj.hours_per_week if subj else 3
                    stype = subj.subject_type if subj else "theory"
                    is_lab = (stype == "laboratory")

                    if is_lab:
                        # Group into 2-hour continuous blocks
                        num_blocks = max(1, hours // 2)
                        for b_idx in range(num_blocks):
                            block_id = f"lab_{sa_id}_{b_idx}"
                            session_requirements.append(SessionRequirement(
                                session_id=f"{sa_id}_lab_{b_idx}_0",
                                assignment_id=sa_id,
                                section_id=sec_id,
                                faculty_id=fac_id,
                                subject_id=sub_id,
                                subject_type=stype,
                                hours_per_week=hours,
                                is_lab=True,
                                lab_block_id=block_id,
                                lab_slot_offset=0,
                            ))
                            session_requirements.append(SessionRequirement(
                                session_id=f"{sa_id}_lab_{b_idx}_1",
                                assignment_id=sa_id,
                                section_id=sec_id,
                                faculty_id=fac_id,
                                subject_id=sub_id,
                                subject_type=stype,
                                hours_per_week=hours,
                                is_lab=True,
                                lab_block_id=block_id,
                                lab_slot_offset=1,
                            ))
                        # Any odd remaining hour
                        if hours % 2 != 0:
                            session_requirements.append(SessionRequirement(
                                session_id=f"{sa_id}_lab_rem",
                                assignment_id=sa_id,
                                section_id=sec_id,
                                faculty_id=fac_id,
                                subject_id=sub_id,
                                subject_type=stype,
                                hours_per_week=hours,
                                is_lab=True,
                                lab_block_id=f"lab_{sa_id}_rem",
                                lab_slot_offset=0,
                            ))
                    else:
                        for h in range(hours):
                            session_requirements.append(SessionRequirement(
                                session_id=f"{sa_id}_th_{h}",
                                assignment_id=sa_id,
                                section_id=sec_id,
                                faculty_id=fac_id,
                                subject_id=sub_id,
                                subject_type=stype,
                                hours_per_week=hours,
                                is_lab=False,
                            ))

        return session_requirements, rooms, time_slots, faculties, sections, subjects

    async def load_from_supabase_rest(
        self,
        db: Any,
        academic_year: str = "2026-27",
        semester: Optional[int] = None,
        department_id: Optional[str] = None,
        section_ids: Optional[List[str]] = None,
    ) -> Tuple[
        List[SessionRequirement],
        Dict[str, RoomInfo],
        Dict[str, TimeSlotInfo],
        Dict[str, FacultyInfo],
        Dict[str, SectionInfo],
        Dict[str, SubjectInfo],
    ]:
        """Loads domain entities dynamically using Supabase REST client."""
        # 1. Subjects
        sub_records = await db.select("subjects", select="*")
        subjects: Dict[str, SubjectInfo] = {}
        for s in (sub_records or []):
            sid = s["id"]
            stype = s.get("subject_type", "theory").lower()
            hours = int(s.get("hours_per_week") or s.get("credits") or 3)
            subjects[sid] = SubjectInfo(
                id=sid,
                code=s.get("code", ""),
                name=s.get("name", ""),
                department_id=s.get("department_id", ""),
                subject_type=stype,
                hours_per_week=hours,
                credits=int(s.get("credits", 3)),
                is_core=stype == "theory",
            )

        # 2. Rooms
        room_records = await db.select("rooms", select="*")
        rooms: Dict[str, RoomInfo] = {}
        for r in (room_records or []):
            rid = r["id"]
            is_act = str(r.get("is_active", "true")).lower() in ("true", "1", "t")
            floor_val = int(r.get("floor", 1)) if r.get("floor") is not None and str(r.get("floor")).isdigit() else 1
            rooms[rid] = RoomInfo(
                id=rid,
                code=r.get("code", ""),
                name=r.get("name", ""),
                room_type=r.get("room_type", "classroom").lower(),
                capacity=int(r.get("capacity", 60)),
                floor=floor_val,
                building=r.get("building", "Block 1"),
                department_id=r.get("department_id"),
                is_active=is_act,
            )

        # 3. Time Slots
        slot_records = await db.select("time_slots", select="*", order="slot_number.asc")
        time_slots: Dict[str, TimeSlotInfo] = {}
        for ts in (slot_records or []):
            tsid = ts["id"]
            is_brk = str(ts.get("is_break", "false")).lower() in ("true", "1", "t")
            time_slots[tsid] = TimeSlotInfo(
                id=tsid,
                slot_number=int(ts.get("slot_number", 1)),
                label=ts.get("label", f"Period {ts.get('slot_number')}"),
                start_time=ts.get("start_time", "09:00"),
                end_time=ts.get("end_time", "10:00"),
                is_break=is_brk,
            )

        # 4. Sections
        sec_records = await db.select("sections", select="*")
        sections: Dict[str, SectionInfo] = {}
        for sec in (sec_records or []):
            sec_id = sec["id"]
            sem_val = int(sec.get("semester", 1)) if sec.get("semester") is not None and str(sec.get("semester")).isdigit() else 1
            sections[sec_id] = SectionInfo(
                id=sec_id,
                name=sec.get("name", ""),
                department_id=sec.get("department_id", ""),
                program_id=sec.get("program_id"),
                semester=sem_val,
                academic_year=academic_year,
                strength=int(sec.get("strength", 60)),
            )

        # 5. Faculty & Availability
        prof_records = await db.select("profiles", select="*", filters={"role": "faculty"})
        faculties: Dict[str, FacultyInfo] = {}
        for p in (prof_records or []):
            fid = p["id"]
            faculties[fid] = FacultyInfo(
                id=fid,
                name=p.get("name", "Faculty Member"),
                department_id=p.get("department_id", ""),
                email=p.get("email"),
                max_hours_per_week=18,
                availability={},
                leaves=set(),
            )

        # 6. Subject Assignments -> SessionRequirements
        assign_records = await db.select("subject_assignments", select="*")
        session_requirements: List[SessionRequirement] = []
        for row in (assign_records or []):
            sa_id = row["id"]
            sec_id = row.get("section_id", "")
            sub_id = row.get("subject_id", "")
            fac_id = row.get("faculty_id", "")
            is_act = str(row.get("is_active", "true")).lower() in ("true", "1", "t")

            if not is_act:
                continue

            if department_id and subjects.get(sub_id) and subjects[sub_id].department_id != department_id:
                continue
            if section_ids and sec_id not in section_ids:
                continue
            if semester and sections.get(sec_id) and sections[sec_id].semester != semester:
                continue

            subj = subjects.get(sub_id)
            hours = subj.hours_per_week if subj else 3
            stype = subj.subject_type if subj else "theory"
            is_lab = (stype == "laboratory")

            if is_lab:
                num_blocks = max(1, hours // 2)
                for b_idx in range(num_blocks):
                    block_id = f"lab_{sa_id}_{b_idx}"
                    session_requirements.append(SessionRequirement(
                        session_id=f"{sa_id}_lab_{b_idx}_0",
                        assignment_id=sa_id,
                        section_id=sec_id,
                        faculty_id=fac_id,
                        subject_id=sub_id,
                        subject_type=stype,
                        hours_per_week=hours,
                        is_lab=True,
                        lab_block_id=block_id,
                        lab_slot_offset=0,
                    ))
                    session_requirements.append(SessionRequirement(
                        session_id=f"{sa_id}_lab_{b_idx}_1",
                        assignment_id=sa_id,
                        section_id=sec_id,
                        faculty_id=fac_id,
                        subject_id=sub_id,
                        subject_type=stype,
                        hours_per_week=hours,
                        is_lab=True,
                        lab_block_id=block_id,
                        lab_slot_offset=1,
                    ))
                if hours % 2 != 0:
                    session_requirements.append(SessionRequirement(
                        session_id=f"{sa_id}_lab_rem",
                        assignment_id=sa_id,
                        section_id=sec_id,
                        faculty_id=fac_id,
                        subject_id=sub_id,
                        subject_type=stype,
                        hours_per_week=hours,
                        is_lab=True,
                        lab_block_id=f"lab_{sa_id}_rem",
                        lab_slot_offset=0,
                    ))
            else:
                for h in range(hours):
                    session_requirements.append(SessionRequirement(
                        session_id=f"{sa_id}_th_{h}",
                        assignment_id=sa_id,
                        section_id=sec_id,
                        faculty_id=fac_id,
                        subject_id=sub_id,
                        subject_type=stype,
                        hours_per_week=hours,
                        is_lab=False,
                    ))

        return session_requirements, rooms, time_slots, faculties, sections, subjects
