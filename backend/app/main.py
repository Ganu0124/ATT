"""
ATT System - FastAPI Main Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import os

from app.core.config import settings
from app.core.database import engine, Base
from app.models import models, profile  # register all models

# API Routers
from app.api.v1 import (
    timetable, search, analytics, auth as auth_router,
    departments, programs, sections, rooms, subjects,
    faculty, export_data, import_data, notifications,
    attendance, audit,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables if they don't exist (dev only)
    if settings.DEBUG:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown: clean up resources
    await engine.dispose()


# ─── App Instance ─────────────────────────────────────────────
app = FastAPI(
    title="ATT System API",
    description="AI-Powered Automatic Timetable Management System",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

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


# ─── Health Check ─────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "version": "1.0.0"}


@app.get("/", tags=["Root"])
async def root():
    return {"message": "ATT System API is running. See /api/docs for documentation."}
