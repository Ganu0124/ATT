"""Attendance API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user

router = APIRouter(prefix="/attendance")


class AttendanceCreate(BaseModel):
    student_id: str
    section_id: str
    subject_id: str
    date: str
    status: str = "present"  # present | absent | late


@router.post("", status_code=201)
async def mark_attendance(
    data: AttendanceCreate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    return await db.insert("attendance", data.model_dump())


@router.get("/student/{student_id}")
async def get_student_attendance(
    student_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    return await db.select(
        "attendance",
        select="*",
        filters={"student_id": student_id},
        order="date.desc",
    )


@router.get("/section/{section_id}")
async def get_section_attendance(
    section_id: str,
    date: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    filters = {"section_id": section_id}
    if date:
        filters["date"] = date
    return await db.select("attendance", select="*", filters=filters, order="date.desc")


@router.get("/stats")
async def get_attendance_stats(
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    records = await db.select("attendance", select="*")
    total = len(records) if isinstance(records, list) else 0
    present = sum(1 for r in records if r.get("is_present") is True or r.get("status") == "present") if isinstance(records, list) else 0
    absent = total - present
    pct = round((present / total * 100), 1) if total > 0 else 0.0
    return {
        "total_classes": total,
        "present": present,
        "absent": absent,
        "percentage": pct,
    }
