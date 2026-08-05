"""Faculty API — management, availability, leaves, assignments"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from pydantic import BaseModel
from typing import Optional, List
import uuid
from app.core.database import get_db
from app.core.security import get_current_user, require_admin, require_hod_or_above
from app.models.models import FacultyDetail, FacultyAvailability, FacultyLeave, SubjectAssignment, DayOfWeek, LeaveStatus
from app.models.profile import Profile, UserRole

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
async def list_faculty(department_id: Optional[str] = None, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    query = select(Profile).where(and_(Profile.role == UserRole.faculty, Profile.is_active == True))
    if department_id: query = query.where(Profile.department_id == uuid.UUID(department_id))
    result = await db.execute(query.order_by(Profile.full_name))
    faculty = result.scalars().all()
    return [{"id": str(f.id), "full_name": f.full_name, "email": f.email, "employee_id": f.employee_id, "department_id": str(f.department_id) if f.department_id else None} for f in faculty]

@router.get("/{faculty_id}")
async def get_faculty(faculty_id: str, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    result = await db.execute(select(Profile).where(and_(Profile.id == uuid.UUID(faculty_id), Profile.role == UserRole.faculty)).options(selectinload(Profile.faculty_details)))
    faculty = result.scalar_one_or_none()
    if not faculty: raise HTTPException(status_code=404, detail="Faculty not found")
    details = faculty.faculty_details
    return {
        "id": str(faculty.id), "full_name": faculty.full_name, "email": faculty.email,
        "employee_id": faculty.employee_id, "department_id": str(faculty.department_id) if faculty.department_id else None,
        "designation": details.designation if details else None,
        "qualification": details.qualification if details else None,
        "max_hours_per_week": details.max_hours_per_week if details else 18,
    }

@router.post("/availability")
async def set_availability(data: AvailabilitySet, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    existing = await db.execute(select(FacultyAvailability).where(and_(FacultyAvailability.faculty_id == current_user.id, FacultyAvailability.day == DayOfWeek(data.day), FacultyAvailability.time_slot_id == uuid.UUID(data.time_slot_id))))
    existing = existing.scalar_one_or_none()
    if existing:
        existing.is_available = data.is_available
        existing.reason = data.reason
    else:
        avail = FacultyAvailability(faculty_id=current_user.id, day=DayOfWeek(data.day), time_slot_id=uuid.UUID(data.time_slot_id), is_available=data.is_available, reason=data.reason)
        db.add(avail)
    await db.commit()
    return {"success": True}

@router.get("/availability/{faculty_id}")
async def get_availability(faculty_id: str, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    result = await db.execute(select(FacultyAvailability).where(FacultyAvailability.faculty_id == uuid.UUID(faculty_id)))
    avail = result.scalars().all()
    return [{"day": a.day.value, "time_slot_id": str(a.time_slot_id), "is_available": a.is_available, "reason": a.reason} for a in avail]

@router.post("/leaves")
async def create_leave(data: LeaveCreate, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    from datetime import date
    leave = FacultyLeave(faculty_id=current_user.id, start_date=date.fromisoformat(data.start_date), end_date=date.fromisoformat(data.end_date), reason=data.reason)
    db.add(leave)
    await db.commit()
    await db.refresh(leave)
    return {"id": str(leave.id), "status": leave.status.value}

@router.get("/leaves/my")
async def get_my_leaves(db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    result = await db.execute(select(FacultyLeave).where(FacultyLeave.faculty_id == current_user.id).order_by(FacultyLeave.created_at.desc()))
    leaves = result.scalars().all()
    return [{"id": str(l.id), "start_date": str(l.start_date), "end_date": str(l.end_date), "reason": l.reason, "status": l.status.value} for l in leaves]

@router.patch("/leaves/{leave_id}")
async def update_leave_status(leave_id: str, data: LeaveAction, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_hod_or_above)):
    from datetime import datetime, timezone
    result = await db.execute(select(FacultyLeave).where(FacultyLeave.id == uuid.UUID(leave_id)))
    leave = result.scalar_one_or_none()
    if not leave: raise HTTPException(status_code=404, detail="Leave not found")
    leave.status = LeaveStatus(data.status)
    leave.approved_by = current_user.id
    leave.approved_at = datetime.now(timezone.utc)
    await db.commit()
    return {"success": True}

@router.post("/assignments", status_code=201)
async def create_assignment(data: AssignmentCreate, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    assignment = SubjectAssignment(subject_id=uuid.UUID(data.subject_id), faculty_id=uuid.UUID(data.faculty_id), section_id=uuid.UUID(data.section_id), academic_year=data.academic_year, semester=data.semester)
    db.add(assignment)
    await db.commit()
    await db.refresh(assignment)
    return {"id": str(assignment.id)}

@router.get("/assignments/list")
async def list_assignments(academic_year: Optional[str] = None, semester: Optional[int] = None, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    query = select(SubjectAssignment).where(SubjectAssignment.is_active == True).options(selectinload(SubjectAssignment.subject), selectinload(SubjectAssignment.faculty), selectinload(SubjectAssignment.section))
    if academic_year: query = query.where(SubjectAssignment.academic_year == academic_year)
    if semester: query = query.where(SubjectAssignment.semester == semester)
    result = await db.execute(query)
    assignments = result.scalars().all()
    return [{"id": str(a.id), "subject_name": a.subject.name if a.subject else "", "faculty_name": a.faculty.full_name if a.faculty else "", "section_name": a.section.name if a.section else "", "semester": a.semester, "academic_year": a.academic_year} for a in assignments]
