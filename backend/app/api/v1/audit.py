"""Audit Log API"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from app.core.database import get_db
from app.core.security import require_admin
from app.models.models import AuditLog
from app.models.profile import Profile

router = APIRouter(prefix="/audit")

@router.get("")
async def get_audit_logs(
    entity_type: Optional[str] = None,
    limit: int = Query(default=50, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: Profile = Depends(require_admin),
):
    query = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
    if entity_type:
        query = query.where(AuditLog.entity_type == entity_type)
    result = await db.execute(query)
    logs = result.scalars().all()
    return [{"id": str(l.id), "user_id": str(l.user_id) if l.user_id else None, "action": l.action, "entity_type": l.entity_type, "entity_id": str(l.entity_id) if l.entity_id else None, "old_values": l.old_values, "new_values": l.new_values, "created_at": l.created_at.isoformat()} for l in logs]
