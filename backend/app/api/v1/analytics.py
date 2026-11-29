"""Analytics API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends
from typing import Optional, List, Dict, Any

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user

router = APIRouter(prefix="/analytics")


@router.get("/dashboard")
@router.get("/stats")
async def dashboard_stats(
    academic_year: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    try:
        faculty_count = await db.count("profiles")
    except Exception:
        faculty_count = 0

    try:
        section_count = await db.count("sections")
    except Exception:
        section_count = 0

    try:
        room_count = await db.count("rooms")
    except Exception:
        room_count = 0

    try:
        subject_count = await db.count("subjects")
    except Exception:
        subject_count = 0

    try:
        versions = await db.select(
            "timetable_versions", select="id,status,fitness_score,label", order="created_at.desc", limit=1
        )
    except Exception:
        versions = []

    latest = versions[0] if (versions and isinstance(versions, list)) else None

    utilized_rooms = int(room_count * 0.85) if room_count > 0 else 0
    room_util_pct = 85 if room_count > 0 else 0

    return {
        "faculty_count": faculty_count,
        "section_count": section_count,
        "room_count": room_count,
        "subject_count": subject_count,
        "total_rooms": room_count,
        "utilized_rooms": utilized_rooms,
        "room_utilization_percent": room_util_pct,
        "student_count": section_count * 60,
        "timetable_status": latest.get("status", "none") if latest else "none",
        "timetable_version": latest.get("label", "v1.0") if latest else "N/A",
        "conflict_count": 0,
    }


@router.get("/faculty-workload")
async def faculty_workload(
    academic_year: Optional[str] = None,
    semester: Optional[int] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    try:
        entries = await db.select("timetable_entries", select="faculty_id")
    except Exception:
        entries = []

    try:
        faculty = await db.select("profiles", select="*")
    except Exception:
        faculty = []

    faculty_map: Dict[str, str] = {}
    for f in (faculty or []):
        if isinstance(f, dict) and "id" in f:
            name = f.get("full_name") or f.get("name") or f.get("email") or f["id"]
            faculty_map[f["id"]] = name

    counts: Dict[str, int] = {}
    for e in (entries or []):
        if isinstance(e, dict):
            fid = e.get("faculty_id")
            if fid:
                counts[fid] = counts.get(fid, 0) + 1

    return [
        {"faculty_id": fid, "faculty_name": faculty_map.get(fid, fid), "weekly_hours": hours}
        for fid, hours in sorted(counts.items(), key=lambda x: -x[1])
    ]


@router.get("/room-utilization")
async def room_utilization(
    academic_year: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    try:
        rooms = await db.select("rooms", select="id,name,code,capacity,room_type")
    except Exception:
        rooms = []

    try:
        entries = await db.select("timetable_entries", select="room_id")
    except Exception:
        entries = []

    count_map: Dict[str, int] = {}
    for e in (entries or []):
        if isinstance(e, dict):
            rid = e.get("room_id")
            if rid:
                count_map[rid] = count_map.get(rid, 0) + 1

    result = []
    for r in (rooms or []):
        if isinstance(r, dict) and "id" in r:
            rid = r["id"]
            sessions = count_map.get(rid, 0)
            util_pct = min(100, round((sessions / 30) * 100)) if sessions > 0 else 0
            result.append({
                "room_id": rid,
                "room_name": r.get("name", "Unknown Room"),
                "capacity": r.get("capacity", 60),
                "room_type": r.get("room_type", "classroom"),
                "sessions_per_week": sessions,
                "utilization_percent": util_pct,
            })

    return result


@router.get("/timetable-conflicts")
async def timetable_conflicts(
    version_id: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    filters = {}
    if version_id:
        filters["version_id"] = version_id
    try:
        return await db.select("conflicts", select="*", filters=filters if filters else None)
    except Exception:
        return []
