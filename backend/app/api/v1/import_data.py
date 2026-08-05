"""Import API — Excel import for faculty and subjects"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
import io

from app.core.database import get_db
from app.core.security import require_admin
from app.models.models import Subject, SubjectType, Department
from app.models.profile import Profile, UserRole

router = APIRouter(prefix="/import")


@router.post("/subjects/excel")
async def import_subjects_excel(
    file: UploadFile = File(...),
    department_id: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(require_admin),
):
    """
    Import subjects from Excel file.
    Expected columns: name, code, credits, hours_per_week, subject_type, semester
    """
    try:
        import openpyxl
    except ImportError:
        raise HTTPException(status_code=500, detail="openpyxl not installed")

    content = await file.read()
    wb = openpyxl.load_workbook(io.BytesIO(content))
    ws = wb.active

    headers = [str(cell.value or "").strip().lower() for cell in ws[1]]
    required = {"name", "code"}
    if not required.issubset(set(headers)):
        raise HTTPException(status_code=400, detail=f"Missing required columns: {required}. Found: {headers}")

    created, skipped, errors = 0, 0, []

    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        data = dict(zip(headers, row))
        name = str(data.get("name", "") or "").strip()
        code = str(data.get("code", "") or "").strip()
        if not name or not code:
            skipped += 1
            continue

        # Check if exists
        existing = await db.execute(select(Subject).where(Subject.code == code.upper()))
        if existing.scalar_one_or_none():
            skipped += 1
            continue

        try:
            subject_type_str = str(data.get("subject_type", "theory") or "theory").lower()
            if subject_type_str not in ("theory", "laboratory", "elective", "tutorial"):
                subject_type_str = "theory"

            # Find department
            dept_id = department_id
            if not dept_id:
                dept_result = await db.execute(select(Department).limit(1))
                dept = dept_result.scalar_one_or_none()
                dept_id = str(dept.id) if dept else None

            if not dept_id:
                errors.append(f"Row {row_num}: No department found")
                continue

            subject = Subject(
                name=name,
                code=code.upper(),
                credits=int(data.get("credits", 3) or 3),
                hours_per_week=int(data.get("hours_per_week", 3) or 3),
                subject_type=SubjectType(subject_type_str),
                department_id=uuid.UUID(dept_id),
                semester=int(data.get("semester", 1) or 1) if data.get("semester") else None,
            )
            db.add(subject)
            created += 1
        except Exception as e:
            errors.append(f"Row {row_num}: {str(e)}")

    await db.commit()
    return {
        "created": created,
        "skipped": skipped,
        "errors": errors,
        "message": f"Import complete: {created} created, {skipped} skipped",
    }


@router.post("/faculty/excel")
async def import_faculty_excel(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(require_admin),
):
    """
    Import faculty from Excel file.
    Expected columns: full_name, email, employee_id, department_code
    Note: This creates profiles but they need to register via Supabase Auth separately.
    Returns a list of faculty to create.
    """
    try:
        import openpyxl
    except ImportError:
        raise HTTPException(status_code=500, detail="openpyxl not installed")

    content = await file.read()
    wb = openpyxl.load_workbook(io.BytesIO(content))
    ws = wb.active

    headers = [str(cell.value or "").strip().lower() for cell in ws[1]]
    results = []

    for row in ws.iter_rows(min_row=2, values_only=True):
        data = dict(zip(headers, row))
        name = str(data.get("full_name", "") or "").strip()
        email = str(data.get("email", "") or "").strip()
        if not name or not email:
            continue
        results.append({
            "full_name": name,
            "email": email,
            "employee_id": str(data.get("employee_id", "") or "").strip(),
            "department_code": str(data.get("department_code", "") or "").strip(),
        })

    return {
        "faculty_to_create": results,
        "count": len(results),
        "message": f"Found {len(results)} faculty records. Use Supabase Auth to create accounts.",
    }
