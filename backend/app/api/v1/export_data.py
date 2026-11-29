"""Export API — generates CSV/Excel from live Supabase data"""
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from typing import Optional
import io, csv, json
from datetime import datetime

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user

router = APIRouter(prefix="/export")


@router.get("/timetable/csv")
async def export_timetable_csv(
    version_id: Optional[str] = None,
    section_id: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    filters: dict = {}
    if version_id:
        filters["version_id"] = version_id
    if section_id:
        filters["section_id"] = section_id
    entries = await db.select("timetable_entries", select="*", filters=filters if filters else None)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Day", "Slot", "Section", "Subject", "Faculty", "Room"])
    for e in (entries or []):
        writer.writerow([
            e.get("day", ""),
            e.get("time_slot_id", ""),
            e.get("section_id", ""),
            e.get("subject_id", ""),
            e.get("faculty_id", ""),
            e.get("room_id", ""),
        ])

    output.seek(0)
    filename = f"timetable_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/departments")
async def export_departments(
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    data = await db.select("departments", select="name,code,description")
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["name", "code", "description"])
    writer.writeheader()
    writer.writerows(data or [])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=departments.csv"},
    )
