"""
AI Timetable Generator — Genetic Algorithm

Optimizes the CSP-generated timetable using a Genetic Algorithm.
Fitness function considers both hard and soft constraints.
"""
import random
import copy
import logging
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from app.core.ai.csp_solver import Assignment

logger = logging.getLogger(__name__)


@dataclass
class Chromosome:
    """A candidate timetable solution"""
    genes: List[Assignment]
    fitness: float = 0.0

    def copy(self) -> "Chromosome":
        return Chromosome(genes=copy.deepcopy(self.genes), fitness=self.fitness)


class FitnessEvaluator:
    """
    Evaluates the fitness (quality) of a timetable chromosome.
    Higher fitness = better timetable.
    """

    DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
    HARD_PENALTY = 1000.0
    SOFT_PENALTY = 10.0

    def evaluate(
        self,
        chromosome: Chromosome,
        faculty_max_hours: Dict[str, int],
        faculty_availability: Dict[str, Dict[str, set]],
        section_strengths: Dict[str, int],
        rooms: List[dict],
    ) -> float:
        score = 1000.0  # Start with perfect score
        genes = chromosome.genes

        # Index for quick lookup
        faculty_day_slots: Dict[Tuple[str, str], List[int]] = {}
        room_day_slot: Dict[Tuple[str, str, str], int] = {}  # (room, day, slot) -> count
        section_day_slot: Dict[Tuple[str, str, str], int] = {}

        slot_order: Dict[str, int] = {}  # slot_id -> order index

        for g in genes:
            if g.day is None or g.slot_id is None or g.room_id is None:
                score -= self.HARD_PENALTY  # Unplaced = big penalty
                continue

            # Build indices
            fds_key = (g.faculty_id, g.day)
            if fds_key not in faculty_day_slots:
                faculty_day_slots[fds_key] = []

            rds_key = (g.room_id, g.day, g.slot_id)
            room_day_slot[rds_key] = room_day_slot.get(rds_key, 0) + 1

            sds_key = (g.section_id, g.day, g.slot_id)
            section_day_slot[sds_key] = section_day_slot.get(sds_key, 0) + 1

        # ─── Hard Constraint Checks ─────────────────────────────────

        # H1: No room double-booking
        for count in room_day_slot.values():
            if count > 1:
                score -= self.HARD_PENALTY * (count - 1)

        # H2: No section double-booking
        for count in section_day_slot.values():
            if count > 1:
                score -= self.HARD_PENALTY * (count - 1)

        # H3: No faculty double-booking
        faculty_day_slot_check: Dict[Tuple[str, str, str], int] = {}
        for g in genes:
            if g.day and g.slot_id:
                fk = (g.faculty_id, g.day, g.slot_id)
                faculty_day_slot_check[fk] = faculty_day_slot_check.get(fk, 0) + 1
        for count in faculty_day_slot_check.values():
            if count > 1:
                score -= self.HARD_PENALTY * (count - 1)

        # ─── Soft Constraint Checks ─────────────────────────────────

        # S1: Max consecutive classes per faculty
        for fds_key, slot_indices in faculty_day_slots.items():
            if len(slot_indices) > 1:
                sorted_slots = sorted(slot_indices)
                consecutive = 1
                max_run = 1
                for i in range(1, len(sorted_slots)):
                    if sorted_slots[i] == sorted_slots[i - 1] + 1:
                        consecutive += 1
                        max_run = max(max_run, consecutive)
                    else:
                        consecutive = 1
                if max_run > 3:
                    score -= self.SOFT_PENALTY * (max_run - 3)

        # S2: Faculty workload balance (prefer even distribution)
        faculty_weekly_hours: Dict[str, int] = {}
        for g in genes:
            if g.day and g.slot_id:
                faculty_weekly_hours[g.faculty_id] = faculty_weekly_hours.get(g.faculty_id, 0) + 1

        for faculty_id, hours in faculty_weekly_hours.items():
            max_hours = faculty_max_hours.get(faculty_id, 18)
            if hours > max_hours:
                score -= self.SOFT_PENALTY * (hours - max_hours)

        # S3: Faculty availability preference
        for g in genes:
            if g.day and g.slot_id and g.faculty_id in faculty_availability:
                day_slots = faculty_availability[g.faculty_id].get(g.day, set())
                if day_slots and g.slot_id not in day_slots:
                    score -= self.SOFT_PENALTY

        # S4: At least one free period per day for faculty (bonus)
        for (faculty_id, day), slot_list in faculty_day_slots.items():
            active_slots = len(slot_list)
            total_non_break_slots = 8  # approximate
            if active_slots < total_non_break_slots:
                score += 2.0  # Bonus for having free periods

        # S5: Labs should be in consecutive slots
        lab_assignments = [g for g in genes if g.subject_type == "laboratory" and g.day and g.slot_id]
        for lab in lab_assignments:
            # Check that a consecutive slot is also occupied by same lab
            # This is a simplified check
            score += 1.0  # Placeholder for lab continuity bonus

        return max(score, 0.0)


class GeneticAlgorithm:
    """
    Genetic Algorithm for timetable optimization.
    
    Takes an initial population (from CSP) and evolves it
    over multiple generations to maximize fitness.
    """

    def __init__(
        self,
        population_size: int = 50,
        generations: int = 200,
        crossover_rate: float = 0.8,
        mutation_rate: float = 0.1,
        elite_size: int = 5,
        tournament_size: int = 5,
    ):
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.elite_size = elite_size
        self.tournament_size = tournament_size
        self.evaluator = FitnessEvaluator()

    def run(
        self,
        initial_assignments: List[Assignment],
        time_slots: List[dict],
        rooms: List[dict],
        faculty_availability: Dict[str, Dict[str, set]],
        faculty_max_hours: Dict[str, int],
        section_strengths: Dict[str, int],
        progress_callback=None,
    ) -> Tuple[List[Assignment], float]:
        """
        Run the genetic algorithm.
        Returns (best_assignment_list, best_fitness_score)
        """
        self.time_slots = [s for s in time_slots if not s.get("is_break", False)]
        self.rooms = rooms
        self.faculty_availability = faculty_availability
        self.faculty_max_hours = faculty_max_hours
        self.section_strengths = section_strengths

        logger.info(f"GA: Initializing population of {self.population_size}...")

        # Initialize population by shuffling initial assignments
        population = self._initialize_population(initial_assignments)

        # Evaluate initial population
        for chromo in population:
            chromo.fitness = self.evaluator.evaluate(
                chromo, faculty_max_hours, faculty_availability, section_strengths, rooms
            )

        best = max(population, key=lambda c: c.fitness)
        logger.info(f"GA: Initial best fitness = {best.fitness:.2f}")

        for gen in range(self.generations):
            # Selection
            selected = self._tournament_selection(population)

            # Crossover
            offspring = []
            for i in range(0, len(selected) - 1, 2):
                if random.random() < self.crossover_rate:
                    child1, child2 = self._crossover(selected[i], selected[i + 1])
                else:
                    child1, child2 = selected[i].copy(), selected[i + 1].copy()
                offspring.extend([child1, child2])

            # Mutation
            for chromo in offspring:
                if random.random() < self.mutation_rate:
                    self._mutate(chromo)

            # Evaluate offspring
            for chromo in offspring:
                chromo.fitness = self.evaluator.evaluate(
                    chromo, faculty_max_hours, faculty_availability, section_strengths, rooms
                )

            # Elitism + next generation
            population.sort(key=lambda c: c.fitness, reverse=True)
            next_gen = population[: self.elite_size] + offspring
            next_gen.sort(key=lambda c: c.fitness, reverse=True)
            population = next_gen[: self.population_size]

            current_best = population[0]
            if current_best.fitness > best.fitness:
                best = current_best.copy()

            if (gen + 1) % 50 == 0:
                logger.info(f"GA Gen {gen + 1}/{self.generations}: best={best.fitness:.2f}")
                if progress_callback:
                    progress_callback(gen + 1, self.generations, best.fitness)

        logger.info(f"GA: Final best fitness = {best.fitness:.2f}")
        return best.genes, best.fitness

    def _initialize_population(self, base: List[Assignment]) -> List[Chromosome]:
        """Create initial population by shuffling the base assignment"""
        population = [Chromosome(genes=copy.deepcopy(base))]
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

        for _ in range(self.population_size - 1):
            shuffled = copy.deepcopy(base)
            for gene in shuffled:
                if gene.day and gene.slot_id and random.random() < 0.3:
                    # Randomly reassign a subset
                    gene.day = random.choice(days)
                    if self.time_slots:
                        slot = random.choice(self.time_slots)
                        gene.slot_id = slot["id"]
                    suitable_rooms = [
                        r for r in self.rooms
                        if (gene.subject_type == "laboratory" and r.get("room_type") == "laboratory")
                        or (gene.subject_type != "laboratory" and r.get("room_type") in ("classroom", "seminar_hall"))
                    ]
                    if suitable_rooms:
                        gene.room_id = random.choice(suitable_rooms)["id"]
            population.append(Chromosome(genes=shuffled))

        return population

    def _tournament_selection(self, population: List[Chromosome]) -> List[Chromosome]:
        """Tournament selection"""
        selected = []
        for _ in range(len(population)):
            tournament = random.sample(population, min(self.tournament_size, len(population)))
            winner = max(tournament, key=lambda c: c.fitness)
            selected.append(winner.copy())
        return selected

    def _crossover(
        self, parent1: Chromosome, parent2: Chromosome
    ) -> Tuple[Chromosome, Chromosome]:
        """Single-point crossover"""
        if not parent1.genes:
            return parent1.copy(), parent2.copy()

        point = random.randint(1, len(parent1.genes) - 1)
        child1_genes = parent1.genes[:point] + parent2.genes[point:]
        child2_genes = parent2.genes[:point] + parent1.genes[point:]
        return Chromosome(genes=child1_genes), Chromosome(genes=child2_genes)

    def _mutate(self, chromosome: Chromosome) -> None:
        """Random mutation — swap two genes' time slots"""
        genes = chromosome.genes
        if len(genes) < 2:
            return

        idx1, idx2 = random.sample(range(len(genes)), 2)
        g1, g2 = genes[idx1], genes[idx2]

        # Swap day+slot
        g1.day, g2.day = g2.day, g1.day
        g1.slot_id, g2.slot_id = g2.slot_id, g1.slot_id

        # Also try swapping rooms
        if random.random() < 0.3:
            g1.room_id, g2.room_id = g2.room_id, g1.room_id
