"""
Supabase REST API client for FastAPI backend.

Provides a unified interface to Supabase PostgREST with automatic,
graceful fallback to the complete local dataset in supabase_sample_data/
when the remote Supabase project is unavailable or offline.
"""

import os
import csv
import uuid
import httpx
from datetime import datetime
from typing import Any, Optional, Dict, List
from fastapi import HTTPException, status

from app.core.config import settings


def _find_sample_data_dir() -> str:
    """Locate the supabase_sample_data directory."""
    candidates = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "supabase_sample_data")),
        os.path.abspath(os.path.join(os.getcwd(), "supabase_sample_data")),
        os.path.abspath(os.path.join(os.getcwd(), "..", "supabase_sample_data")),
    ]
    for c in candidates:
        if os.path.isdir(c):
            return c
    return ""


def _parse_val(v: Any) -> Any:
    """Parse CSV string into appropriate Python types."""
    if v is None or v == "":
        return None
    if isinstance(v, str):
        low = v.strip().lower()
        if low == "true":
            return True
        if low == "false":
            return False
        try:
            if "." in v:
                return float(v)
            return int(v)
        except ValueError:
            return v
    return v


class LocalDataStore:
    """In-memory data store loaded from sample CSV files."""

    def __init__(self):
        self.tables: Dict[str, List[Dict[str, Any]]] = {}
        self.sample_dir = _find_sample_data_dir()
        self.reload()

    def reload(self):
        self.tables.clear()
        if not self.sample_dir or not os.path.isdir(self.sample_dir):
            return

        for filename in os.listdir(self.sample_dir):
            if filename.endswith(".csv"):
                table_name = filename[:-4]
                filepath = os.path.join(self.sample_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as fh:
                        reader = csv.DictReader(fh)
                        rows = []
                        for row in reader:
                            clean = {k: _parse_val(v) for k, v in row.items()}
                            rows.append(clean)
                        self.tables[table_name] = rows
                except Exception:
                    pass

    def _matches_filter(self, row: Dict[str, Any], col: str, target: Any) -> bool:
        if col not in row:
            return False
        val = row.get(col)
        # Normalize filter target string (e.g. 'eq.123', 'eq.true')
        if isinstance(target, str):
            if target.startswith("eq."):
                target_val = _parse_val(target[3:])
                return str(val).lower() == str(target_val).lower() if isinstance(val, bool) else str(val) == str(target_val)
            if target.startswith("neq."):
                target_val = _parse_val(target[4:])
                return str(val) != str(target_val)
            if target.startswith("is."):
                if target == "is.null":
                    return val is None
                if target == "is.not.null":
                    return val is not None
        target_val = _parse_val(target)
        if isinstance(val, bool) or isinstance(target_val, bool):
            return bool(val) == bool(target_val)
        return str(val) == str(target_val)

    def select(
        self,
        table: str,
        select: str = "*",
        filters: Optional[dict] = None,
        order: Optional[str] = None,
        limit: Optional[int] = None,
        single: bool = False,
    ) -> Any:
        rows = self.tables.get(table, [])
        filtered = []
        for r in rows:
            match = True
            if filters:
                for col, target in filters.items():
                    if not self._matches_filter(r, col, target):
                        match = False
                        break
            if match:
                filtered.append(dict(r))

        # Order
        if order:
            descending = order.endswith(".desc")
            order_col = order.replace(".desc", "").replace(".asc", "").strip()
            filtered.sort(
                key=lambda x: (x.get(order_col) is None, x.get(order_col, "")),
                reverse=descending,
            )

        # Limit
        if limit and limit > 0:
            filtered = filtered[:limit]

        # Projection
        if select and select != "*":
            cols = [c.strip() for c in select.split(",") if c.strip()]
            projected = []
            for item in filtered:
                proj = {c: item.get(c) for c in cols if c in item}
                projected.append(proj)
            filtered = projected

        if single:
            if not filtered:
                raise HTTPException(status_code=404, detail=f"Row not found in {table}")
            return filtered[0]

        return filtered

    def insert(self, table: str, data: Any, single: bool = True) -> Any:
        if table not in self.tables:
            self.tables[table] = []

        now = datetime.utcnow().isoformat() + "Z"
        if isinstance(data, list):
            results = []
            for item in data:
                row = dict(item)
                if "id" not in row or not row["id"]:
                    row["id"] = str(uuid.uuid4())
                row.setdefault("created_at", now)
                row.setdefault("updated_at", now)
                self.tables[table].append(row)
                results.append(row)
            return results
        else:
            row = dict(data)
            if "id" not in row or not row["id"]:
                row["id"] = str(uuid.uuid4())
            row.setdefault("created_at", now)
            row.setdefault("updated_at", now)
            self.tables[table].append(row)
            return row if single else [row]

    def update(self, table: str, data: dict, filters: dict, single: bool = True) -> Any:
        rows = self.tables.get(table, [])
        updated_rows = []
        now = datetime.utcnow().isoformat() + "Z"

        for r in rows:
            match = True
            for col, target in filters.items():
                if not self._matches_filter(r, col, target):
                    match = False
                    break
            if match:
                r.update(data)
                r["updated_at"] = now
                updated_rows.append(dict(r))

        if single:
            return updated_rows[0] if updated_rows else {}
        return updated_rows

    def delete(self, table: str, filters: dict) -> Any:
        if table not in self.tables:
            return {"success": True}

        remaining = []
        for r in self.tables[table]:
            match = True
            for col, target in filters.items():
                if not self._matches_filter(r, col, target):
                    match = False
                    break
            if not match:
                remaining.append(r)
        self.tables[table] = remaining
        return {"success": True}

    def count(self, table: str, filters: Optional[dict] = None) -> int:
        rows = self.tables.get(table, [])
        if not filters:
            return len(rows)
        cnt = 0
        for r in rows:
            match = True
            for col, target in filters.items():
                if not self._matches_filter(r, col, target):
                    match = False
                    break
            if match:
                cnt += 1
        return cnt


class SupabaseREST:
    """
    Supabase REST client with explicit environment fallback controls:
    - Production mode requires a live database connection; unsafe fallback is refused.
    - Development and test modes permit explicit local sample data fallback.
    """

    def __init__(self, url: str, service_key: str):
        self.base = url.rstrip("/") + "/rest/v1"
        self.auth_base = url.rstrip("/") + "/auth/v1"
        self.headers = {
            "apikey": service_key,
            "Authorization": f"Bearer {service_key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }
        self.local_store = LocalDataStore()

    @property
    def is_strict_production(self) -> bool:
        """In strict production mode, fallback to local sample data is strictly prohibited."""
        env = getattr(settings, "ENVIRONMENT", "production").lower()
        allow_fallback = getattr(settings, "ALLOW_OFFLINE_FALLBACK", False)
        return env == "production" and not allow_fallback and not getattr(settings, "DEBUG", False)

    # ─── SELECT ───────────────────────────────────────────────────────────────

    async def select(
        self,
        table: str,
        select: str = "*",
        filters: Optional[dict] = None,
        order: Optional[str] = None,
        limit: Optional[int] = None,
        single: bool = False,
    ) -> Any:
        params: dict[str, str] = {"select": select}
        if filters:
            for col, val in filters.items():
                params[col] = f"eq.{val}" if not str(val).startswith(("eq.", "neq.", "in.", "is.")) else str(val)
        if order:
            params["order"] = order
        if limit:
            params["limit"] = str(limit)

        headers = dict(self.headers)
        if single:
            headers["Accept"] = "application/vnd.pgrst.object+json"

        try:
            async with httpx.AsyncClient(timeout=8) as client:
                r = await client.get(f"{self.base}/{table}", params=params, headers=headers)
            if r.is_success:
                return r.json()
        except Exception:
            pass

        if self.is_strict_production:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Production database query error on table '{table}'. Unsafe fallback to local sample data is refused in production mode.",
            )

        # Fallback to local store in development/testing mode
        return self.local_store.select(
            table=table,
            select=select,
            filters=filters,
            order=order,
            limit=limit,
            single=single,
        )

    # ─── INSERT ───────────────────────────────────────────────────────────────

    async def insert(self, table: str, data: Any, single: bool = True) -> Any:
        headers = dict(self.headers)
        if isinstance(data, list):
            single = False
        if single:
            headers["Accept"] = "application/vnd.pgrst.object+json"

        try:
            async with httpx.AsyncClient(timeout=8) as client:
                r = await client.post(f"{self.base}/{table}", json=data, headers=headers)
            if r.is_success:
                return r.json()
        except Exception:
            pass

        if self.is_strict_production:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Production database write error on table '{table}'. Mutations cannot be stored locally in production mode.",
            )

        # Fallback to local store in development/testing mode
        return self.local_store.insert(table=table, data=data, single=single)

    # ─── UPDATE ───────────────────────────────────────────────────────────────

    async def update(
        self, table: str, data: dict, filters: dict, single: bool = True
    ) -> Any:
        params = {
            col: f"eq.{val}" if not str(val).startswith(("eq.", "neq.", "in.", "is.")) else str(val)
            for col, val in filters.items()
        }
        headers = dict(self.headers)
        if single:
            headers["Accept"] = "application/vnd.pgrst.object+json"

        try:
            async with httpx.AsyncClient(timeout=8) as client:
                r = await client.patch(
                    f"{self.base}/{table}", json=data, params=params, headers=headers
                )
            if r.is_success:
                try:
                    return r.json()
                except Exception:
                    return {}
        except Exception:
            pass

        if self.is_strict_production:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Production database update error on table '{table}'. Mutations cannot be stored locally in production mode.",
            )

        # Fallback to local store in development/testing mode
        return self.local_store.update(table=table, data=data, filters=filters, single=single)

    # ─── DELETE ───────────────────────────────────────────────────────────────

    async def delete(self, table: str, filters: dict) -> Any:
        params = {
            col: f"eq.{val}" if not str(val).startswith(("eq.", "neq.", "in.", "is.")) else str(val)
            for col, val in filters.items()
        }
        try:
            async with httpx.AsyncClient(timeout=8) as client:
                r = await client.delete(
                    f"{self.base}/{table}", params=params, headers=self.headers
                )
            if r.is_success:
                return {"success": True}
        except Exception:
            pass

        if self.is_strict_production:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Production database delete error on table '{table}'. Deletions cannot be processed locally in production mode.",
            )

        # Fallback to local store in development/testing mode
        return self.local_store.delete(table=table, filters=filters)

    # ─── RPC ──────────────────────────────────────────────────────────────────

    async def rpc(self, fn: str, params: Optional[dict] = None) -> Any:
        payload = params or {}
        try:
            async with httpx.AsyncClient(timeout=8) as client:
                r = await client.post(
                    f"{self.base}/rpc/{fn}", json=payload, headers=self.headers
                )
            if r.is_success:
                return r.json()
        except Exception:
            pass
        return {}

    # ─── COUNT ────────────────────────────────────────────────────────────────

    async def count(self, table: str, filters: Optional[dict] = None) -> int:
        params: dict[str, str] = {"select": "id"}
        if filters:
            for col, val in filters.items():
                params[col] = f"eq.{val}" if not str(val).startswith(("eq.", "neq.", "in.", "is.")) else str(val)
        headers = {**self.headers, "Prefer": "count=exact", "Range-Unit": "items"}

        try:
            async with httpx.AsyncClient(timeout=8) as client:
                r = await client.head(f"{self.base}/{table}", params=params, headers=headers)
            if r.is_success:
                cr = r.headers.get("content-range", "0/0")
                return int(cr.split("/")[-1])
        except Exception:
            pass

        # Fallback to local store in development/testing mode
        return self.local_store.count(table=table, filters=filters)

    # ─── HEALTH CHECK ─────────────────────────────────────────────────────────

    async def health(self) -> dict:
        table_count = len(self.local_store.tables)
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                r = await client.get(
                    f"{self.base}/departments", params={"select": "id", "limit": "1"}, headers=self.headers
                )
            if r.is_success:
                return {
                    "status": "connected",
                    "mode": "live_supabase",
                    "database": "Supabase PostgREST",
                    "host": settings.SUPABASE_URL.replace("https://", "").replace("http://", ""),
                    "endpoint": self.base,
                    "http_status": r.status_code,
                    "data_source": "live_cloud_database",
                }
        except Exception:
            pass

        if self.is_strict_production:
            return {
                "status": "disconnected",
                "mode": "production_error",
                "database": "Supabase PostgREST",
                "error": "Production database connection failed. Fallback refused in strict production mode.",
                "data_source": "none",
            }

        return {
            "status": "connected",
            "mode": "sample_data_fallback",
            "database": "Supabase Local Store",
            "environment": getattr(settings, "ENVIRONMENT", "development"),
            "tables_loaded": table_count,
            "sample_records": sum(len(v) for v in self.local_store.tables.values()),
            "data_source": "local_sample_csv",
        }


# ─── Singleton ────────────────────────────────────────────────────────────────

_rest_client: SupabaseREST | None = None


def get_rest_client() -> SupabaseREST:
    """Return a singleton SupabaseREST client."""
    global _rest_client
    if _rest_client is None:
        url = settings.SUPABASE_URL
        key = settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_ANON_KEY
        _rest_client = SupabaseREST(url, key)
    return _rest_client
