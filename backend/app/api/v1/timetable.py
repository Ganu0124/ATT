"""Timetable API Routes — CRUD + AI Generation"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.models import (
    TimetableVersion, TimetableEntry, Conflict, SubjectAssignment,
    TimetableStatus, DayOfWeek
)
from app.models.profile import Profile
from app.core.ai.timetable_generator import TimetableGenerator, TimetableGeneratorError
from pydantic import BaseModel

router = APIRouter(prefix="/timetable")


# ─── Schemas ─────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    academic_year: str = "2026-27"
    semester: int = 1
    section_ids: Optional[List[str]] = None
    population_size: int = 50
    generations: int = 200
    label: str = "Auto-Generated"


class TimetableVersionResponse(BaseModel):
    id: str
    label: str
    academic_year: str
    semester: int
    status: str
    fitness_score: Optional[float]
    generated_at: Optional[str]
    published_at: Optional[str]
    created_at: str

    class Config:
        from_attributes = True


class TimetableEntryResponse(BaseModel):
    id: str
    version_id: str
    section_id: str
    section_name: Optional[str]
    subject_id: Optional[str]
    subject_name: Optional[str]
    subject_code: Optional[str]
    faculty_id: Optional[str]
    faculty_name: Optional[str]
    room_id: str
    room_name: Optional[str]
    day: str
    time_slot_id: str
    slot_label: Optional[str]
    start_time: Optional[str]
    end_time: Optional[str]
    is_lab_session: bool

    class Config:
        from_attributes = True


class MoveEntryRequest(BaseModel):
    day: str
    time_slot_id: str
    room_id: str


# ─── Endpoints ───────────────────────────────────────────────

@router.post("/generate")
async def generate_timetable(
    request: GenerateRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(require_admin),
):
    """Generate a new AI-optimized timetable"""
    try:
        generator = TimetableGenerator(
            db=db,
            population_size=request.population_size,
            generations=request.generations,
            academic_year=request.academic_year,
            semester=request.semester,
            section_ids=request.section_ids,
            label=request.label,
            generated_by=str(current_user.id),
        )
        version = await generator.generate()
        return {
            "success": True,
            "version_id": str(version.id),
            "label": version.label,
            "fitness_score": float(version.fitness_score) if version.fitness_score else None,
            "message": "Timetable generated successfully",
        }
    except TimetableGeneratorError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


@router.get("/versions", response_model=List[TimetableVersionResponse])
async def list_versions(
    academic_year: Optional[str] = None,
    semester: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """List all timetable versions"""
    query = select(TimetableVersion).order_by(TimetableVersion.created_at.desc())
    if academic_year:
        query = query.where(TimetableVersion.academic_year == academic_year)
    if semester:
        query = query.where(TimetableVersion.semester == semester)
    result = await db.execute(query)
    versions = result.scalars().all()
    return [
        TimetableVersionResponse(
            id=str(v.id),
            label=v.label,
            academic_year=v.academic_year,
            semester=v.semester,
            status=v.status.value,
            fitness_score=float(v.fitness_score) if v.fitness_score else None,
            generated_at=v.generated_at.isoformat() if v.generated_at else None,
            published_at=v.published_at.isoformat() if v.published_at else None,
            created_at=v.created_at.isoformat(),
        )
        for v in versions
    ]


@router.get("/versions/{version_id}/entries")
async def get_timetable_entries(
    version_id: str,
    section_id: Optional[str] = None,
    faculty_id: Optional[str] = None,
    room_id: Optional[str] = None,
    day: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """Get timetable entries for a version with optional filters"""
    from sqlalchemy.orm import selectinload

    query = (
        select(TimetableEntry)
        .where(TimetableEntry.version_id == uuid.UUID(version_id))
        .options(
            selectinload(TimetableEntry.section),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.subject),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.faculty),
            selectinload(TimetableEntry.room),
            selectinload(TimetableEntry.time_slot),
        )
    )
    if section_id:
        query = query.where(TimetableEntry.section_id == uuid.UUID(section_id))
    if faculty_id:
        query = query.join(SubjectAssignment).where(
            SubjectAssignment.faculty_id == uuid.UUID(faculty_id)
        )
    if room_id:
        query = query.where(TimetableEntry.room_id == uuid.UUID(room_id))
    if day:
        query = query.where(TimetableEntry.day == DayOfWeek(day))

    result = await db.execute(query)
    entries = result.scalars().all()

    return [
        {
            "id": str(e.id),
            "version_id": str(e.version_id),
            "section_id": str(e.section_id),
            "section_name": e.section.name if e.section else None,
            "subject_id": str(e.subject_assignment.subject_id) if e.subject_assignment else None,
            "subject_name": e.subject_assignment.subject.name if e.subject_assignment and e.subject_assignment.subject else None,
            "subject_code": e.subject_assignment.subject.code if e.subject_assignment and e.subject_assignment.subject else None,
            "faculty_id": str(e.subject_assignment.faculty_id) if e.subject_assignment else None,
            "faculty_name": e.subject_assignment.faculty.full_name if e.subject_assignment and e.subject_assignment.faculty else None,
            "room_id": str(e.room_id),
            "room_name": e.room.name if e.room else None,
            "room_code": e.room.code if e.room else None,
            "day": e.day.value,
            "time_slot_id": str(e.time_slot_id),
            "slot_label": e.time_slot.label if e.time_slot else None,
            "start_time": str(e.time_slot.start_time) if e.time_slot else None,
            "end_time": str(e.time_slot.end_time) if e.time_slot else None,
            "is_lab_session": e.is_lab_session,
            "lab_session_group": e.lab_session_group,
        }
        for e in entries
    ]


@router.patch("/entries/{entry_id}/move")
async def move_entry(
    entry_id: str,
    request: MoveEntryRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(require_admin),
):
    """Drag-and-drop: move a timetable entry to a new slot"""
    result = await db.execute(
        select(TimetableEntry).where(TimetableEntry.id == uuid.UUID(entry_id))
    )
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")

    # Check for conflicts at target slot
    conflict_check = await db.execute(
        select(TimetableEntry).where(
            and_(
                TimetableEntry.version_id == entry.version_id,
                TimetableEntry.day == DayOfWeek(request.day),
                TimetableEntry.time_slot_id == uuid.UUID(request.time_slot_id),
                TimetableEntry.room_id == uuid.UUID(request.room_id),
                TimetableEntry.id != entry.id,
            )
        )
    )
    if conflict_check.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Room is already occupied at this time slot")

    entry.day = DayOfWeek(request.day)
    entry.time_slot_id = uuid.UUID(request.time_slot_id)
    entry.room_id = uuid.UUID(request.room_id)
    await db.commit()

    return {"success": True, "message": "Entry moved successfully"}


@router.post("/versions/{version_id}/publish")
async def publish_version(
    version_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(require_admin),
):
    """Publish a timetable version"""
    from datetime import datetime, timezone
    result = await db.execute(
        select(TimetableVersion).where(TimetableVersion.id == uuid.UUID(version_id))
    )
    version = result.scalar_one_or_none()
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")

    version.status = TimetableStatus.published
    version.published_at = datetime.now(timezone.utc)
    await db.commit()
    return {"success": True, "message": "Timetable published successfully"}


@router.get("/versions/{version_id}/conflicts")
async def get_conflicts(
    version_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """Get all conflicts for a timetable version"""
    result = await db.execute(
        select(Conflict).where(
            and_(
                Conflict.version_id == uuid.UUID(version_id),
                Conflict.is_resolved == False,
            )
        )
    )
    conflicts = result.scalars().all()
    return [
        {
            "id": str(c.id),
            "conflict_type": c.conflict_type.value,
            "description": c.description,
            "is_resolved": c.is_resolved,
            "created_at": c.created_at.isoformat(),
        }
        for c in conflicts
    ]


@router.get("/faculty/{faculty_id}/weekly")
async def get_faculty_weekly_timetable(
    faculty_id: str,
    academic_year: str = Query(default="2026-27"),
    semester: int = Query(default=1),
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """Get weekly timetable for a faculty member"""
    # Get published version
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
        return []

    # Get entries for faculty
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(TimetableEntry)
        .join(SubjectAssignment, TimetableEntry.subject_assignment_id == SubjectAssignment.id)
        .where(
            and_(
                TimetableEntry.version_id == version.id,
                SubjectAssignment.faculty_id == uuid.UUID(faculty_id),
            )
        )
        .options(
            selectinload(TimetableEntry.section),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.subject),
            selectinload(TimetableEntry.room),
            selectinload(TimetableEntry.time_slot),
        )
    )
    entries = result.scalars().all()

    # Organize by day
    timetable = {day: [] for day in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]}
    for e in entries:
        day = e.day.value
        timetable[day].append({
            "id": str(e.id),
            "subject_name": e.subject_assignment.subject.name if e.subject_assignment and e.subject_assignment.subject else "Unknown",
            "subject_code": e.subject_assignment.subject.code if e.subject_assignment and e.subject_assignment.subject else "",
            "section_name": e.section.name if e.section else "",
            "room_name": e.room.name if e.room else "",
            "slot_label": e.time_slot.label if e.time_slot else "",
            "start_time": str(e.time_slot.start_time) if e.time_slot else "",
            "end_time": str(e.time_slot.end_time) if e.time_slot else "",
            "slot_number": e.time_slot.slot_number if e.time_slot else 0,
            "is_lab_session": e.is_lab_session,
        })

    # Sort each day's entries by slot number
    for day in timetable:
        timetable[day].sort(key=lambda x: x.get("slot_number", 0))

    return timetable
