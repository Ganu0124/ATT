"""Departments API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user, require_admin

router = APIRouter(prefix="/departments")


class DepartmentCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    hod_id: Optional[str] = None


class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    hod_id: Optional[str] = None
    is_active: Optional[bool] = None


@router.get("")
async def list_departments(
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(get_current_user),
):
    return await db.select(
        "departments",
        select="id,name,code,description,hod_id",
        filters={"is_active": "true"},
        order="name",
    )


@router.post("", status_code=201)
async def create_department(
    data: DepartmentCreate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    payload = {"name": data.name, "code": data.code.upper(), "description": data.description}
    if data.hod_id:
        payload["hod_id"] = data.hod_id
    return await db.insert("departments", payload)


@router.put("/{dept_id}")
async def update_department(
    dept_id: str,
    data: DepartmentUpdate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    payload = {}
    if data.name is not None:
        payload["name"] = data.name
    if data.code is not None:
        payload["code"] = data.code.upper()
    if data.description is not None:
        payload["description"] = data.description
    if data.hod_id is not None:
        payload["hod_id"] = data.hod_id
    if data.is_active is not None:
        payload["is_active"] = data.is_active
    if not payload:
        raise HTTPException(status_code=400, detail="No fields to update")
    return await db.update("departments", payload, {"id": dept_id})


@router.delete("/{dept_id}")
async def delete_department(
    dept_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    return await db.update("departments", {"is_active": False}, {"id": dept_id})
