"""Sections API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from pydantic import BaseModel
from typing import Optional
import uuid
from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.models import Section
from app.models.profile import Profile

router = APIRouter(prefix="/sections")

class SectionCreate(BaseModel):
    name: str
    program_id: str
    semester: int
    academic_year: str = "2026-27"
    strength: int = 60
    class_teacher_id: Optional[str] = None

@router.get("")
async def list_sections(program_id: Optional[str] = None, semester: Optional[int] = None, academic_year: Optional[str] = None, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    query = select(Section).where(Section.is_active == True)
    if program_id: query = query.where(Section.program_id == uuid.UUID(program_id))
    if semester: query = query.where(Section.semester == semester)
    if academic_year: query = query.where(Section.academic_year == academic_year)
    result = await db.execute(query.order_by(Section.name))
    sections = result.scalars().all()
    return [{"id": str(s.id), "name": s.name, "program_id": str(s.program_id), "semester": s.semester, "academic_year": s.academic_year, "strength": s.strength} for s in sections]

@router.post("", status_code=201)
async def create_section(data: SectionCreate, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    section = Section(name=data.name, program_id=uuid.UUID(data.program_id), semester=data.semester, academic_year=data.academic_year, strength=data.strength, class_teacher_id=uuid.UUID(data.class_teacher_id) if data.class_teacher_id else None)
    db.add(section)
    await db.commit()
    await db.refresh(section)
    return {"id": str(section.id), "name": section.name}

@router.delete("/{section_id}")
async def delete_section(section_id: str, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    result = await db.execute(select(Section).where(Section.id == uuid.UUID(section_id)))
    s = result.scalar_one_or_none()
    if not s: raise HTTPException(status_code=404, detail="Section not found")
    s.is_active = False
    await db.commit()
    return {"success": True}
