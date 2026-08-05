"""Analytics API Routes"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user, require_hod_or_above
from app.models.models import (
    TimetableEntry, TimetableVersion, Conflict, Section, Room,
    SubjectAssignment, TimetableStatus
)
from app.models.profile import Profile, UserRole

router = APIRouter(prefix="/analytics")


@router.get("/dashboard")
async def get_dashboard_stats(
    academic_year: str = "2026-27",
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """Get dashboard statistics"""
    # Count faculty
    faculty_result = await db.execute(
        select(func.count(Profile.id)).where(
            and_(Profile.role == UserRole.faculty, Profile.is_active == True)
        )
    )
    faculty_count = faculty_result.scalar() or 0

    # Count students
    student_result = await db.execute(
        select(func.count(Profile.id)).where(
            and_(Profile.role == UserRole.student, Profile.is_active == True)
        )
    )
    student_count = student_result.scalar() or 0

    # Count sections
    section_result = await db.execute(
        select(func.count(Section.id)).where(Section.is_active == True)
    )
    section_count = section_result.scalar() or 0

    # Timetable status
    version_result = await db.execute(
        select(TimetableVersion).where(
            TimetableVersion.academic_year == academic_year
        ).order_by(TimetableVersion.created_at.desc()).limit(1)
    )
    latest_version = version_result.scalar_one_or_none()

    # Conflicts
    conflict_count = 0
    if latest_version:
        conflict_result = await db.execute(
            select(func.count(Conflict.id)).where(
                and_(
                    Conflict.version_id == latest_version.id,
                    Conflict.is_resolved == False,
                )
            )
        )
        conflict_count = conflict_result.scalar() or 0

    # Room utilization
    rooms_result = await db.execute(select(func.count(Room.id)).where(Room.is_active == True))
    total_rooms = rooms_result.scalar() or 1

    utilized_rooms = 0
    if latest_version:
        utilized_result = await db.execute(
            select(func.count(TimetableEntry.room_id.distinct())).where(
                TimetableEntry.version_id == latest_version.id
            )
        )
        utilized_rooms = utilized_result.scalar() or 0

    room_utilization = round((utilized_rooms / total_rooms) * 100, 1) if total_rooms else 0

    return {
        "faculty_count": faculty_count,
        "student_count": student_count,
        "section_count": section_count,
        "timetable_status": latest_version.status.value if latest_version else "none",
        "timetable_version": latest_version.label if latest_version else None,
        "conflict_count": conflict_count,
        "room_utilization_percent": room_utilization,
        "total_rooms": total_rooms,
        "utilized_rooms": utilized_rooms,
    }


@router.get("/faculty-workload")
async def get_faculty_workload(
    academic_year: str = "2026-27",
    semester: int = 1,
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """Get faculty workload distribution"""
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

    # Get workload per faculty
    result = await db.execute(
        select(
            SubjectAssignment.faculty_id,
            Profile.full_name,
            func.count(TimetableEntry.id).label("weekly_hours"),
        )
        .join(TimetableEntry, TimetableEntry.subject_assignment_id == SubjectAssignment.id)
        .join(Profile, Profile.id == SubjectAssignment.faculty_id)
        .where(TimetableEntry.version_id == version.id)
        .group_by(SubjectAssignment.faculty_id, Profile.full_name)
        .order_by(func.count(TimetableEntry.id).desc())
    )
    rows = result.all()

    return [
        {
            "faculty_id": str(r[0]),
            "faculty_name": r[1],
            "weekly_hours": r[2],
        }
        for r in rows
    ]


@router.get("/room-utilization")
async def get_room_utilization(
    academic_year: str = "2026-27",
    semester: int = 1,
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """Get room utilization data"""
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

    result = await db.execute(
        select(
            Room.id,
            Room.name,
            Room.capacity,
            Room.room_type,
            func.count(TimetableEntry.id).label("sessions_per_week"),
        )
        .outerjoin(TimetableEntry, and_(
            TimetableEntry.room_id == Room.id,
            TimetableEntry.version_id == version.id,
        ))
        .where(Room.is_active == True)
        .group_by(Room.id, Room.name, Room.capacity, Room.room_type)
        .order_by(func.count(TimetableEntry.id).desc())
    )
    rows = result.all()

    # Max possible slots = 6 days * 8 periods = 48
    max_slots = 48

    return [
        {
            "room_id": str(r[0]),
            "room_name": r[1],
            "capacity": r[2],
            "room_type": r[3].value if r[3] else "classroom",
            "sessions_per_week": r[4],
            "utilization_percent": round((r[4] / max_slots) * 100, 1),
        }
        for r in rows
    ]
