"""
Timetable Generator Orchestrator

Combines CSP + Genetic Algorithm to produce an optimized,
conflict-free timetable.
"""
import logging
from typing import Dict, List, Optional, Set
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import uuid

from app.core.ai.csp_solver import CSPSolver, Assignment
from app.core.ai.genetic_algorithm import GeneticAlgorithm
from app.models.models import (
    SubjectAssignment, Section, Room, TimeSlot, TimetableVersion,
    TimetableEntry, Conflict, FacultyAvailability, FacultyDetail,
    ConflictType, TimetableStatus, DayOfWeek
)
from app.models.profile import Profile

logger = logging.getLogger(__name__)


class TimetableGeneratorError(Exception):
    pass


class TimetableGenerator:
    """
    Orchestrates the CSP + GA timetable generation pipeline.
    """

    def __init__(
        self,
        db: AsyncSession,
        population_size: int = 50,
        generations: int = 200,
        academic_year: str = "2026-27",
        semester: int = 1,
        section_ids: Optional[List[str]] = None,
        label: str = "Auto-Generated",
        generated_by: Optional[str] = None,
    ):
        self.db = db
        self.population_size = population_size
        self.generations = generations
        self.academic_year = academic_year
        self.semester = semester
        self.section_ids = section_ids
        self.label = label
        self.generated_by = generated_by

    async def generate(self) -> TimetableVersion:
        """Run the full generation pipeline"""
        logger.info("TimetableGenerator: Starting generation...")

        # 1. Load data
        subject_assignments = await self._load_subject_assignments()
        time_slots = await self._load_time_slots()
        rooms = await self._load_rooms()
        faculty_availability = await self._load_faculty_availability()
        faculty_max_hours = await self._load_faculty_max_hours()
        section_strengths = await self._load_section_strengths()

        if not subject_assignments:
            raise TimetableGeneratorError("No subject assignments found for the given criteria")

        # 2. Prepare assignments for CSP
        csp_assignments = self._prepare_assignments(subject_assignments)

        # 3. Run CSP solver
        logger.info(f"Running CSP solver for {len(csp_assignments)} assignments...")
        csp = CSPSolver(
            assignments=csp_assignments,
            time_slots=time_slots,
            rooms=rooms,
            faculty_availability=faculty_availability,
            section_strengths=section_strengths,
        )
        initial_solution = csp.solve()
        if not initial_solution:
            raise TimetableGeneratorError("CSP solver could not find a feasible solution")

        logger.info(f"CSP: Placed {len([a for a in initial_solution if a.day])}/{len(initial_solution)} assignments")

        # 4. Run Genetic Algorithm
        logger.info(f"Running Genetic Algorithm: pop={self.population_size}, gen={self.generations}...")
        ga = GeneticAlgorithm(
            population_size=self.population_size,
            generations=self.generations,
        )
        optimized_genes, fitness_score = ga.run(
            initial_assignments=initial_solution,
            time_slots=time_slots,
            rooms=rooms,
            faculty_availability=faculty_availability,
            faculty_max_hours=faculty_max_hours,
            section_strengths=section_strengths,
        )

        # 5. Save to database
        version = await self._save_timetable(optimized_genes, fitness_score)

        # 6. Detect conflicts
        await self._detect_and_save_conflicts(version.id, optimized_genes)

        logger.info(f"Generation complete! Version ID: {version.id}, Fitness: {fitness_score:.2f}")
        return version

    async def _load_subject_assignments(self) -> List[SubjectAssignment]:
        query = select(SubjectAssignment).where(
            and_(
                SubjectAssignment.academic_year == self.academic_year,
                SubjectAssignment.semester == self.semester,
                SubjectAssignment.is_active == True,
            )
        )
        if self.section_ids:
            query = query.where(SubjectAssignment.section_id.in_(self.section_ids))
        result = await self.db.execute(query)
        return result.scalars().all()

    async def _load_time_slots(self) -> List[dict]:
        result = await self.db.execute(
            select(TimeSlot).where(TimeSlot.is_active == True).order_by(TimeSlot.slot_number)
        )
        slots = result.scalars().all()
        return [
            {"id": str(s.id), "slot_number": s.slot_number, "label": s.label,
             "start_time": s.start_time, "end_time": s.end_time, "is_break": s.is_break}
            for s in slots
        ]

    async def _load_rooms(self) -> List[dict]:
        result = await self.db.execute(select(Room).where(Room.is_active == True))
        rooms = result.scalars().all()
        return [
            {"id": str(r.id), "name": r.name, "capacity": r.capacity,
             "room_type": r.room_type.value if r.room_type else "classroom"}
            for r in rooms
        ]

    async def _load_faculty_availability(self) -> Dict[str, Dict[str, Set[str]]]:
        result = await self.db.execute(select(FacultyAvailability))
        avail_records = result.scalars().all()
        availability: Dict[str, Dict[str, Set[str]]] = {}
        for a in avail_records:
            fid = str(a.faculty_id)
            if fid not in availability:
                availability[fid] = {}
            day = a.day.value if hasattr(a.day, 'value') else str(a.day)
            if day not in availability[fid]:
                availability[fid][day] = set()
            if a.is_available:
                availability[fid][day].add(str(a.time_slot_id))
        return availability

    async def _load_faculty_max_hours(self) -> Dict[str, int]:
        result = await self.db.execute(select(FacultyDetail))
        details = result.scalars().all()
        return {str(d.profile_id): d.max_hours_per_week for d in details}

    async def _load_section_strengths(self) -> Dict[str, int]:
        result = await self.db.execute(select(Section).where(Section.is_active == True))
        sections = result.scalars().all()
        return {str(s.id): s.strength for s in sections}

    def _prepare_assignments(self, db_assignments: List[SubjectAssignment]) -> List[Assignment]:
        """Convert DB subject assignments to CSP Assignment objects with 2-hour continuous lab pairing"""
        csp_assignments = []
        for sa in db_assignments:
            hours = getattr(sa.subject, 'hours_per_week', 3) if hasattr(sa, 'subject') and sa.subject else 3
            subject_type = "theory"
            if hasattr(sa, 'subject') and sa.subject:
                subject_type = sa.subject.subject_type.value if sa.subject.subject_type else "theory"
                hours = sa.subject.hours_per_week

            is_lab = (subject_type == "laboratory")

            if is_lab:
                # Group laboratory into 2-hour continuous blocks
                num_blocks = max(1, hours // 2)
                for b_idx in range(num_blocks):
                    block_id = f"lab_{sa.id}_{b_idx}"
                    # 1st hour of 2-hour continuous block
                    csp_assignments.append(Assignment(
                        assignment_id=str(sa.id),
                        section_id=str(sa.section_id),
                        faculty_id=str(sa.faculty_id),
                        subject_id=str(sa.subject_id),
                        subject_type=subject_type,
                        hours_per_week=hours,
                        is_lab=True,
                        lab_block_id=block_id,
                        lab_slot_offset=0,
                    ))
                    # 2nd continuous hour of 2-hour block
                    csp_assignments.append(Assignment(
                        assignment_id=str(sa.id),
                        section_id=str(sa.section_id),
                        faculty_id=str(sa.faculty_id),
                        subject_id=str(sa.subject_id),
                        subject_type=subject_type,
                        hours_per_week=hours,
                        is_lab=True,
                        lab_block_id=block_id,
                        lab_slot_offset=1,
                    ))
                # Any leftover single hour (if odd)
                if hours % 2 != 0:
                    csp_assignments.append(Assignment(
                        assignment_id=str(sa.id),
                        section_id=str(sa.section_id),
                        faculty_id=str(sa.faculty_id),
                        subject_id=str(sa.subject_id),
                        subject_type=subject_type,
                        hours_per_week=hours,
                        is_lab=True,
                        lab_block_id=f"lab_{sa.id}_single",
                        lab_slot_offset=0,
                    ))
            else:
                for i in range(hours):
                    csp_assignments.append(Assignment(
                        assignment_id=str(sa.id),
                        section_id=str(sa.section_id),
                        faculty_id=str(sa.faculty_id),
                        subject_id=str(sa.subject_id),
                        subject_type=subject_type,
                        hours_per_week=hours,
                        is_lab=False,
                    ))

        return csp_assignments

    async def _save_timetable(self, genes: List[Assignment], fitness_score: float) -> TimetableVersion:
        """Create timetable version and entries in the database"""
        from datetime import datetime, timezone

        version = TimetableVersion(
            label=self.label,
            academic_year=self.academic_year,
            semester=self.semester,
            status=TimetableStatus.draft,
            generation_params={
                "population_size": self.population_size,
                "generations": self.generations,
                "lab_continuous_hours": 2,
            },
            fitness_score=fitness_score,
            generated_by=uuid.UUID(self.generated_by) if self.generated_by else None,
            generated_at=datetime.now(timezone.utc),
        )
        self.db.add(version)
        await self.db.flush()

        for gene in genes:
            if not gene.day or not gene.slot_id or not gene.room_id:
                continue
            entry = TimetableEntry(
                version_id=version.id,
                section_id=uuid.UUID(gene.section_id),
                subject_assignment_id=uuid.UUID(gene.assignment_id),
                room_id=uuid.UUID(gene.room_id),
                day=DayOfWeek(gene.day),
                time_slot_id=uuid.UUID(gene.slot_id),
                is_lab_session=gene.is_lab,
                lab_session_group=gene.lab_group,
            )
            self.db.add(entry)

        await self.db.commit()
        await self.db.refresh(version)
        return version

    async def _detect_and_save_conflicts(self, version_id: uuid.UUID, genes: List[Assignment]):
        """Detect remaining conflicts and save them (including 2-hour lab continuity)"""
        placed = [g for g in genes if g.day and g.slot_id and g.room_id]

        # Check faculty conflicts
        faculty_slot: Dict[tuple, list] = {}
        for g in placed:
            key = (g.faculty_id, g.day, g.slot_id)
            if key not in faculty_slot:
                faculty_slot[key] = []
            faculty_slot[key].append(g)

        for key, assignments in faculty_slot.items():
            if len(assignments) > 1:
                conflict = Conflict(
                    version_id=version_id,
                    conflict_type=ConflictType.faculty,
                    description=f"Faculty {assignments[0].faculty_id} has {len(assignments)} classes on {key[1]} at slot {key[2]}",
                )
                self.db.add(conflict)

        # Check room conflicts
        room_slot: Dict[tuple, list] = {}
        for g in placed:
            key = (g.room_id, g.day, g.slot_id)
            if key not in room_slot:
                room_slot[key] = []
            room_slot[key].append(g)

        for key, assignments in room_slot.items():
            if len(assignments) > 1:
                conflict = Conflict(
                    version_id=version_id,
                    conflict_type=ConflictType.room,
                    description=f"Room {assignments[0].room_id} is double-booked on {key[1]} at slot {key[2]}",
                )
                self.db.add(conflict)

        # Check 2-hour lab continuity
        lab_genes_by_block: Dict[str, list] = {}
        for g in placed:
            if g.is_lab and g.lab_block_id:
                if g.lab_block_id not in lab_genes_by_block:
                    lab_genes_by_block[g.lab_block_id] = []
                lab_genes_by_block[g.lab_block_id].append(g)

        for block_id, labs in lab_genes_by_block.items():
            if len(labs) >= 2:
                days = {l.day for l in labs}
                rooms = {l.room_id for l in labs}
                if len(days) > 1 or len(rooms) > 1:
                    conflict = Conflict(
                        version_id=version_id,
                        conflict_type=ConflictType.lab_continuity,
                        description=f"Lab session block {block_id} is split across different days/rooms: {days}, {rooms}",
                    )
                    self.db.add(conflict)

        await self.db.commit()

