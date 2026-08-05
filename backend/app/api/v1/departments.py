"""Departments API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List
import uuid

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.models import Department
from app.models.profile import Profile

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
async def list_departments(db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    result = await db.execute(select(Department).where(Department.is_active == True).order_by(Department.name))
    depts = result.scalars().all()
    return [{"id": str(d.id), "name": d.name, "code": d.code, "description": d.description, "hod_id": str(d.hod_id) if d.hod_id else None} for d in depts]

@router.post("", status_code=201)
async def create_department(data: DepartmentCreate, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    dept = Department(name=data.name, code=data.code.upper(), description=data.description, hod_id=uuid.UUID(data.hod_id) if data.hod_id else None)
    db.add(dept)
    await db.commit()
    await db.refresh(dept)
    return {"id": str(dept.id), "name": dept.name, "code": dept.code}

@router.put("/{dept_id}")
async def update_department(dept_id: str, data: DepartmentUpdate, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    result = await db.execute(select(Department).where(Department.id == uuid.UUID(dept_id)))
    dept = result.scalar_one_or_none()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")
    if data.name is not None: dept.name = data.name
    if data.code is not None: dept.code = data.code.upper()
    if data.description is not None: dept.description = data.description
    if data.hod_id is not None: dept.hod_id = uuid.UUID(data.hod_id)
    if data.is_active is not None: dept.is_active = data.is_active
    await db.commit()
    return {"success": True}

@router.delete("/{dept_id}")
async def delete_department(dept_id: str, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    result = await db.execute(select(Department).where(Department.id == uuid.UUID(dept_id)))
    dept = result.scalar_one_or_none()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")
    dept.is_active = False
    await db.commit()
    return {"success": True}
