"""
Advanced Genetic Algorithm (GA) Optimization Engine
ATT 2.0 - Amrita Vishwa Vidyapeetham, Mysuru Campus
Phase 4: Population Diversity Tracking, Adaptive Mutation, Early Stopping, and Local Search Integration
"""
import random
import copy
import logging
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple, Any

from .models import (
    Assignment, RoomInfo, TimeSlotInfo, FacultyInfo, SectionInfo, SubjectInfo,
    GenerationConfig
)
from .hard_constraints import HardConstraintChecker
from .soft_constraints import SoftConstraintEvaluator
from .room_allocator import RoomAllocator
from .local_search import LocalSearchOptimizer

logger = logging.getLogger(__name__)


@dataclass
class Chromosome:
    """A candidate timetable schedule representation."""
    genes: List[Assignment]
    fitness: float = 0.0
    hard_violations: int = 0

    def copy(self) -> "Chromosome":
        return Chromosome(
            genes=copy.deepcopy(self.genes),
            fitness=self.fitness,
            hard_violations=self.hard_violations,
        )


class EnhancedGeneticAlgorithm:
    """Advanced Genetic Algorithm with Adaptive Mutation, Diversity Tracking, and Local Search."""

    DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

    def __init__(
        self,
        rooms: Dict[str, RoomInfo],
        time_slots: Dict[str, TimeSlotInfo],
        faculties: Dict[str, FacultyInfo],
        sections: Dict[str, SectionInfo],
        subjects: Dict[str, SubjectInfo],
        config: Optional[GenerationConfig] = None,
    ):
        self.rooms = rooms
        self.time_slots = time_slots
        self.faculties = faculties
        self.sections = sections
        self.subjects = subjects
        self.config = config or GenerationConfig()

        self.hard_checker = HardConstraintChecker(rooms, time_slots, faculties, sections, subjects)
        self.soft_evaluator = SoftConstraintEvaluator(
            rooms, time_slots, faculties, sections, subjects, self.config.soft_weights
        )
        self.room_allocator = RoomAllocator(rooms)
        self.local_search = LocalSearchOptimizer(
            rooms, time_slots, faculties, sections, subjects,
            self.config.soft_weights, max_iterations=self.config.local_search_iterations
        )

        self.active_slots = [ts for ts in time_slots.values() if not ts.is_break]
        self.active_slots.sort(key=lambda s: s.slot_number)
        self.slot_by_number = {s.slot_number: s for s in self.active_slots}

        # Tracking metrics
        self.history_best_fitness: List[float] = []
        self.history_avg_fitness: List[float] = []
        self.history_diversity: List[float] = []
        self.final_diversity: float = 0.0

    def optimize(
        self,
        seed_assignments: List[Assignment],
        progress_callback=None,
    ) -> Tuple[List[Assignment], float, int, float]:
        """
        Runs genetic evolution with adaptive mutation and diversity tracking.
        Returns:
            (best_assignments, best_fitness, generations_run, final_diversity)
        """
        if self.config.random_seed is not None:
            random.seed(self.config.random_seed)

        pop_size = max(10, self.config.population_size)
        max_generations = max(1, self.config.generations)
        base_mutation_rate = self.config.mutation_rate
        current_mutation_rate = base_mutation_rate

        logger.info(f"GA Phase 4 Optimization: pop_size={pop_size}, max_gen={max_generations}")

        # 1. Initialize population
        population = self._initialize_population(seed_assignments, pop_size)
        for chromo in population:
            self._evaluate(chromo)

        population.sort(key=lambda c: c.fitness, reverse=True)
        best = population[0].copy()

        stagnation_counter = 0
        generations_executed = 0

        # 2. Evolutionary cycle
        for gen in range(max_generations):
            generations_executed += 1
            offspring: List[Chromosome] = []

            # Diversity measurement
            diversity = self._calculate_diversity(population)
            self.history_diversity.append(diversity)

            # Adaptive Mutation Logic
            current_mutation_rate = self._adapt_mutation_rate(self.config, diversity, stagnation_counter)

            # Produce offspring via tournament selection and crossover
            while len(offspring) < pop_size:
                parent1 = self._tournament_select(population)
                parent2 = self._tournament_select(population)

                if random.random() < self.config.crossover_rate:
                    child1, child2 = self._crossover(parent1, parent2)
                else:
                    child1, child2 = parent1.copy(), parent2.copy()

                self._mutate(child1, mutation_rate=current_mutation_rate)
                self._mutate(child2, mutation_rate=current_mutation_rate)

                self._evaluate(child1)
                self._evaluate(child2)

                offspring.extend([child1, child2])

            # Elitism: retain top elite chromosomes
            combined = population[: self.config.elite_size] + offspring
            combined.sort(key=lambda c: c.fitness, reverse=True)
            population = combined[:pop_size]

            # Track generation metrics
            gen_best = population[0].fitness
            gen_avg = sum(c.fitness for c in population) / len(population)
            self.history_best_fitness.append(gen_best)
            self.history_avg_fitness.append(gen_avg)

            # Check improvement
            if gen_best > best.fitness + 0.001:
                best = population[0].copy()
                stagnation_counter = 0
            else:
                stagnation_counter += 1

            if progress_callback and (gen + 1) % 25 == 0:
                progress_callback(gen + 1, max_generations, best.fitness)

            # Early stopping check
            if stagnation_counter >= self.config.early_stopping_patience:
                logger.info(f"GA Early stopping at generation {gen + 1} (stagnation for {stagnation_counter} gens)")
                break

        self.final_diversity = self._calculate_diversity(population)

        # 3. Post-Evolution Local Search Polish (if enabled)
        final_genes = best.genes
        final_fitness = best.fitness

        if self.config.enable_local_search:
            logger.info("Executing Phase 4 Local Search neighborhood refinement...")
            polished_genes, polished_fitness, moves = self.local_search.optimize(
                assignments=best.genes,
                random_seed=self.config.random_seed,
            )
            if polished_fitness >= final_fitness:
                final_genes = polished_genes
                final_fitness = polished_fitness
                logger.info(f"Local search improved fitness by +{polished_fitness - best.fitness:.2f}% ({moves} moves accepted)")

        return final_genes, final_fitness, generations_executed, self.final_diversity

    def _initialize_population(self, seed: List[Assignment], count: int) -> List[Chromosome]:
        """Populates the initial generation from seed with controlled mutations."""
        population = [Chromosome(genes=copy.deepcopy(seed))]

        for _ in range(count - 1):
            clone = copy.deepcopy(seed)
            chromo = Chromosome(genes=clone)
            self._mutate(chromo, mutation_rate=0.25)
            population.append(chromo)

        return population

    def _calculate_diversity(self, population: Any) -> float:
        """Computes average pairwise normalized Hamming distance across sample of population."""
        if not population or len(population) < 2:
            return 0.0

        raw_sample = population[:min(10, len(population))]
        sample = []
        for ind in raw_sample:
            if isinstance(ind, Chromosome):
                sample.append(ind)
            elif isinstance(ind, list):
                sample.append(Chromosome(genes=ind))
            else:
                sample.append(ind)

        if len(sample) < 2:
            return 0.0

        total_distance = 0.0
        pairs = 0
        total_genes = len(sample[0].genes)
        if total_genes == 0:
            return 0.0

        for i in range(len(sample)):
            for j in range(i + 1, len(sample)):
                diff_count = sum(
                    1 for g1, g2 in zip(sample[i].genes, sample[j].genes)
                    if (g1.day != g2.day or g1.time_slot_id != g2.time_slot_id or g1.room_id != g2.room_id)
                )
                total_distance += diff_count / total_genes
                pairs += 1

        return total_distance / max(1, pairs)

    def _adapt_mutation_rate(self, config: GenerationConfig, diversity: float, stagnation_count: int) -> float:
        """
        Dynamically adapts the mutation rate:
        - If diversity is low (< 0.15) or stagnation occurs (> 4 generations), boost rate up to 2.0x (max 0.35)
        - If diversity is high (> 0.40) and making progress, damp rate to 0.7x (min 0.05) to refine
        - Otherwise returns base mutation rate
        """
        base = config.mutation_rate
        if not getattr(config, "enable_adaptive_mutation", True):
            return base

        if diversity < 0.15 or stagnation_count > 4:
            return min(0.35, base * 2.0)
        elif diversity > 0.40 and stagnation_count == 0:
            return max(0.05, base * 0.7)
        return base

    def _evaluate(self, chromo: Chromosome):
        """Calculates hard constraint penalties and normalized soft fitness."""
        hard_violations = self.hard_checker.check_all(chromo.genes)
        chromo.hard_violations = len(hard_violations)

        soft_score, _, _ = self.soft_evaluator.evaluate(chromo.genes)

        # Severe penalty for hard constraint violations ensures feasibility dominance
        fitness = soft_score - (len(hard_violations) * 50.0)
        chromo.fitness = max(0.0, fitness)

    def _tournament_select(self, population: List[Chromosome], k: int = 3) -> Chromosome:
        """Selects the fittest chromosome among k random candidates."""
        candidates = random.sample(population, min(k, len(population)))
        return max(candidates, key=lambda c: c.fitness)

    def _crossover(self, parent1: Chromosome, parent2: Chromosome) -> Tuple[Chromosome, Chromosome]:
        """Performs section-preserving uniform crossover."""
        child1_genes = copy.deepcopy(parent1.genes)
        child2_genes = copy.deepcopy(parent2.genes)

        sections = list(self.sections.keys())
        swapped_sections = {s for s in sections if random.random() < 0.5}

        for i in range(len(child1_genes)):
            g1 = child1_genes[i]
            g2 = child2_genes[i]
            if g1.is_locked:
                continue

            if g1.section_id in swapped_sections:
                child1_genes[i].day, child2_genes[i].day = g2.day, g1.day
                child1_genes[i].time_slot_id, child2_genes[i].time_slot_id = g2.time_slot_id, g1.time_slot_id
                child1_genes[i].room_id, child2_genes[i].room_id = g2.room_id, g1.room_id
                child1_genes[i].room_code, child2_genes[i].room_code = g2.room_code, g1.room_code

        return Chromosome(genes=child1_genes), Chromosome(genes=child2_genes)

    def _mutate(self, chromo: Chromosome, mutation_rate: Optional[float] = None):
        """Mutates genes, keeping contiguous lab blocks synchronized across their configured duration."""
        rate = mutation_rate or self.config.mutation_rate
        genes = chromo.genes

        # Group lab blocks
        lab_blocks: Dict[str, List[int]] = {}
        for idx, g in enumerate(genes):
            if g.is_lab and g.lab_block_id:
                lab_blocks.setdefault(g.lab_block_id, []).append(idx)

        mutated_blocks = set()

        for idx, g in enumerate(genes):
            if g.is_locked or random.random() > rate:
                continue

            if g.is_lab and g.lab_block_id:
                if g.lab_block_id in mutated_blocks:
                    continue
                mutated_blocks.add(g.lab_block_id)
                block_indices = lab_blocks.get(g.lab_block_id, [])
                dur = getattr(g, "lab_duration", len(block_indices))

                if len(block_indices) >= 2:
                    new_day = random.choice(self.DAYS)
                    # Find slot that has dur consecutive slots
                    valid_first_slots = [
                        s for s in self.active_slots
                        if (s.slot_number + dur - 1) in self.slot_by_number
                    ]
                    if valid_first_slots:
                        first_slot = random.choice(valid_first_slots)
                        # Sort indices by offset
                        block_indices.sort(key=lambda i: genes[i].lab_slot_offset)
                        for offset_idx, b_idx in enumerate(block_indices):
                            target_s_num = first_slot.slot_number + offset_idx
                            if target_s_num in self.slot_by_number:
                                genes[b_idx].day = new_day
                                genes[b_idx].time_slot_id = self.slot_by_number[target_s_num].id
            else:
                # Theory class mutation
                g.day = random.choice(self.DAYS)
                g.time_slot_id = random.choice(self.active_slots).id
                sec = self.sections.get(g.section_id)
                subj = self.subjects.get(g.subject_id)
                suitable = self.room_allocator.get_suitable_rooms(sec, subj, is_lab=False)
                if suitable:
                    chosen = random.choice(suitable[:2])
                    g.room_id = chosen.id
                    g.room_code = chosen.code
                    g.room_name = chosen.name
