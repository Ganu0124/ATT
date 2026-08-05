"""Subjects API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
import uuid
from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.models import Subject, SubjectType
from app.models.profile import Profile

router = APIRouter(prefix="/subjects")

class SubjectCreate(BaseModel):
    name: str
    code: str
    credits: int = 3
    hours_per_week: int = 3
    subject_type: str = "theory"
    department_id: str
    semester: Optional[int] = None
    description: Optional[str] = None

@router.get("")
async def list_subjects(department_id: Optional[str] = None, semester: Optional[int] = None, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    query = select(Subject).where(Subject.is_active == True)
    if department_id: query = query.where(Subject.department_id == uuid.UUID(department_id))
    if semester: query = query.where(Subject.semester == semester)
    result = await db.execute(query.order_by(Subject.name))
    subjects = result.scalars().all()
    return [{"id": str(s.id), "name": s.name, "code": s.code, "credits": s.credits, "hours_per_week": s.hours_per_week, "subject_type": s.subject_type.value, "department_id": str(s.department_id), "semester": s.semester} for s in subjects]

@router.post("", status_code=201)
async def create_subject(data: SubjectCreate, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    subject = Subject(name=data.name, code=data.code.upper(), credits=data.credits, hours_per_week=data.hours_per_week, subject_type=SubjectType(data.subject_type), department_id=uuid.UUID(data.department_id), semester=data.semester, description=data.description)
    db.add(subject)
    await db.commit()
    await db.refresh(subject)
    return {"id": str(subject.id), "name": subject.name}

@router.delete("/{subject_id}")
async def delete_subject(subject_id: str, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    result = await db.execute(select(Subject).where(Subject.id == uuid.UUID(subject_id)))
    s = result.scalar_one_or_none()
    if not s: raise HTTPException(status_code=404, detail="Subject not found")
    s.is_active = False
    await db.commit()
    return {"success": True}
