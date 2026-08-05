"""Export API — PDF, Excel, CSV"""
from fastapi import APIRouter, Depends, Response, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import Optional
import uuid
import io
import csv

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import TimetableEntry, TimetableVersion, SubjectAssignment, TimetableStatus
from app.models.profile import Profile

router = APIRouter(prefix="/export")


@router.get("/timetable/csv")
async def export_timetable_csv(
    version_id: Optional[str] = None,
    section_id: Optional[str] = None,
    academic_year: str = Query(default="2026-27"),
    semester: int = Query(default=1),
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """Export timetable as CSV"""
    from sqlalchemy.orm import selectinload

    # Get version
    if version_id:
        v_result = await db.execute(select(TimetableVersion).where(TimetableVersion.id == uuid.UUID(version_id)))
        version = v_result.scalar_one_or_none()
    else:
        v_result = await db.execute(
            select(TimetableVersion).where(
                and_(TimetableVersion.academic_year == academic_year, TimetableVersion.semester == semester, TimetableVersion.status == TimetableStatus.published)
            ).order_by(TimetableVersion.published_at.desc()).limit(1)
        )
        version = v_result.scalar_one_or_none()

    if not version:
        return Response(content="No timetable found", media_type="text/plain")

    query = (
        select(TimetableEntry)
        .where(TimetableEntry.version_id == version.id)
        .options(
            selectinload(TimetableEntry.section),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.subject),
            selectinload(TimetableEntry.subject_assignment).selectinload(SubjectAssignment.faculty),
            selectinload(TimetableEntry.room),
            selectinload(TimetableEntry.time_slot),
        )
        .order_by(TimetableEntry.day, TimetableEntry.time_slot_id)
    )
    if section_id:
        query = query.where(TimetableEntry.section_id == uuid.UUID(section_id))

    result = await db.execute(query)
    entries = result.scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Day", "Period", "Start Time", "End Time", "Section", "Subject", "Subject Code", "Faculty", "Room", "Is Lab"])
    for e in entries:
        writer.writerow([
            e.day.value.capitalize(),
            e.time_slot.label if e.time_slot else "",
            str(e.time_slot.start_time) if e.time_slot else "",
            str(e.time_slot.end_time) if e.time_slot else "",
            e.section.name if e.section else "",
            e.subject_assignment.subject.name if e.subject_assignment and e.subject_assignment.subject else "",
            e.subject_assignment.subject.code if e.subject_assignment and e.subject_assignment.subject else "",
            e.subject_assignment.faculty.full_name if e.subject_assignment and e.subject_assignment.faculty else "",
            e.room.name if e.room else "",
            "Yes" if e.is_lab_session else "No",
        ])

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=timetable_{version.label}.csv"},
    )


@router.get("/timetable/excel")
async def export_timetable_excel(
    version_id: Optional[str] = None,
    section_id: Optional[str] = None,
    academic_year: str = Query(default="2026-27"),
    semester: int = Query(default=1),
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(get_current_user),
):
    """Export timetable as Excel"""
    try:
        import openpyxl
        from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    except ImportError:
        return Response(content="openpyxl not installed", media_type="text/plain", status_code=500)

    from sqlalchemy.orm import selectinload

    if version_id:
        v_result = await db.execute(select(TimetableVersion).where(TimetableVersion.id == uuid.UUID(version_id)))
        version = v_result.scalar_one_or_none()
    else:
        v_result = await db.execute(
            select(TimetableVersion).where(
                and_(TimetableVersion.academic_year == academic_year, TimetableVersion.semester == semester, TimetableVersion.status == TimetableStatus.published)
            ).order_by(TimetableVersion.published_at.desc()).limit(1)
        )
        version = v_result.scalar_one_or_none()

    if not version:
        return Response(content="No timetable found", media_type="text/plain")

    query = (
        select(TimetableEntry)
        .where(TimetableEntry.version_id == version.id)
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

    result = await db.execute(query)
    entries = result.scalars().all()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Timetable"

    # Header styling
    header_fill = PatternFill(start_color="1A73E8", end_color="1A73E8", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    headers = ["Day", "Period", "Start Time", "End Time", "Section", "Subject", "Code", "Faculty", "Room", "Lab?"]

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    DAYS_ORDER = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
    sorted_entries = sorted(entries, key=lambda e: (DAYS_ORDER.index(e.day.value) if e.day.value in DAYS_ORDER else 6, e.time_slot.slot_number if e.time_slot else 0))

    day_colors = {
        "monday": "E8F0FE", "tuesday": "FEF3C7", "wednesday": "D1FAE5",
        "thursday": "FCE7F3", "friday": "EDE9FE", "saturday": "FEE2E2",
    }

    for row_num, e in enumerate(sorted_entries, 2):
        day = e.day.value
        fill = PatternFill(start_color=day_colors.get(day, "FFFFFF"), end_color=day_colors.get(day, "FFFFFF"), fill_type="solid")
        data = [
            day.capitalize(),
            e.time_slot.label if e.time_slot else "",
            str(e.time_slot.start_time) if e.time_slot else "",
            str(e.time_slot.end_time) if e.time_slot else "",
            e.section.name if e.section else "",
            e.subject_assignment.subject.name if e.subject_assignment and e.subject_assignment.subject else "",
            e.subject_assignment.subject.code if e.subject_assignment and e.subject_assignment.subject else "",
            e.subject_assignment.faculty.full_name if e.subject_assignment and e.subject_assignment.faculty else "",
            e.room.name if e.room else "",
            "Yes" if e.is_lab_session else "No",
        ]
        for col, value in enumerate(data, 1):
            cell = ws.cell(row=row_num, column=col, value=value)
            cell.fill = fill

    # Auto-fit columns
    for col in ws.columns:
        max_length = max((len(str(cell.value or "")) for cell in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_length + 2, 40)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    return Response(
        content=buf.read(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=timetable_{version.label}.xlsx"},
    )
