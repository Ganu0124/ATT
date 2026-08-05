"""Rooms API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
import uuid
from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.models import Room, RoomType
from app.models.profile import Profile

router = APIRouter(prefix="/rooms")

class RoomCreate(BaseModel):
    name: str
    code: str
    capacity: int = 60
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
async def list_rooms(room_type: Optional[str] = None, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    query = select(Room).where(Room.is_active == True)
    if room_type: query = query.where(Room.room_type == RoomType(room_type))
    result = await db.execute(query.order_by(Room.name))
    rooms = result.scalars().all()
    return [{"id": str(r.id), "name": r.name, "code": r.code, "capacity": r.capacity, "room_type": r.room_type.value, "building": r.building, "floor": r.floor, "has_projector": r.has_projector, "has_ac": r.has_ac, "has_smart_board": r.has_smart_board} for r in rooms]

@router.post("", status_code=201)
async def create_room(data: RoomCreate, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    room = Room(name=data.name, code=data.code.upper(), capacity=data.capacity, room_type=RoomType(data.room_type), building=data.building, floor=data.floor, has_projector=data.has_projector, has_ac=data.has_ac, has_smart_board=data.has_smart_board)
    db.add(room)
    await db.commit()
    await db.refresh(room)
    return {"id": str(room.id), "name": room.name}

@router.put("/{room_id}")
async def update_room(room_id: str, data: RoomUpdate, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    result = await db.execute(select(Room).where(Room.id == uuid.UUID(room_id)))
    room = result.scalar_one_or_none()
    if not room: raise HTTPException(status_code=404, detail="Room not found")
    for field, value in data.model_dump(exclude_none=True).items():
        if field == "room_type" and value: value = RoomType(value)
        setattr(room, field, value)
    await db.commit()
    return {"success": True}

@router.delete("/{room_id}")
async def delete_room(room_id: str, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(require_admin)):
    result = await db.execute(select(Room).where(Room.id == uuid.UUID(room_id)))
    room = result.scalar_one_or_none()
    if not room: raise HTTPException(status_code=404, detail="Room not found")
    room.is_active = False
    await db.commit()
    return {"success": True}
