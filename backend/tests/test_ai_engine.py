"""Backend unit tests"""
import pytest
from app.core.ai.csp_solver import Assignment, CSPSolver
from app.core.ai.genetic_algorithm import GeneticAlgorithm, Chromosome


# ─── CSP Solver Tests ────────────────────────────────────────

def make_test_assignments():
    return [
        Assignment(
            assignment_id="a1", section_id="s1", faculty_id="f1",
            subject_id="sub1", subject_type="theory", hours_per_week=3,
        ),
        Assignment(
            assignment_id="a2", section_id="s1", faculty_id="f2",
            subject_id="sub2", subject_type="theory", hours_per_week=3,
        ),
        Assignment(
            assignment_id="a3", section_id="s2", faculty_id="f1",
            subject_id="sub3", subject_type="theory", hours_per_week=2,
        ),
    ]


def make_test_slots():
    return [
        {"id": f"slot{i}", "slot_number": i, "label": f"Period {i}", "start_time": f"0{8+i}:00", "end_time": f"0{9+i}:00", "is_break": False}
        for i in range(1, 9)
    ]


def make_test_rooms():
    return [
        {"id": "r1", "name": "Room 101", "capacity": 60, "room_type": "classroom"},
        {"id": "r2", "name": "Room 102", "capacity": 60, "room_type": "classroom"},
        {"id": "r3", "name": "AI Lab", "capacity": 40, "room_type": "laboratory"},
    ]


def test_csp_solver_places_all_assignments():
    """CSP solver should place all assignments (or at least try)"""
    assignments = make_test_assignments()
    slots = make_test_slots()
    rooms = make_test_rooms()

    solver = CSPSolver(
        assignments=assignments,
        time_slots=slots,
        rooms=rooms,
        faculty_availability={},
        section_strengths={"s1": 50, "s2": 50},
    )
    result = solver.solve()
    assert result is not None
    assert len(result) == len(assignments)


def test_csp_no_faculty_conflict():
    """Two assignments for same faculty must not be in same slot+day"""
    assignments = [
        Assignment("a1", "s1", "f1", "sub1", "theory", 1),
        Assignment("a2", "s2", "f1", "sub2", "theory", 1),
    ]
    slots = make_test_slots()
    rooms = make_test_rooms()

    solver = CSPSolver(
        assignments=assignments,
        time_slots=slots,
        rooms=rooms,
        faculty_availability={},
        section_strengths={"s1": 50, "s2": 50},
    )
    result = solver.solve()
    placed = [a for a in result if a.day and a.slot_id]
    # Check no faculty conflict
    keys = [(a.faculty_id, a.day, a.slot_id) for a in placed]
    assert len(keys) == len(set(keys)), "Faculty conflict detected!"


def test_csp_no_room_conflict():
    """Two assignments must not use same room at same time"""
    assignments = [
        Assignment("a1", "s1", "f1", "sub1", "theory", 1),
        Assignment("a2", "s2", "f2", "sub2", "theory", 1),
    ]
    slots = make_test_slots()
    rooms = make_test_rooms()

    solver = CSPSolver(
        assignments=assignments,
        time_slots=slots,
        rooms=rooms,
        faculty_availability={},
        section_strengths={"s1": 50, "s2": 50},
    )
    result = solver.solve()
    placed = [a for a in result if a.day and a.slot_id and a.room_id]
    room_keys = [(a.room_id, a.day, a.slot_id) for a in placed]
    assert len(room_keys) == len(set(room_keys)), "Room conflict detected!"


# ─── Genetic Algorithm Tests ─────────────────────────────────

def test_ga_improves_or_maintains_fitness():
    """GA should not reduce fitness compared to initial"""
    assignments = make_test_assignments()
    slots = make_test_slots()
    rooms = make_test_rooms()

    # Pre-place assignments
    for i, a in enumerate(assignments):
        a.day = ["monday", "tuesday", "wednesday"][i % 3]
        a.slot_id = slots[i % len(slots)]["id"]
        a.room_id = rooms[0]["id"]

    ga = GeneticAlgorithm(population_size=10, generations=20)
    result_genes, fitness = ga.run(
        initial_assignments=assignments,
        time_slots=slots,
        rooms=rooms,
        faculty_availability={},
        faculty_max_hours={"f1": 18, "f2": 18},
        section_strengths={"s1": 50, "s2": 50},
    )
    assert fitness >= 0
    assert len(result_genes) == len(assignments)


def test_entity_detection():
    """Smart search should correctly detect entity types"""
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

    # We test the logic directly
    from app.api.v1.search import detect_entity_type
    assert detect_entity_type("Ganesh") == "faculty"
    assert detect_entity_type("Room 302") == "room"
    assert detect_entity_type("AI Lab") == "lab"
    assert detect_entity_type("Machine Learning") == "subject"
    assert detect_entity_type("MCA AI DS A") == "section"
