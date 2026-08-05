"""Programs API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List
import uuid

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.models import Program
from app.models.profile import Profile

router = APIRouter(prefix="/programs")

class ProgramCreate(BaseModel):
    name: str
    code: str
    department_id: str
    duration_years: int = 2
    total_semesters: int = 4

class ProgramUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None

@router.get("")
async def list_programs(department_id: Optional[str] = None, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    query = select(Program).where(Program.is_active == True)
    if department_id:
        query = query.where(Program.department_id == uuid.UUID(department_id))
    result = await db.execute(query.order_by(Program.name))
    programs = result.scalars().all()
    return [{"id": str(p.id), "name": p.name, "code": p.code, "department_id": str(p.department_id), "duration_years": p.duration_years, "total_semesters": p.total_semesters} for p in programs]

@router.post("", status_code=201)
async def create_program(data: ProgramCreate, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    prog = Program(name=data.name, code=data.code.upper(), department_id=uuid.UUID(data.department_id), duration_years=data.duration_years, total_semesters=data.total_semesters)
    db.add(prog)
    await db.commit()
    await db.refresh(prog)
    return {"id": str(prog.id), "name": prog.name}
