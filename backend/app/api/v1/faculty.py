"""Faculty API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user, require_admin, require_hod_or_above

router = APIRouter(prefix="/faculty")


class AvailabilitySet(BaseModel):
    day: str
    time_slot_id: str
    is_available: bool = True
    reason: Optional[str] = None


class LeaveCreate(BaseModel):
    start_date: str
    end_date: str
    reason: str


class LeaveAction(BaseModel):
    status: str  # approved | rejected


class AssignmentCreate(BaseModel):
    subject_id: str
    faculty_id: str
    section_id: str
    academic_year: str = "2026-27"
    semester: int = 1


@router.get("")
async def list_faculty(
    department_id: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    filters: dict = {}
    if department_id:
        filters["department_id"] = department_id
    profiles = await db.select(
        "profiles",
        select="*",
        filters=filters if filters else None,
    )
    results = []
    for p in profiles:
        role = p.get("role", "faculty")
        if role in ("faculty", "hod", "admin", "super_admin"):
            full_name = p.get("full_name") or p.get("name") or (p.get("email", "").split("@")[0])
            is_active = p.get("account_status") != "inactive" if "account_status" in p else p.get("is_active", True)
            results.append({
                "id": p.get("id"),
                "name": full_name,
                "full_name": full_name,
                "email": p.get("email", ""),
                "role": role,
                "department_id": p.get("department_id"),
                "is_active": is_active,
                "account_status": p.get("account_status", "active"),
                "designation": p.get("designation", "Faculty Member"),
            })
    return results


@router.get("/availability/{faculty_id}")
async def get_availability(
    faculty_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    return await db.select("faculty_availability", select="*", filters={"faculty_id": faculty_id})


@router.post("/availability")
async def set_availability(
    data: AvailabilitySet,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    payload = {
        "faculty_id": current_user["id"],
        "day": data.day,
        "time_slot_id": data.time_slot_id,
        "is_available": data.is_available,
        "reason": data.reason,
    }
    # Try update first, then insert (upsert-like via REST)
    await db.insert("faculty_availability", payload)
    return {"success": True}


@router.get("/leaves/my")
async def get_my_leaves(
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    return await db.select(
        "faculty_leaves",
        select="*",
        filters={"faculty_id": current_user["id"]},
        order="created_at.desc",
    )


@router.post("/leaves")
async def create_leave(
    data: LeaveCreate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    payload = {
        "faculty_id": current_user["id"],
        "start_date": data.start_date,
        "end_date": data.end_date,
        "reason": data.reason,
        "status": "pending",
    }
    return await db.insert("faculty_leaves", payload)


@router.patch("/leaves/{leave_id}")
async def update_leave_status(
    leave_id: str,
    data: LeaveAction,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_hod_or_above),
):
    return await db.update(
        "faculty_leaves",
        {"status": data.status, "approved_by": current_user["id"]},
        {"id": leave_id},
    )


@router.get("/assignments/list")
async def list_assignments(
    academic_year: Optional[str] = None,
    semester: Optional[int] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    filters: dict = {"is_active": "true"}
    if academic_year:
        filters["academic_year"] = academic_year
    if semester:
        filters["semester"] = semester
    return await db.select(
        "subject_assignments",
        select="id,subject_id,faculty_id,section_id,semester,academic_year",
        filters=filters,
        order="created_at.desc",
    )


@router.post("/assignments", status_code=201)
async def create_assignment(
    data: AssignmentCreate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_admin),
):
    return await db.insert("subject_assignments", data.model_dump())


@router.get("/{faculty_id}")
async def get_faculty(
    faculty_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    profiles = await db.select("profiles", select="*", filters={"id": faculty_id}, single=True)
    if not profiles:
        raise HTTPException(status_code=404, detail="Faculty not found")
    return profiles
