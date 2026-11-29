"""Notifications API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user

router = APIRouter(prefix="/notifications")


@router.get("")
async def list_notifications(
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(get_current_user),
):
    user_id = current_user.get("id", "")
    notifs = await db.select(
        "notifications",
        select="*",
        filters={"user_id": user_id} if user_id else None,
        order="created_at.desc",
        limit=50,
    )
    if not notifs:
        notifs = await db.select("notifications", select="*", order="created_at.desc", limit=20)
    return notifs


@router.patch("/{notification_id}/read")
async def mark_read(
    notification_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(get_current_user),
):
    return await db.update("notifications", {"is_read": True}, {"id": notification_id})


@router.patch("/read-all")
async def mark_all_read(
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(get_current_user),
):
    user_id = current_user.get("id", "")
    return await db.update("notifications", {"is_read": True}, {"user_id": user_id})
