"""Subjects API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user, require_admin

router = APIRouter(prefix="/subjects")


class SubjectCreate(BaseModel):
    name: str
    code: str
    credits: int
    hours_per_week: int
    subject_type: str = "theory"
    department_id: str
    semester: int
    description: Optional[str] = None


class SubjectUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    credits: Optional[int] = None
    hours_per_week: Optional[int] = None
    subject_type: Optional[str] = None
    is_active: Optional[bool] = None


@router.get("")
async def list_subjects(
    department_id: Optional[str] = None,
    semester: Optional[int] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(get_current_user),
):
    filters: dict = {"is_active": "true"}
    if department_id:
        filters["department_id"] = department_id
    if semester:
        filters["semester"] = semester
    return await db.select("subjects", select="*", filters=filters, order="name")


@router.post("", status_code=201)
async def create_subject(
    data: SubjectCreate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    return await db.insert("subjects", data.model_dump())


@router.put("/{subject_id}")
async def update_subject(
    subject_id: str,
    data: SubjectUpdate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    payload = {k: v for k, v in data.model_dump().items() if v is not None}
    if not payload:
        raise HTTPException(status_code=400, detail="No fields to update")
    return await db.update("subjects", payload, {"id": subject_id})


@router.delete("/{subject_id}")
async def delete_subject(
    subject_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    return await db.update("subjects", {"is_active": False}, {"id": subject_id})
