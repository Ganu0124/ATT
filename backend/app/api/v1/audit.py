"""Audit Logs API — uses Supabase REST (PostgREST) via httpx"""
from fastapi import APIRouter, Depends
from typing import Optional

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import require_admin

router = APIRouter(prefix="/audit")


@router.get("/logs")
async def list_audit_logs(
    entity_type: Optional[str] = None,
    limit: int = 100,
    db: SupabaseREST = Depends(get_rest_client),
    current_user=Depends(require_admin),
):
    filters: dict = {}
    if entity_type:
        filters["entity_type"] = entity_type
    return await db.select(
        "audit_logs",
        select="*",
        filters=filters if filters else None,
        order="created_at.desc",
        limit=limit,
    )
