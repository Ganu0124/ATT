"""
ATT System - FastAPI Main Application
ATT 2.0: Amrita Vishwa Vidyapeetham, Mysuru Campus
"""
import os
import time
import uuid
import logging
from datetime import datetime, timezone
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.config import settings
from app.core.database import engine, check_db_connection

# Production Logger
logger = logging.getLogger("att.access")
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [att.access] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# API Routers
from app.api.v1 import (
    timetable, search, analytics, auth as auth_router,
    departments, programs, sections, rooms, subjects,
    faculty, export_data, import_data, notifications,
    attendance, audit,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: verify Supabase REST API connectivity safely
    from app.core.supabase_client import get_rest_client
    try:
        rest = get_rest_client()
        result = await rest.health()
        status = result.get("status", "unknown")
        endpoint = result.get("endpoint", "")
        logger.info(f"[startup] Supabase REST: {status} — {endpoint}")
    except Exception as e:
        logger.warning(f"[startup] Supabase probe offline fallback mode: {e}")
    yield
    # Shutdown
    await engine.dispose()


# ─── App Instance ─────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered Automatic Timetable Management System — Amrita Vishwa Vidyapeetham, Mysuru Campus",
    version=settings.APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# ─── Production Logging Middleware ────────────────────────────
class ProductionLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        req_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        start_time = time.perf_counter()

        response: Response = await call_next(request)

        duration_ms = (time.perf_counter() - start_time) * 1000.0
        status_code = response.status_code
        severity = "INFO" if status_code < 400 else ("WARNING" if status_code < 500 else "ERROR")

        # Sanitize log (never log body, credentials, passwords, or tokens)
        timestamp = datetime.now(timezone.utc).isoformat()
        log_msg = (
            f"[{timestamp}] [{severity}] [request_id={req_id}] "
            f"{request.method} {request.url.path} -> {status_code} "
            f"duration={duration_ms:.2f}ms"
        )
        if severity == "ERROR":
            logger.error(log_msg)
        elif severity == "WARNING":
            logger.warning(log_msg)
        else:
            logger.info(log_msg)

        response.headers["X-Request-ID"] = req_id
        return response

app.add_middleware(ProductionLoggingMiddleware)

# ─── CORS Middleware ──────────────────────────────────────────
if isinstance(settings.ALLOWED_ORIGINS, list):
    allowed_origins = settings.ALLOWED_ORIGINS
elif isinstance(settings.ALLOWED_ORIGINS, str):
    allowed_origins = [o.strip() for o in settings.ALLOWED_ORIGINS.split(",") if o.strip()]
else:
    allowed_origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ─────────────────────────────────────────────────
API_PREFIX = "/api/v1"

app.include_router(auth_router.router, prefix=API_PREFIX, tags=["Auth"])
app.include_router(departments.router, prefix=API_PREFIX, tags=["Departments"])
app.include_router(programs.router, prefix=API_PREFIX, tags=["Programs"])
app.include_router(sections.router, prefix=API_PREFIX, tags=["Sections"])
app.include_router(rooms.router, prefix=API_PREFIX, tags=["Rooms"])
app.include_router(subjects.router, prefix=API_PREFIX, tags=["Subjects"])
app.include_router(faculty.router, prefix=API_PREFIX, tags=["Faculty"])
app.include_router(timetable.router, prefix=API_PREFIX, tags=["Timetable"])
app.include_router(search.router, prefix=API_PREFIX, tags=["Search"])
app.include_router(analytics.router, prefix=API_PREFIX, tags=["Analytics"])
app.include_router(notifications.router, prefix=API_PREFIX, tags=["Notifications"])
app.include_router(attendance.router, prefix=API_PREFIX, tags=["Attendance"])
app.include_router(audit.router, prefix=API_PREFIX, tags=["Audit"])
app.include_router(export_data.router, prefix=API_PREFIX, tags=["Export"])
app.include_router(import_data.router, prefix=API_PREFIX, tags=["Import"])


# ─── Health & Readiness Probes ────────────────────────────────
@app.get("/health", tags=["Health"])
async def health():
    """
    Liveness probe: Confirms application process is running and responsive.
    """
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": getattr(settings, "ENVIRONMENT", "production"),
    }


@app.get("/ready", tags=["Health"])
async def ready():
    """
    Readiness probe: Confirms application process is running,
    required modules are loaded, and verifies database connectivity safely.
    Returns safe telemetry without exposing connection strings or secret credentials.
    """
    db_status = "connected"
    try:
        from app.core.supabase_client import get_rest_client
        rest = get_rest_client()
        result = await rest.health()
        res_status = result.get("status", "unknown")
        if res_status not in ("ok", "connected", "healthy"):
            db_status = res_status
    except Exception:
        db_status = "offline_fallback"

    is_ready = db_status in ("ok", "connected", "healthy", "offline_fallback")
    return {
        "status": "ready" if is_ready else "degraded",
        "database": db_status,
        "engine": "available",
        "version": settings.APP_VERSION,
        "environment": getattr(settings, "ENVIRONMENT", "production"),
    }


@app.get("/health/db", tags=["Health"])
async def health_db():
    """Live Supabase PostgreSQL connection check."""
    result = await check_db_connection()
    return result


@app.get("/docs", include_in_schema=False)
async def docs_redirect():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/api/docs")


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": f"{settings.APP_NAME} API is running.",
        "version": settings.APP_VERSION,
        "docs": "/api/docs",
        "environment": getattr(settings, "ENVIRONMENT", "production"),
    }

