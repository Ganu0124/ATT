"""Programs API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user, require_admin

router = APIRouter(prefix="/programs")


class ProgramCreate(BaseModel):
    name: str
    code: str
    department_id: str
    duration_years: int = 4
    total_semesters: int = 8


@router.get("")
async def list_programs(
    department_id: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(get_current_user),
):
    filters: dict = {"is_active": "true"}
    if department_id:
        filters["department_id"] = department_id
    return await db.select("programs", select="*", filters=filters, order="name")


@router.post("", status_code=201)
async def create_program(
    data: ProgramCreate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    return await db.insert("programs", data.model_dump())
