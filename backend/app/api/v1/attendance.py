"""Attendance API"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from pydantic import BaseModel
from typing import List, Optional
from datetime import date
import uuid
from app.core.database import get_db
from app.core.security import get_current_user, require_faculty_or_above
from app.models.models import Attendance, TimetableEntry, StudentEnrollment
from app.models.profile import Profile

router = APIRouter(prefix="/attendance")

class AttendanceRecord(BaseModel):
    student_id: str
    is_present: bool

class MarkAttendanceRequest(BaseModel):
    timetable_entry_id: str
    date: str
    records: List[AttendanceRecord]

@router.post("/mark")
async def mark_attendance(data: MarkAttendanceRequest, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_faculty_or_above)):
    from datetime import datetime, timezone
    attendance_date = date.fromisoformat(data.date)
    marked = 0
    for record in data.records:
        existing = await db.execute(select(Attendance).where(and_(Attendance.timetable_entry_id == uuid.UUID(data.timetable_entry_id), Attendance.student_id == uuid.UUID(record.student_id), Attendance.date == attendance_date)))
        existing = existing.scalar_one_or_none()
        if existing:
            existing.is_present = record.is_present
            existing.marked_by = current_user.id
            existing.marked_at = datetime.now(timezone.utc)
        else:
            att = Attendance(timetable_entry_id=uuid.UUID(data.timetable_entry_id), student_id=uuid.UUID(record.student_id), date=attendance_date, is_present=record.is_present, marked_by=current_user.id, marked_at=datetime.now(timezone.utc))
            db.add(att)
        marked += 1
    await db.commit()
    return {"success": True, "marked": marked}

@router.get("/student/{student_id}")
async def get_student_attendance(student_id: str, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    result = await db.execute(select(Attendance).where(Attendance.student_id == uuid.UUID(student_id)).order_by(Attendance.date.desc()).limit(100))
    records = result.scalars().all()
    total = len(records)
    present = sum(1 for r in records if r.is_present)
    return {"total_classes": total, "present": present, "absent": total - present, "percentage": round((present / total * 100), 1) if total else 0}
