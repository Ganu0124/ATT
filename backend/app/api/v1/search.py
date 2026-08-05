"""Smart Global Search API"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, func
from sqlalchemy.orm import selectinload
from typing import Optional
import uuid
import re

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import (
    TimetableEntry, TimetableVersion, SubjectAssignment,
    Section, Room, Subject, TimetableStatus, DayOfWeek
)
from app.models.profile import Profile, UserRole

router = APIRouter(prefix="/search")


def detect_entity_type(query: str) -> str:
    """Detect what entity the user is searching for"""
    q = query.strip().lower()

    # Room/Lab patterns
    if re.search(r'\b(room|r\d{3}|lab|laboratory)\b', q):
        if 'lab' in q:
            return 'lab'
        return 'room'

    # Section patterns (e.g., "MCA AI DS A", "CSE A", "BCA B")
    if re.search(r'\b[a-z]+\s+[a-z]?\s*\b[a-d]\b', q, re.I):
        return 'section'

    # Subject patterns
    if re.search(r'\b(machine learning|deep learning|python|java|networks|os|dbms|nlp|ai|data)\b', q, re.I):
        return 'subject'

    # Department patterns
    if re.search(r'\b(cse|it|mca|ece|mech|civil)\b', q, re.I):
        return 'department'

    # Default: try as faculty name
    return 'faculty'


@router.get("")
async def global_search(
    q: str = Query(..., description="Search query — faculty name, section, room, lab, or subject"),
    academic_year: str = Query(default="2026-27"),
    semester: int = Query(default=1),
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """
    Smart global search — auto-detects entity type and returns relevant timetable.
    
    Examples:
    - "Ganesh" → faculty timetable
    - "MCA AI DS A" → section timetable
    - "Room 302" → room schedule
    - "AI Lab" → lab schedule
    - "Machine Learning" → subject schedule with all classes
    """
    entity_type = detect_entity_type(q)

    # Get latest published version
    version_result = await db.execute(
        select(TimetableVersion).where(
            and_(
                TimetableVersion.academic_year == academic_year,
                TimetableVersion.semester == semester,
                TimetableVersion.status == TimetableStatus.published,
            )
        ).order_by(TimetableVersion.published_at.desc()).limit(1)
    )
    version = version_result.scalar_one_or_none()

    if not version:
        return {
            "entity_type": entity_type,
            "query": q,
            "results": [],
            "message": "No published timetable found",
        }

    results = []

    if entity_type == "faculty":
        # Search faculty by name
        faculty_result = await db.execute(
            select(Profile).where(
                and_(
                    Profile.role == UserRole.faculty,
                    func.lower(Profile.full_name).contains(q.lower()),
                )
            ).limit(5)
        )
        faculty_members = faculty_result.scalars().all()

        for faculty in faculty_members:
            entries = await _get_entries_by_faculty(db, version.id, faculty.id)
            results.append({
                "entity_id": str(faculty.id),
                "entity_name": faculty.full_name,
                "entity_type": "faculty",
                "timetable": _organize_by_day(entries),
            })

    elif entity_type == "section":
        # Search by section name
        section_result = await db.execute(
            select(Section).where(
                and_(
                    Section.is_active == True,
                    func.lower(Section.name).contains(q.lower()),
                )
            ).limit(5)
        )
        sections = section_result.scalars().all()

        for section in sections:
            entries = await _get_entries_by_section(db, version.id, section.id)
            results.append({
                "entity_id": str(section.id),
                "entity_name": section.name,
                "entity_type": "section",
                "timetable": _organize_by_day(entries),
            })

    elif entity_type in ("room", "lab"):
        # Search by room name
        room_result = await db.execute(
            select(Room).where(
                and_(
                    Room.is_active == True,
                    or_(
                        func.lower(Room.name).contains(q.lower()),
                        func.lower(Room.code).contains(q.lower()),
                    ),
                )
            ).limit(5)
        )
        rooms = room_result.scalars().all()

        for room in rooms:
            entries = await _get_entries_by_room(db, version.id, room.id)
            results.append({
                "entity_id": str(room.id),
                "entity_name": room.name,
                "entity_type": "room" if room.room_type.value != "laboratory" else "lab",
                "room_type": room.room_type.value,
                "capacity": room.capacity,
                "timetable": _organize_by_day(entries),
            })

    elif entity_type == "subject":
        # Search by subject name — return all classes for that subject
        subject_result = await db.execute(
            select(Subject).where(
                and_(
                    Subject.is_active == True,
                    func.lower(Subject.name).contains(q.lower()),
                )
            ).limit(5)
        )
        subjects = subject_result.scalars().all()

        for subject in subjects:
            entries = await _get_entries_by_subject(db, version.id, subject.id)
            results.append({
                "entity_id": str(subject.id),
                "entity_name": subject.name,
                "entity_code": subject.code,
                "entity_type": "subject",
                "classes": entries,
            })

    return {
        "entity_type": entity_type,
        "query": q,
        "results": results,
        "total": len(results),
    }


async def _get_entries_by_faculty(db, version_id, faculty_id):
    result = await db.execute(
        select(TimetableEntry)
        .join(SubjectAssignment, TimetableEntry.subject_assignment_id == SubjectAssignment.id)
        .where(
            and_(
                TimetableEntry.version_id == version_id,
                SubjectAssignment.faculty_id == faculty_id,
            )
        )
        .options(
            selectinload(TimetableEntry.section),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.subject),
            selectinload(TimetableEntry.room),
            selectinload(TimetableEntry.time_slot),
        )
    )
    return result.scalars().all()


async def _get_entries_by_section(db, version_id, section_id):
    result = await db.execute(
        select(TimetableEntry)
        .where(
            and_(
                TimetableEntry.version_id == version_id,
                TimetableEntry.section_id == section_id,
            )
        )
        .options(
            selectinload(TimetableEntry.section),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.subject),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.faculty),
            selectinload(TimetableEntry.room),
            selectinload(TimetableEntry.time_slot),
        )
    )
    return result.scalars().all()


async def _get_entries_by_room(db, version_id, room_id):
    result = await db.execute(
        select(TimetableEntry)
        .where(
            and_(
                TimetableEntry.version_id == version_id,
                TimetableEntry.room_id == room_id,
            )
        )
        .options(
            selectinload(TimetableEntry.section),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.subject),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.faculty),
            selectinload(TimetableEntry.time_slot),
        )
    )
    return result.scalars().all()


async def _get_entries_by_subject(db, version_id, subject_id):
    result = await db.execute(
        select(TimetableEntry)
        .join(SubjectAssignment, TimetableEntry.subject_assignment_id == SubjectAssignment.id)
        .where(
            and_(
                TimetableEntry.version_id == version_id,
                SubjectAssignment.subject_id == subject_id,
            )
        )
        .options(
            selectinload(TimetableEntry.section),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.faculty),
            selectinload(TimetableEntry.room),
            selectinload(TimetableEntry.time_slot),
        )
    )
    entries = result.scalars().all()
    return [
        {
            "faculty": e.subject_assignment.faculty.full_name if e.subject_assignment and e.subject_assignment.faculty else "Unknown",
            "section": e.section.name if e.section else "Unknown",
            "room": e.room.name if e.room else "Unknown",
            "day": e.day.value,
            "time": e.time_slot.label if e.time_slot else "",
            "start_time": str(e.time_slot.start_time) if e.time_slot else "",
        }
        for e in entries
    ]


def _organize_by_day(entries) -> dict:
    """Organize entries by day for timetable display"""
    timetable = {day: [] for day in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]}
    for e in entries:
        day = e.day.value
        timetable[day].append({
            "id": str(e.id),
            "subject_name": e.subject_assignment.subject.name if e.subject_assignment and e.subject_assignment.subject else "Unknown",
            "subject_code": e.subject_assignment.subject.code if e.subject_assignment and e.subject_assignment.subject else "",
            "faculty_name": e.subject_assignment.faculty.full_name if hasattr(e.subject_assignment, 'faculty') and e.subject_assignment.faculty else "",
            "section_name": e.section.name if e.section else "",
            "room_name": e.room.name if e.room else "",
            "slot_label": e.time_slot.label if e.time_slot else "",
            "start_time": str(e.time_slot.start_time) if e.time_slot else "",
            "end_time": str(e.time_slot.end_time) if e.time_slot else "",
            "slot_number": e.time_slot.slot_number if e.time_slot else 0,
            "is_lab_session": e.is_lab_session,
        })
    for day in timetable:
        timetable[day].sort(key=lambda x: x.get("slot_number", 0))
    return timetable
