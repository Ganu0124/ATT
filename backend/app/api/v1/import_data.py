"""Import API — bulk import data into Supabase via REST"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from typing import Optional
import csv, io, json

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import require_admin

router = APIRouter(prefix="/import")


@router.post("/departments")
async def import_departments(
    file: UploadFile = File(...),
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_admin),
):
    """Import departments from a CSV file (columns: name, code, description)."""
    content = await file.read()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
    rows = [{"name": r["name"], "code": r["code"].upper(), "description": r.get("description")} for r in reader if r.get("name") and r.get("code")]
    if not rows:
        raise HTTPException(status_code=400, detail="No valid rows found in CSV")
    inserted = 0
    for row in rows:
        try:
            await db.insert("departments", row)
            inserted += 1
        except Exception:
            pass  # Skip duplicates
    return {"success": True, "inserted": inserted, "total": len(rows)}


@router.post("/rooms")
async def import_rooms(
    file: UploadFile = File(...),
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_admin),
):
    """Import rooms from a CSV file (columns: name, code, capacity, room_type, building, floor)."""
    content = await file.read()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
    inserted = 0
    for r in reader:
        if not r.get("name") or not r.get("code"):
            continue
        try:
            await db.insert("rooms", {
                "name": r["name"],
                "code": r["code"],
                "capacity": int(r.get("capacity", 60)),
                "room_type": r.get("room_type", "classroom"),
                "building": r.get("building"),
                "floor": int(r.get("floor", 1)),
            })
            inserted += 1
        except Exception:
            pass
    return {"success": True, "inserted": inserted}
