"""
Data Models for Timetable Generation Engine
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus
Phase 4: Advanced Optimization, Room Allocation, and Metrics
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple


class GenerationMode(str, Enum):
    FULL = "FULL"
    DEPARTMENT = "DEPARTMENT"
    PROGRAM = "PROGRAM"
    SECTION = "SECTION"
    REPAIR = "REPAIR"


class RoomTier(str, Enum):
    VERIFIED = "VERIFIED"          # Verified institutional records (e.g. Amrita Portal 16 spaces)
    BENCHMARK = "BENCHMARK"        # Academic infrastructure benchmark records (55 spaces)
    SYNTHETIC = "SYNTHETIC"        # Synthetic test data (6 spaces)
    UNVERIFIED = "UNVERIFIED"      # Unverified rooms


class Severity(str, Enum):
    HARD = "HARD"
    SOFT = "SOFT"


class ViolationCode(str, Enum):
    # Hard Constraints H1 - H20
    H1_FACULTY_DOUBLE_BOOKING = "H1_FACULTY_DOUBLE_BOOKING"
    H2_SECTION_DOUBLE_BOOKING = "H2_SECTION_DOUBLE_BOOKING"
    H3_ROOM_DOUBLE_BOOKING = "H3_ROOM_DOUBLE_BOOKING"
    H4_FACULTY_UNAVAILABLE = "H4_FACULTY_UNAVAILABLE"
    H5_FACULTY_ON_LEAVE = "H5_FACULTY_ON_LEAVE"
    H6_ROOM_CAPACITY_EXCEEDED = "H6_ROOM_CAPACITY_EXCEEDED"
    H7_INVALID_ROOM_TYPE = "H7_INVALID_ROOM_TYPE"
    H8_LAB_FACILITY_MISMATCH = "H8_LAB_FACILITY_MISMATCH"
    H9_SUBJECT_HOURS_MISMATCH = "H9_SUBJECT_HOURS_MISMATCH"
    H10_LAB_CONTINUITY_VIOLATION = "H10_LAB_CONTINUITY_VIOLATION"
    H11_WORKING_HOURS_VIOLATION = "H11_WORKING_HOURS_VIOLATION"
    H12_BREAK_PERIOD_CONFLICT = "H12_BREAK_PERIOD_CONFLICT"
    H13_WORKLOAD_EXCEEDED = "H13_WORKLOAD_EXCEEDED"
    H14_INVALID_ASSIGNMENT = "H14_INVALID_ASSIGNMENT"
    H15_ELECTIVE_CONFLICT = "H15_ELECTIVE_CONFLICT"
    H16_INVALID_TIME_SLOT = "H16_INVALID_TIME_SLOT"
    H17_DUPLICATE_SESSION = "H17_DUPLICATE_SESSION"
    H18_ROOM_INACTIVE = "H18_ROOM_INACTIVE"
    H19_DEPT_RESTRICTION_VIOLATION = "H19_DEPT_RESTRICTION_VIOLATION"
    H20_CALENDAR_RESTRICTION = "H20_CALENDAR_RESTRICTION"

    # Soft Constraints S1 - S14
    S1_FACULTY_CONSECUTIVE = "S1_FACULTY_CONSECUTIVE"
    S2_FACULTY_DAILY_BALANCE = "S2_FACULTY_DAILY_BALANCE"
    S3_STUDENT_DAILY_SPREAD = "S3_STUDENT_DAILY_SPREAD"
    S4_STUDENT_IDLE_GAPS = "S4_STUDENT_IDLE_GAPS"
    S5_CORE_SUBJECT_MORNING = "S5_CORE_SUBJECT_MORNING"
    S6_LAB_SESSION_AFTERNOON = "S6_LAB_SESSION_AFTERNOON"
    S7_FACULTY_TIME_PREFERENCE = "S7_FACULTY_TIME_PREFERENCE"
    S8_SECTION_HOME_ROOM = "S8_SECTION_HOME_ROOM"
    S9_FLOOR_TRANSITIONS = "S9_FLOOR_TRANSITIONS"
    S10_SECTION_DAILY_UNIFORMITY = "S10_SECTION_DAILY_UNIFORMITY"
    S11_SATURDAY_LOAD = "S11_SATURDAY_LOAD"
    S12_ROOM_CAPACITY_FIT = "S12_ROOM_CAPACITY_FIT"
    S13_CAMPUS_TRAVEL = "S13_CAMPUS_TRAVEL"
    S14_DIFFICULT_SUBJECT_SPREAD = "S14_DIFFICULT_SUBJECT_SPREAD"


@dataclass
class SubjectInfo:
    id: str
    code: str
    name: str
    department_id: str
    subject_type: str  # theory | laboratory | elective
    hours_per_week: int = 3
    credits: int = 3
    is_core: bool = True
    is_difficult: bool = False
    required_facility: Optional[str] = None  # e.g., 'computer_lab', 'multimedia_lab'


@dataclass
class FacultyInfo:
    id: str
    name: str
    department_id: str
    email: Optional[str] = None
    max_hours_per_week: int = 18
    # availability: day -> set of slot_ids available
    availability: Dict[str, Set[str]] = field(default_factory=dict)
    # leaves: set of (day, slot_id) or dates when faculty is on leave
    leaves: Set[Tuple[str, str]] = field(default_factory=set)
    preferred_days: List[str] = field(default_factory=list)
    preferred_slots: List[str] = field(default_factory=list)


@dataclass
class RoomInfo:
    id: str
    code: str
    name: str
    room_type: str  # classroom | laboratory | seminar_hall | auditorium
    capacity: int = 60
    floor: int = 1  # 0: Ground, 1: 1st, 2: 2nd, 3: 3rd
    building: str = "Block 1"
    department_id: Optional[str] = None
    is_active: bool = True
    facilities: List[str] = field(default_factory=list)  # e.g. ['computers', 'projector', 'audio']
    tier: RoomTier = RoomTier.VERIFIED
    verification_status: str = "Verified"
    is_shared: bool = True


@dataclass
class RoomSuitabilityScore:
    room_id: str
    room_code: str
    total_score: float
    is_eligible: bool
    capacity_score: float = 0.0
    equipment_score: float = 0.0
    department_score: float = 0.0
    floor_score: float = 0.0
    utilization_score: float = 0.0
    disqualification_reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "room_id": self.room_id,
            "room_code": self.room_code,
            "total_score": round(self.total_score, 2),
            "is_eligible": self.is_eligible,
            "capacity_score": round(self.capacity_score, 2),
            "equipment_score": round(self.equipment_score, 2),
            "department_score": round(self.department_score, 2),
            "floor_score": round(self.floor_score, 2),
            "utilization_score": round(self.utilization_score, 2),
            "disqualification_reason": self.disqualification_reason,
        }


@dataclass
class SectionInfo:
    id: str
    name: str
    department_id: str
    program_id: Optional[str] = None
    semester: int = 1
    academic_year: str = "2026-27"
    strength: int = 60
    home_room_id: Optional[str] = None


@dataclass
class TimeSlotInfo:
    id: str
    slot_number: int
    label: str
    start_time: str
    end_time: str
    is_break: bool = False
    day: Optional[str] = None


@dataclass
class SessionRequirement:
    """Represents an atomic teaching unit required by a subject assignment"""
    session_id: str
    assignment_id: str
    section_id: str
    faculty_id: str
    subject_id: str
    subject_type: str
    hours_per_week: int
    is_lab: bool = False
    lab_block_id: Optional[str] = None
    lab_slot_offset: int = 0  # 0 = 1st hour, 1 = 2nd hour, 2 = 3rd hour
    lab_duration: int = 2     # Configurable lab duration (2h, 3h, 4h)
    elective_group_id: Optional[str] = None
    is_locked: bool = False
    locked_day: Optional[str] = None
    locked_slot_id: Optional[str] = None
    locked_room_id: Optional[str] = None


@dataclass
class Assignment:
    """A scheduled session in the timetable"""
    assignment_id: str
    section_id: str
    faculty_id: str
    subject_id: str
    subject_type: str
    hours_per_week: int
    day: Optional[str] = None
    time_slot_id: Optional[str] = None
    room_id: Optional[str] = None
    room_code: Optional[str] = None
    room_name: Optional[str] = None
    is_lab: bool = False
    lab_block_id: Optional[str] = None
    lab_slot_offset: int = 0
    lab_duration: int = 2
    elective_group_id: Optional[str] = None
    is_locked: bool = False

    def is_placed() -> bool:
        pass

    def is_placed(self) -> bool:
        return bool(self.day and self.time_slot_id and self.room_id)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "assignment_id": self.assignment_id,
            "section_id": self.section_id,
            "faculty_id": self.faculty_id,
            "subject_id": self.subject_id,
            "subject_type": self.subject_type,
            "hours_per_week": self.hours_per_week,
            "day": self.day,
            "time_slot_id": self.time_slot_id,
            "room_id": self.room_id,
            "room_code": self.room_code,
            "room_name": self.room_name,
            "is_lab": self.is_lab,
            "lab_block_id": self.lab_block_id,
            "lab_slot_offset": self.lab_slot_offset,
            "lab_duration": self.lab_duration,
            "elective_group_id": self.elective_group_id,
            "is_locked": self.is_locked,
        }


@dataclass
class ConstraintViolation:
    code: ViolationCode
    severity: Severity
    message: str
    entity_type: str  # faculty | section | room | subject
    entity_id: str
    day: Optional[str] = None
    time_slot_id: Optional[str] = None
    details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "code": self.code.value if hasattr(self.code, "value") else str(self.code),
            "severity": self.severity.value if hasattr(self.severity, "value") else str(self.severity),
            "message": self.message,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "day": self.day,
            "time_slot_id": self.time_slot_id,
            "details": self.details,
        }


@dataclass
class ValidationReport:
    is_valid: bool
    total_assignments: int
    placed_assignments: int
    hard_violation_count: int
    soft_violation_count: int
    fitness_score: float  # 0.0 - 100.0
    violations: List[ConstraintViolation] = field(default_factory=list)
    penalty_breakdown: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "total_assignments": self.total_assignments,
            "placed_assignments": self.placed_assignments,
            "hard_violation_count": self.hard_violation_count,
            "soft_violation_count": self.soft_violation_count,
            "fitness_score": round(self.fitness_score, 2),
            "violations": [v.to_dict() for v in self.violations],
            "penalty_breakdown": {k: round(v, 2) for k, v in self.penalty_breakdown.items()},
        }


@dataclass
class OptimizationMetrics:
    """12 Standardized Mathematical Optimization Metrics for Timetable Schedules"""
    hard_violations_count: int = 0
    soft_fitness_score: float = 0.0
    room_utilization_percent: float = 0.0
    lab_utilization_percent: float = 0.0
    faculty_workload_variance: float = 0.0
    section_gap_score: int = 0
    faculty_gap_score: int = 0
    daily_workload_balance: float = 0.0
    room_movement_count: int = 0
    unscheduled_session_count: int = 0
    execution_time_seconds: float = 0.0
    repair_perturbation_count: int = 0
    sessions_moved: int = 0
    rooms_changed: int = 0
    affected_sections_count: int = 0
    population_diversity: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "hard_violations_count": self.hard_violations_count,
            "soft_fitness_score": round(self.soft_fitness_score, 2),
            "room_utilization_percent": round(self.room_utilization_percent, 2),
            "lab_utilization_percent": round(self.lab_utilization_percent, 2),
            "faculty_workload_variance": round(self.faculty_workload_variance, 3),
            "section_gap_score": self.section_gap_score,
            "faculty_gap_score": self.faculty_gap_score,
            "daily_workload_balance": round(self.daily_workload_balance, 2),
            "room_movement_count": self.room_movement_count,
            "unscheduled_session_count": self.unscheduled_session_count,
            "execution_time_seconds": round(self.execution_time_seconds, 3),
            "repair_perturbation_count": self.repair_perturbation_count,
            "sessions_moved": self.sessions_moved,
            "rooms_changed": self.rooms_changed,
            "affected_sections_count": self.affected_sections_count,
            "population_diversity": round(self.population_diversity, 4),
        }


@dataclass
class GenerationConfig:
    mode: GenerationMode = GenerationMode.FULL
    academic_year: str = "2026-27"
    semester: int = 1
    department_id: Optional[str] = None
    section_ids: Optional[List[str]] = None
    population_size: int = 50
    generations: int = 150
    crossover_rate: float = 0.8
    mutation_rate: float = 0.15
    elite_size: int = 5
    max_consecutive_faculty_hours: int = 3
    random_seed: Optional[int] = 42
    seed: Optional[int] = None
    timeout_seconds: float = 60.0
    enable_ga_optimization: bool = True
    enable_dynamic_lcv: bool = True
    enable_adaptive_mutation: bool = True
    enable_local_search: bool = True
    local_search_iterations: int = 30
    early_stopping_patience: int = 25
    lab_default_duration: int = 2
    filter_room_tier: Optional[RoomTier] = None
    soft_weights: Dict[str, float] = field(default_factory=lambda: {
        "S1_FACULTY_CONSECUTIVE": 15.0,
        "S2_FACULTY_DAILY_BALANCE": 10.0,
        "S3_STUDENT_DAILY_SPREAD": 15.0,
        "S4_STUDENT_IDLE_GAPS": 15.0,
        "S5_CORE_SUBJECT_MORNING": 8.0,
        "S6_LAB_SESSION_AFTERNOON": 8.0,
        "S7_FACULTY_TIME_PREFERENCE": 5.0,
        "S8_SECTION_HOME_ROOM": 8.0,
        "S9_FLOOR_TRANSITIONS": 5.0,
        "S10_SECTION_DAILY_UNIFORMITY": 10.0,
        "S11_SATURDAY_LOAD": 5.0,
        "S12_ROOM_CAPACITY_FIT": 6.0,
        "S13_CAMPUS_TRAVEL": 5.0,
        "S14_DIFFICULT_SUBJECT_SPREAD": 5.0,
    })


@dataclass
class GenerationResult:
    success: bool
    version_id: Optional[str] = None
    label: str = "Auto-Generated Timetable"
    academic_year: str = "2026-27"
    semester: int = 1
    assignments: List[Assignment] = field(default_factory=list)
    fitness_score: float = 0.0
    validation_report: Optional[ValidationReport] = None
    metrics: Optional[OptimizationMetrics] = None
    execution_time_seconds: float = 0.0
    nodes_explored: int = 0
    backtracks: int = 0
    mode: str = "FULL"
    pipeline: str = "CSP+GA+LS+AM"
    diagnostics: List[str] = field(default_factory=list)
    message: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "version_id": self.version_id,
            "label": self.label,
            "academic_year": self.academic_year,
            "semester": self.semester,
            "fitness_score": round(self.fitness_score, 2),
            "execution_time_seconds": round(self.execution_time_seconds, 3),
            "nodes_explored": self.nodes_explored,
            "backtracks": self.backtracks,
            "mode": self.mode,
            "pipeline": self.pipeline,
            "total_slots": len(self.assignments),
            "placed_slots": len([a for a in self.assignments if a.is_placed()]),
            "diagnostics": self.diagnostics,
            "message": self.message,
            "validation": self.validation_report.to_dict() if self.validation_report else None,
            "metrics": self.metrics.to_dict() if self.metrics else None,
        }
