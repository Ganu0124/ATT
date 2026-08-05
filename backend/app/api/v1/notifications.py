"""Notifications API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import uuid
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import Notification
from app.models.profile import Profile

router = APIRouter(prefix="/notifications")

@router.get("")
async def get_notifications(db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    result = await db.execute(select(Notification).where(Notification.user_id == current_user.id).order_by(Notification.created_at.desc()).limit(50))
    notifications = result.scalars().all()
    return [{"id": str(n.id), "title": n.title, "message": n.message, "type": n.notification_type.value, "is_read": n.is_read, "action_url": n.action_url, "created_at": n.created_at.isoformat()} for n in notifications]

@router.patch("/{notification_id}/read")
async def mark_as_read(notification_id: str, db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    result = await db.execute(select(Notification).where(and_(Notification.id == uuid.UUID(notification_id), Notification.user_id == current_user.id)))
    n = result.scalar_one_or_none()
    if not n: raise HTTPException(status_code=404, detail="Notification not found")
    n.is_read = True
    await db.commit()
    return {"success": True}

@router.patch("/read-all")
async def mark_all_read(db: AsyncSession = Depends(get_db), current_user: Profile = Depends(get_current_user)):
    from sqlalchemy import update
    await db.execute(update(Notification).where(and_(Notification.user_id == current_user.id, Notification.is_read == False)).values(is_read=True))
    await db.commit()
    return {"success": True}
