"""Timetable API — Powered by ATT 2.0 Intelligent Timetable Engine"""
import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.core.supabase_client import get_rest_client, SupabaseREST
from app.core.security import get_current_user, require_admin, require_hod_or_above
from app.services.timetable_engine import (
    TimetableEngine, GenerationConfig, GenerationMode, TimetableValidator,
    InputDataLoader, Assignment, RoomInfo, TimeSlotInfo, FacultyInfo, SectionInfo, SubjectInfo,
    RoomTier
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/timetable")


class GenerateRequest(BaseModel):
    academic_year: str = "2026-27"
    semester: int = 1
    department_id: Optional[str] = None
    course_name: Optional[str] = None
    section_ids: Optional[List[str]] = None
    label: Optional[str] = None
    population_size: Optional[int] = 50
    generations: Optional[int] = 150
    max_continuous_faculty_classes: Optional[int] = 3
    enable_ga_optimization: Optional[bool] = True
    enable_dynamic_lcv: Optional[bool] = False
    enable_adaptive_mutation: Optional[bool] = True
    enable_local_search: Optional[bool] = True
    local_search_iterations: Optional[int] = 100
    early_stopping_patience: Optional[int] = 20
    filter_room_tier: Optional[str] = None
    seed: Optional[int] = 42
    timeout_seconds: Optional[float] = 45.0

    class Config:
        extra = "allow"


class RepairRequest(BaseModel):
    version_id: Optional[str] = None
    locked_assignment_ids: Optional[List[str]] = None
    broken_assignment_ids: Optional[List[str]] = None
    entries: Optional[List[Dict[str, Any]]] = None
    academic_year: Optional[str] = "2026-27"
    semester: Optional[int] = 1
    enable_local_search: Optional[bool] = True
    timeout_seconds: Optional[float] = 30.0

    class Config:
        extra = "allow"


class EntryMove(BaseModel):
    day: str
    time_slot_id: str
    room_id: Optional[str] = None


class ValidateRequest(BaseModel):
    version_id: Optional[str] = None
    entries: Optional[List[Dict[str, Any]]] = None


class RejectRequest(BaseModel):
    reason: str


class WorkflowRequest(BaseModel):
    notes: Optional[str] = None


@router.post("/generate")
async def generate_timetable(
    data: GenerateRequest,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_admin),
):
    """Generates an optimized, conflict-free timetable using the hybrid CSP + Genetic Algorithm engine."""
    label_text = data.label or (
        f"{data.course_name} (Sem {data.semester})" if data.course_name else f"Autumn {data.academic_year} Timetable"
    )
    user_id = current_user.get("id", "00000000-0000-0000-0000-000000000001")

    # 1. Initialize Loader and Engine
    loader = InputDataLoader()
    engine = TimetableEngine()

    config = GenerationConfig(
        mode=GenerationMode.FULL if not data.department_id else GenerationMode.DEPARTMENT,
        academic_year=data.academic_year,
        semester=data.semester,
        department_id=data.department_id,
        section_ids=data.section_ids,
        population_size=data.population_size or 50,
        generations=data.generations or 150,
        max_consecutive_faculty_hours=data.max_continuous_faculty_classes or 3,
        enable_ga_optimization=data.enable_ga_optimization if data.enable_ga_optimization is not None else True,
        enable_dynamic_lcv=data.enable_dynamic_lcv if data.enable_dynamic_lcv is not None else False,
        enable_adaptive_mutation=data.enable_adaptive_mutation if data.enable_adaptive_mutation is not None else True,
        enable_local_search=data.enable_local_search if data.enable_local_search is not None else True,
        local_search_iterations=data.local_search_iterations or 100,
        early_stopping_patience=data.early_stopping_patience or 20,
        filter_room_tier=RoomTier(data.filter_room_tier) if data.filter_room_tier else None,
        seed=data.seed if data.seed is not None else 42,
        timeout_seconds=data.timeout_seconds or 45.0,
    )

    # 2. Try loading from database first, fallback to verified CSV dataset
    try:
        custom_data = await loader.load_from_supabase_rest(
            db,
            academic_year=data.academic_year,
            semester=data.semester,
            department_id=data.department_id,
            section_ids=data.section_ids,
        )
        if not custom_data[0]:  # Empty requirements from DB
            logger.info("Database returned 0 requirements, falling back to local validated dataset...")
            custom_data = loader.load_from_csv(
                academic_year=data.academic_year,
                semester=data.semester,
                department_id=data.department_id,
                section_ids=data.section_ids,
            )
    except Exception as e:
        logger.warning(f"Error loading from DB, using verified CSV baseline: {e}")
        custom_data = loader.load_from_csv(
            academic_year=data.academic_year,
            semester=data.semester,
            department_id=data.department_id,
            section_ids=data.section_ids,
        )

    # 3. Run Intelligent Timetable Engine
    result = engine.generate(config, custom_data=custom_data)

    if not result.success and not result.assignments:
        raise HTTPException(
            status_code=422,
            detail={
                "message": result.message,
                "diagnostics": result.diagnostics,
            }
        )

    # 4. Save Version to Database
    version = await db.insert(
        "timetable_versions",
        {
            "academic_year": data.academic_year,
            "semester": data.semester,
            "status": "published" if result.success else "draft",
            "fitness_score": float(result.fitness_score),
            "label": label_text,
            "generated_by": user_id,
            "generation_params": {
                "population_size": config.population_size,
                "generations": config.generations,
                "nodes_explored": result.nodes_explored,
                "backtracks": result.backtracks,
                "execution_time_seconds": result.execution_time_seconds,
            },
        },
    )

    version_id = version.get("id") if isinstance(version, dict) else None
    if not version_id:
        vers = await db.select("timetable_versions", select="id", order="created_at.desc", limit=1)
        if vers:
            version_id = vers[0].get("id")

    # 5. Insert Entries
    entries: List[Dict[str, Any]] = []
    if version_id:
        for a in result.assignments:
            if a.is_placed():
                entries.append({
                    "version_id": version_id,
                    "section_id": a.section_id,
                    "subject_id": a.subject_id,
                    "faculty_id": a.faculty_id,
                    "room_id": a.room_id,
                    "time_slot_id": a.time_slot_id,
                    "day": a.day,
                    "is_lab_session": a.is_lab,
                })

        for i in range(0, len(entries), 40):
            try:
                await db.insert("timetable_entries", entries[i:i+40], single=False)
            except Exception as e:
                logger.error(f"Failed inserting timetable entry batch: {e}")

        # 6. Save Conflicts if any
        if result.validation_report and result.validation_report.violations:
            conflict_records = []
            for v in result.validation_report.violations:
                if v.severity.value == "HARD":
                    conflict_records.append({
                        "version_id": version_id,
                        "conflict_type": v.code.value,
                        "description": v.message,
                        "day": v.day,
                        "time_slot_id": v.time_slot_id,
                        "severity": "critical",
                    })
            if conflict_records:
                try:
                    await db.insert("conflicts", conflict_records[:50], single=False)
                except Exception as e:
                    logger.warning(f"Could not persist conflict records: {e}")

    return {
        "success": result.success,
        "version_id": version_id,
        "fitness_score": float(result.fitness_score),
        "pipeline": result.pipeline,
        "metrics": result.metrics.to_dict() if result.metrics else None,
        "total_slots": len(entries),
        "nodes_explored": result.nodes_explored,
        "backtracks": result.backtracks,
        "execution_time_seconds": result.execution_time_seconds,
        "message": result.message,
        "diagnostics": result.diagnostics,
        "validation": result.validation_report.to_dict() if result.validation_report else None,
    }


@router.post("/repair")
async def repair_timetable(
    data: RepairRequest,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_admin),
):
    """Partially repairs an existing timetable or set of entries while preserving locked sessions."""
    loader = InputDataLoader()
    engine = TimetableEngine()

    assignments: List[Assignment] = []
    version_id = data.version_id
    entries_list = []

    if version_id:
        entries_list = await db.select("timetable_entries", select="*", filters={"version_id": version_id})
        for e in (entries_list or []):
            assignments.append(Assignment(
                assignment_id=e.get("id", ""),
                section_id=e.get("section_id", ""),
                faculty_id=e.get("faculty_id", ""),
                subject_id=e.get("subject_id", ""),
                subject_type="laboratory" if e.get("is_lab_session") else "theory",
                hours_per_week=e.get("hours_per_week", 3),
                day=e.get("day"),
                time_slot_id=e.get("time_slot_id"),
                room_id=e.get("room_id"),
                is_lab=bool(e.get("is_lab_session", False)),
                lab_duration=e.get("lab_duration", 2 if e.get("is_lab_session") else 1),
            ))
    elif data.entries:
        for e in data.entries:
            assignments.append(Assignment(
                assignment_id=e.get("assignment_id") or e.get("id", ""),
                section_id=e.get("section_id", ""),
                faculty_id=e.get("faculty_id", ""),
                subject_id=e.get("subject_id", ""),
                subject_type=e.get("subject_type", "theory"),
                hours_per_week=e.get("hours_per_week", 3),
                day=e.get("day"),
                time_slot_id=e.get("time_slot_id"),
                room_id=e.get("room_id"),
                is_lab=bool(e.get("is_lab", False)),
                lab_duration=e.get("lab_duration", 2 if e.get("is_lab") else 1),
            ))
    else:
        raise HTTPException(status_code=400, detail="Must provide either version_id or entries list to repair.")

    if not assignments:
        raise HTTPException(status_code=400, detail="No assignments found to repair.")

    # Load institutional context
    try:
        custom_data = await loader.load_from_supabase_rest(
            db,
            academic_year=data.academic_year or "2026-27",
            semester=data.semester or 1,
        )
        if not custom_data[0]:
            custom_data = loader.load_from_csv(
                academic_year=data.academic_year or "2026-27",
                semester=data.semester or 1,
            )
    except Exception as e:
        logger.warning(f"Error loading from DB, using verified CSV baseline: {e}")
        custom_data = loader.load_from_csv(
            academic_year=data.academic_year or "2026-27",
            semester=data.semester or 1,
        )

    config = GenerationConfig(
        academic_year=data.academic_year or "2026-27",
        semester=data.semester or 1,
        enable_local_search=data.enable_local_search if data.enable_local_search is not None else True,
        timeout_seconds=data.timeout_seconds or 30.0,
    )

    locked_ids = set(data.locked_assignment_ids or [])
    broken_ids = set(data.broken_assignment_ids or [])

    result = engine.repair(
        current_assignments=assignments,
        locked_assignment_ids=locked_ids,
        broken_assignment_ids=broken_ids,
        config=config,
        custom_data=custom_data,
    )

    # If successful and version_id provided, update modified entries
    if result.success and version_id:
        assignment_map = {a.assignment_id: a for a in result.assignments if a.assignment_id}
        for orig in (entries_list or []):
            eid = orig.get("id")
            if eid and eid in assignment_map:
                rep = assignment_map[eid]
                if rep.day != orig.get("day") or rep.time_slot_id != orig.get("time_slot_id") or rep.room_id != orig.get("room_id"):
                    try:
                        await db.update(
                            "timetable_entries",
                            {"day": rep.day, "time_slot_id": rep.time_slot_id, "room_id": rep.room_id},
                            {"id": eid}
                        )
                    except Exception as err:
                        logger.error(f"Failed updating repaired entry {eid}: {err}")

        # Update version fitness
        try:
            await db.update(
                "timetable_versions",
                {
                    "fitness_score": float(result.fitness_score),
                    "status": "published" if result.success else "draft",
                },
                {"id": version_id}
            )
        except Exception as err:
            logger.warning(f"Could not update version status: {err}")

    return {
        "success": result.success,
        "version_id": version_id,
        "fitness_score": float(result.fitness_score),
        "pipeline": result.pipeline,
        "metrics": result.metrics.to_dict() if result.metrics else None,
        "message": result.message,
        "diagnostics": result.diagnostics,
        "validation": result.validation_report.to_dict() if result.validation_report else None,
    }


@router.post("/validate")
async def validate_timetable(
    data: ValidateRequest,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    """Independently audits a timetable version or proposed entry set against all H1–H20 and S1–S14 rules."""
    loader = InputDataLoader()
    _, rooms, time_slots, faculties, sections, subjects = loader.load_from_csv()

    validator = TimetableValidator(rooms, time_slots, faculties, sections, subjects)

    assignments: List[Assignment] = []
    if data.version_id:
        entries = await db.select("timetable_entries", select="*", filters={"version_id": data.version_id})
        for e in (entries or []):
            assignments.append(Assignment(
                assignment_id=e.get("id", ""),
                section_id=e.get("section_id", ""),
                faculty_id=e.get("faculty_id", ""),
                subject_id=e.get("subject_id", ""),
                subject_type="laboratory" if e.get("is_lab_session") else "theory",
                hours_per_week=3,
                day=e.get("day"),
                time_slot_id=e.get("time_slot_id"),
                room_id=e.get("room_id"),
                is_lab=e.get("is_lab_session", False),
            ))
    elif data.entries:
        for e in data.entries:
            assignments.append(Assignment(
                assignment_id=e.get("assignment_id") or e.get("id", ""),
                section_id=e.get("section_id", ""),
                faculty_id=e.get("faculty_id", ""),
                subject_id=e.get("subject_id", ""),
                subject_type=e.get("subject_type", "theory"),
                hours_per_week=e.get("hours_per_week", 3),
                day=e.get("day"),
                time_slot_id=e.get("time_slot_id"),
                room_id=e.get("room_id"),
                is_lab=e.get("is_lab", False),
            ))
    else:
        raise HTTPException(status_code=400, detail="Must provide either version_id or entries list.")

    report = validator.validate(assignments)
    return report.to_dict()


@router.get("/versions")
async def list_versions(
    academic_year: Optional[str] = None,
    semester: Optional[int] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    filters: dict = {}
    if academic_year:
        filters["academic_year"] = academic_year
    if semester:
        filters["semester"] = semester
    return await db.select(
        "timetable_versions",
        select="*",
        filters=filters if filters else None,
        order="created_at.desc",
    )


@router.get("/versions/{version_id}/entries")
async def get_entries(
    version_id: str,
    section_id: Optional[str] = None,
    faculty_id: Optional[str] = None,
    room_id: Optional[str] = None,
    day: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    """Returns timetable entries enriched with room, subject, faculty, and section details."""
    filters: dict = {"version_id": version_id}
    if section_id:
        filters["section_id"] = section_id
    if faculty_id:
        filters["faculty_id"] = faculty_id
    if room_id:
        filters["room_id"] = room_id
    if day:
        filters["day"] = day

    entries = await db.select("timetable_entries", select="*", filters=filters)

    # Enrich entries with entity metadata for frontend display
    if entries:
        rooms = await db.select("rooms", select="id,name,code,capacity,floor,room_type")
        subjects = await db.select("subjects", select="id,name,code,subject_type")
        faculties = await db.select("profiles", select="id,name")
        sections = await db.select("sections", select="id,name")

        room_map = {r["id"]: r for r in (rooms or [])}
        subject_map = {s["id"]: s for s in (subjects or [])}
        faculty_map = {f["id"]: f for f in (faculties or [])}
        section_map = {sec["id"]: sec for sec in (sections or [])}

        for e in entries:
            rid = e.get("room_id")
            sid = e.get("subject_id")
            fid = e.get("faculty_id")
            sec_id = e.get("section_id")

            if rid and rid in room_map:
                e["room_code"] = room_map[rid].get("code")
                e["room_name"] = room_map[rid].get("name")
            if sid and sid in subject_map:
                e["subject_code"] = subject_map[sid].get("code")
                e["subject_name"] = subject_map[sid].get("name")
            if fid and fid in faculty_map:
                e["faculty_name"] = faculty_map[fid].get("name")
            if sec_id and sec_id in section_map:
                e["section_name"] = section_map[sec_id].get("name")

    return entries


@router.patch("/entries/{entry_id}/move")
async def move_entry(
    entry_id: str,
    data: EntryMove,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_admin),
):
    # Check version status before permitting manual mutation
    entries = await db.select("timetable_entries", select="version_id", filters={"id": entry_id})
    if entries:
        vid = entries[0].get("version_id") if isinstance(entries, list) else entries.get("version_id")
        if vid:
            versions = await db.select("timetable_versions", select="status", filters={"id": vid})
            if versions:
                v_status = (versions[0].get("status") if isinstance(versions, list) else versions.get("status")) or "draft"
                if v_status in ("published", "archived"):
                    raise HTTPException(
                        status_code=400,
                        detail=f"Cannot modify timetable sessions in '{v_status}' status. Create a draft revision first."
                    )

    payload = {"day": data.day, "time_slot_id": data.time_slot_id}
    if data.room_id:
        payload["room_id"] = data.room_id
    return await db.update("timetable_entries", payload, {"id": entry_id})


@router.patch("/versions/{version_id}/submit")
async def submit_version(
    version_id: str,
    data: Optional[WorkflowRequest] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_admin),
):
    """Transitions draft or rejected timetable to submitted for HOD/Dean audit."""
    versions = await db.select("timetable_versions", select="status", filters={"id": version_id})
    if not versions:
        raise HTTPException(status_code=404, detail="Timetable version not found.")
    curr_status = (versions[0].get("status") if isinstance(versions, list) else versions.get("status")) or "draft"
    if curr_status not in ("draft", "rejected"):
        raise HTTPException(status_code=400, detail=f"Cannot submit timetable in '{curr_status}' state. Must be 'draft' or 'rejected'.")

    return await db.update("timetable_versions", {
        "status": "submitted",
        "submitted_at": "NOW()",
        "updated_at": "NOW()"
    }, {"id": version_id})


@router.patch("/versions/{version_id}/review")
async def review_version(
    version_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_hod_or_above),
):
    """Marks a submitted timetable as under review by HOD or Academic Dean."""
    versions = await db.select("timetable_versions", select="status", filters={"id": version_id})
    if not versions:
        raise HTTPException(status_code=404, detail="Timetable version not found.")
    curr_status = (versions[0].get("status") if isinstance(versions, list) else versions.get("status")) or "draft"
    if curr_status != "submitted":
        raise HTTPException(status_code=400, detail=f"Cannot review timetable in '{curr_status}' state. Must be 'submitted'.")

    return await db.update("timetable_versions", {
        "status": "under_review",
        "updated_at": "NOW()"
    }, {"id": version_id})


@router.patch("/versions/{version_id}/approve")
async def approve_version(
    version_id: str,
    data: Optional[WorkflowRequest] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_hod_or_above),
):
    """Formally approves a submitted or under-review timetable."""
    versions = await db.select("timetable_versions", select="status", filters={"id": version_id})
    if not versions:
        raise HTTPException(status_code=404, detail="Timetable version not found.")
    curr_status = (versions[0].get("status") if isinstance(versions, list) else versions.get("status")) or "draft"
    if curr_status not in ("submitted", "under_review", "draft"):
        raise HTTPException(status_code=400, detail=f"Cannot approve timetable in '{curr_status}' state. Must be submitted or under review.")

    return await db.update("timetable_versions", {
        "status": "approved",
        "approved_by": current_user.get("id"),
        "approved_at": "NOW()",
        "updated_at": "NOW()"
    }, {"id": version_id})


@router.patch("/versions/{version_id}/reject")
async def reject_version(
    version_id: str,
    data: RejectRequest,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_hod_or_above),
):
    """Rejects timetable with mandatory justification for revision."""
    if not data.reason or not data.reason.strip():
        raise HTTPException(status_code=400, detail="Rejection reason is required.")
    versions = await db.select("timetable_versions", select="status", filters={"id": version_id})
    if not versions:
        raise HTTPException(status_code=404, detail="Timetable version not found.")
    curr_status = (versions[0].get("status") if isinstance(versions, list) else versions.get("status")) or "draft"
    if curr_status not in ("submitted", "under_review"):
        raise HTTPException(status_code=400, detail=f"Cannot reject timetable in '{curr_status}' state. Must be submitted or under review.")

    return await db.update("timetable_versions", {
        "status": "rejected",
        "rejection_reason": data.reason.strip(),
        "updated_at": "NOW()"
    }, {"id": version_id})


@router.patch("/versions/{version_id}/publish")
async def publish_version(
    version_id: str,
    force: bool = False,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_admin),
):
    """Publishes an approved timetable version to the institution."""
    versions = await db.select("timetable_versions", select="status", filters={"id": version_id})
    if not versions:
        raise HTTPException(status_code=404, detail="Timetable version not found.")
    curr_status = (versions[0].get("status") if isinstance(versions, list) else versions.get("status")) or "draft"
    if not force and curr_status != "approved":
        raise HTTPException(
            status_code=400,
            detail=f"Cannot publish timetable in '{curr_status}' state. Must be formally 'approved' first (or set force=True)."
        )

    return await db.update("timetable_versions", {
        "status": "published",
        "published_at": "NOW()",
        "updated_at": "NOW()"
    }, {"id": version_id})


@router.patch("/versions/{version_id}/archive")
async def archive_version(
    version_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(require_admin),
):
    """Archives a published timetable version when superseded."""
    versions = await db.select("timetable_versions", select="status", filters={"id": version_id})
    if not versions:
        raise HTTPException(status_code=404, detail="Timetable version not found.")
    curr_status = (versions[0].get("status") if isinstance(versions, list) else versions.get("status")) or "draft"
    if curr_status not in ("published", "draft"):
        raise HTTPException(status_code=400, detail=f"Cannot archive timetable in '{curr_status}' state.")

    return await db.update("timetable_versions", {
        "status": "archived",
        "updated_at": "NOW()"
    }, {"id": version_id})


@router.get("/versions/{version_id}/conflicts")
async def get_conflicts(
    version_id: str,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    return await db.select("conflicts", select="*", filters={"version_id": version_id})


@router.get("/faculty/{faculty_id}/weekly")
async def faculty_weekly_timetable(
    faculty_id: str,
    academic_year: Optional[str] = None,
    db: SupabaseREST = Depends(get_rest_client),
    current_user: dict = Depends(get_current_user),
):
    return await db.select(
        "timetable_entries",
        select="*",
        filters={"faculty_id": faculty_id},
    )
