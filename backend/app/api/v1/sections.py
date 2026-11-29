"""Sections API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user, require_admin

router = APIRouter(prefix="/sections")


class SectionCreate(BaseModel):
    name: str
    program_id: str
    semester: int
    academic_year: str
    strength: Optional[int] = 60


class SectionUpdate(BaseModel):
    name: Optional[str] = None
    strength: Optional[int] = None
    is_active: Optional[bool] = None


@router.get("")
async def list_sections(
    program_id: Optional[str] = None,
    semester: Optional[int] = None,
    academic_year: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(get_current_user),
):
    filters: dict = {"is_active": "true"}
    if program_id:
        filters["program_id"] = program_id
    if semester:
        filters["semester"] = semester
    if academic_year:
        filters["academic_year"] = academic_year
    return await db.select("sections", select="*", filters=filters, order="name")


@router.post("", status_code=201)
async def create_section(
    data: SectionCreate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    return await db.insert("sections", data.model_dump())


@router.put("/{section_id}")
async def update_section(
    section_id: str,
    data: SectionUpdate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    payload = {k: v for k, v in data.model_dump().items() if v is not None}
    if not payload:
        raise HTTPException(status_code=400, detail="No fields to update")
    return await db.update("sections", payload, {"id": section_id})


@router.delete("/{section_id}")
async def delete_section(
    section_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    return await db.update("sections", {"is_active": False}, {"id": section_id})
