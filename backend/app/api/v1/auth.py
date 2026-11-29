"""Auth API — uses Supabase REST (no SQLAlchemy)"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user

router = APIRouter(prefix="/auth")


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None


@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "id": current_user.get("id"),
        "email": current_user.get("email"),
        "full_name": current_user.get("full_name"),
        "role": current_user.get("role"),
        "avatar_url": current_user.get("avatar_url"),
        "department_id": current_user.get("department_id"),
        "is_active": current_user.get("is_active", True),
    }


@router.patch("/me")
async def update_profile(
    data: ProfileUpdate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    payload = {k: v for k, v in data.model_dump().items() if v is not None}
    if not payload:
        return {"success": True}
    await db.update("profiles", payload, {"id": current_user["id"]})
    return {"success": True}
