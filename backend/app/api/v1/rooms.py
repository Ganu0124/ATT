"""Rooms API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user, require_admin

router = APIRouter(prefix="/rooms")


class RoomCreate(BaseModel):
    name: str
    code: str
    capacity: int
    room_type: str = "classroom"
    building: Optional[str] = None
    floor: Optional[int] = None
    has_projector: bool = False
    has_ac: bool = False
    has_smart_board: bool = False


class RoomUpdate(BaseModel):
    name: Optional[str] = None
    capacity: Optional[int] = None
    room_type: Optional[str] = None
    building: Optional[str] = None
    floor: Optional[int] = None
    has_projector: Optional[bool] = None
    has_ac: Optional[bool] = None
    has_smart_board: Optional[bool] = None
    is_active: Optional[bool] = None


@router.get("")
async def list_rooms(
    room_type: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(get_current_user),
):
    filters: dict = {"is_active": "true"}
    if room_type:
        filters["room_type"] = room_type
    return await db.select("rooms", select="*", filters=filters, order="name")


@router.post("", status_code=201)
async def create_room(
    data: RoomCreate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    return await db.insert("rooms", data.model_dump())


@router.put("/{room_id}")
async def update_room(
    room_id: str,
    data: RoomUpdate,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    payload = {k: v for k, v in data.model_dump().items() if v is not None}
    if not payload:
        raise HTTPException(status_code=400, detail="No fields to update")
    return await db.update("rooms", payload, {"id": room_id})


@router.delete("/{room_id}")
async def delete_room(
    room_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    return await db.update("rooms", {"is_active": False}, {"id": room_id})
