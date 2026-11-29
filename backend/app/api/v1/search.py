"""Search API — uses Supabase REST (PostgREST) via httpx"""
import re
import httpx
from fastapi import APIRouter, Depends, Query
from typing import Optional, List, Dict, Any

from app.core.config import settings
from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user


# ─── Entity-type heuristics ──────────────────────────────────────────────────

_ROOM_KEYWORDS   = re.compile(r"\broom\b", re.IGNORECASE)
_LAB_KEYWORDS    = re.compile(r"\blab\b", re.IGNORECASE)
_SECTION_PATTERN = re.compile(
    r"^[A-Z]{2,5}(\s+[A-Z0-9]+){1,4}\s*[A-Z]$", re.IGNORECASE
)
_FACULTY_PATTERN = re.compile(r"^\w+$")


def detect_entity_type(query: str) -> str:
    """
    Heuristically classify *query* into one of:
    ``'room'``, ``'lab'``, ``'section'``, ``'faculty'``, or ``'subject'``.
    """
    q = query.strip()

    if _LAB_KEYWORDS.search(q):
        return "lab"

    if _ROOM_KEYWORDS.search(q):
        return "room"

    if _SECTION_PATTERN.match(q):
        return "section"

    if _FACULTY_PATTERN.match(q):
        return "faculty"

    return "subject"


router = APIRouter(prefix="/search")


@router.get("")
async def search(
    q: str = Query(..., min_length=1),
    entity_type: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    """Search across departments, rooms, subjects, sections, faculty."""
    key = settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_ANON_KEY
    base = f"{settings.SUPABASE_URL}/rest/v1"
    headers = {"apikey": key, "Authorization": f"Bearer {key}"}

    results: List[Dict[str, Any]] = []
    clean_q = q.strip()
    clean_q_lower = clean_q.lower()
    detected = detect_entity_type(clean_q)

    # Tables to search: (table_name, select_fields, name_col, entity_label)
    search_targets = [
        ("departments", "id,name,code,description", "department"),
        ("rooms", "id,name,code,room_type,capacity", "room"),
        ("subjects", "id,name,code,subject_type", "subject"),
        ("sections", "id,name,semester,academic_year", "section"),
        ("profiles", "id,name,full_name,email,role", "faculty"),
    ]

    target_type = entity_type.lower().rstrip("s") if entity_type else None

    for table, select_cols, label in search_targets:
        if target_type and target_type != "all":
            if target_type == "lab" and label != "room":
                continue
            elif target_type != "lab" and target_type != label:
                continue

        try:
            rows = await db.select(table, select="*")
            for row in rows:
                if not isinstance(row, dict):
                    continue

                # Check if clean_q matches name, code, full_name, email, or description
                matched = False
                for field in ("name", "full_name", "code", "email", "description", "specialization"):
                    val = str(row.get(field) or "").lower()
                    if clean_q_lower in val:
                        matched = True
                        break

                if matched:
                    row_type = label
                    if label == "room" and row.get("room_type") == "laboratory":
                        row_type = "lab"

                    entity_name = row.get("name") or row.get("full_name") or row.get("email") or "Unknown"

                    results.append({
                        "entity_id": row.get("id"),
                        "entity_name": entity_name,
                        "entity_type": row_type,
                        "entity_code": row.get("code"),
                        **{k: v for k, v in row.items() if k not in ("id", "name", "code")},
                    })
        except Exception:
            continue

    return {
        "query": clean_q,
        "entity_type": entity_type or detected,
        "results": results,
        "total": len(results),
    }
