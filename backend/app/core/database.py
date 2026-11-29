"""
Database connection — Supabase PostgreSQL (asyncpg + SQLAlchemy)

Connection target:
  host:     db.azoiygfwfipcyceyxgkq.supabase.co
  port:     5432
  database: postgres
  user:     postgres
  driver:   asyncpg (async FastAPI) / psycopg2 (sync Alembic)

Supabase Python SDK note:
  The SDK requires JWT-format anon/service role keys (eyJ...).
  If you are using the new sb_publishable_ / sb_secret_ key format,
  go to Supabase Dashboard → Settings → API → "Legacy API keys"
  to get the JWT-format key and set SUPABASE_SERVICE_ROLE_KEY.
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import MetaData, text

from app.core.config import settings

# ─── Naming Convention ────────────────────────────────────────────────────────

convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(naming_convention=convention)


class Base(DeclarativeBase):
    metadata = metadata


# ─── Resolve Database URL ─────────────────────────────────────────────────────

db_url = settings.DATABASE_URL

_is_placeholder = (
    not db_url
    or "YOUR_PROJECT" in db_url
    or "YOUR_PASSWORD" in db_url
    or (":///" not in db_url and "://" not in db_url)
)
if _is_placeholder:
    db_url = "sqlite+aiosqlite:///./att.db"

# ─── Engine Configuration ─────────────────────────────────────────────────────

engine_kwargs: dict = {"echo": settings.DEBUG}

if db_url.startswith("postgresql"):
    # Use 'require' string — avoids Windows SSL context semaphore timeout
    # asyncpg accepts "disable", "allow", "prefer", "require", "verify-ca", "verify-full"
    engine_kwargs.update(
        {
            "pool_pre_ping": True,
            "pool_size": 5,
            "max_overflow": 10,
            "pool_timeout": 30,
            "pool_recycle": 1800,
            "connect_args": {
                "ssl": "require",
                "command_timeout": 30,
            },
        }
    )

engine = create_async_engine(db_url, **engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# ─── FastAPI DB Dependency ────────────────────────────────────────────────────

async def get_db() -> AsyncSession:  # type: ignore[return]
    """Yield an async SQLAlchemy session for Supabase PostgreSQL."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ─── Supabase Python Client (REST / Auth / Realtime) ─────────────────────────
# Requires JWT-format service role key (eyJ...).
# Get from: Supabase Dashboard → Settings → API → Legacy API keys

_supabase_client = None


def get_supabase():
    """Return a singleton Supabase Python client (service role, for backend use)."""
    global _supabase_client
    if _supabase_client is not None:
        return _supabase_client

    url = settings.SUPABASE_URL
    key = settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_ANON_KEY

    if not url or not key:
        return None

    # New sb_publishable_ / sb_secret_ key format is not yet supported by supabase-py.
    # Fall back to direct HTTP requests if the key starts with 'sb_'.
    if key.startswith("sb_"):
        return None  # Handled by REST fallback in routes

    try:
        from supabase import create_client
        _supabase_client = create_client(url, key)
        return _supabase_client
    except Exception:
        return None


# ─── Health Check Helper ──────────────────────────────────────────────────────

async def check_db_connection() -> dict:
    """Verify database connection — tries REST API first (port 443), then direct asyncpg."""
    # Primary: Supabase PostgREST over HTTPS (always works regardless of port 5432 blocking)
    try:
        from app.core.supabase_client import get_rest_client
        rest = get_rest_client()
        result = await rest.health()
        if result.get("status") == "connected":
            return result
    except Exception:
        pass

    # Fallback: direct asyncpg (may be blocked by firewall on port 5432)
    try:
        async with engine.connect() as conn:
            version = (await conn.execute(text("SELECT version()"))).scalar()
            return {
                "status": "connected",
                "database": "Supabase PostgreSQL (direct)",
                "host": "db.azoiygfwfipcyceyxgkq.supabase.co",
                "version": version,
            }
    except Exception as exc:
        return {"status": "error", "detail": str(exc)}
