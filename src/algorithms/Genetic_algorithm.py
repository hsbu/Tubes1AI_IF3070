import random
import time
from typing import List
from .bin_packing_problem import BinPackingProblem

class GeneticAlgorithm:
    def __init__(self, problem: BinPackingProblem, population_size: int, generations: int):
        if not isinstance(population_size, int) or population_size <= 0:
            raise ValueError("population_size harus int > 0")
        if not isinstance(generations, int) or generations <= 0:
            raise ValueError("generations harus int > 0")
        
        self.problem = problem
        self.population_size = population_size
        self.generations = generations

        self.mutation_rate = 0.01
        self.crossover_rate = 0.8
        self.elite_size = 1
        self.tournament_size = 3  

    # Fitness = 1 / (1 + h_value)
    def calculate_fitness(self, h_value: float) -> float:
        return 1 / (1 + h_value)

    def fitness(self, individual: List[int]) -> float:
        state = self.assignment_to_state(individual)
        h_value = self.problem.objective_function(state)
        return self.calculate_fitness(h_value)

    def generate_initial_population(self) -> List[List[int]]:
        population = []
        for _ in range(self.population_size):
            state = self.problem.random_initialization()
            assignment = self.state_to_assignment(state)
            population.append(assignment)
        return population
    
    def state_to_assignment(self, state: List[List[str]]) -> List[int]:
        item_ids = list(self.problem.barang_dict.keys())
        assignment = [-1] * len(item_ids)
        for bin_idx, container in enumerate(state):
            for item_id in container:
                item_index = item_ids.index(item_id)
                assignment[item_index] = bin_idx
        return assignment

    def assignment_to_state(self, assignment: List[int]) -> List[List[str]]:
        item_ids = list(self.problem.barang_dict.keys())
        bins = {}
        for i, bin_id in enumerate(assignment):
            if bin_id not in bins:
                bins[bin_id] = []
            bins[bin_id].append(item_ids[i])
        return list(bins.values())

    def _tournament_select_one(self, population: List[List[int]]) -> List[int]:
        k = min(self.tournament_size, len(population))
        contenders = random.sample(population, k)
        best = max(contenders, key=self.fitness)
        return best.copy()

    def select(self, population: List[List[int]]) -> List[List[int]]:
        return [self._tournament_select_one(population) for _ in range(self.population_size)]

    def get_elites(self, population: List[List[int]], k: int) -> List[List[int]]:
        k = max(0, min(k, len(population)))
        return sorted(population, key=self.fitness, reverse=True)[:k]

    def crossover(self, parent1: List[int], parent2: List[int]) -> List[int]:
        if random.random() > self.crossover_rate:
            return parent1.copy()
        point = random.randint(1, len(parent1) - 1)
        child = parent1[:point] + parent2[point:]
        return child

    def mutate(self, individual: List[int]) -> List[int]:
        if random.random() >= self.mutation_rate:
            return individual
        child = individual.copy()
        op = random.choice(["move", "swap"])
        if op == "move":
            i = random.randrange(len(child))
            existing_bins = set(child)
            if len(existing_bins) == 0:
                return child
            new_bin_candidates = list(existing_bins) + [max(existing_bins) + 1]
            target_bin = random.choice(new_bin_candidates)
            child[i] = target_bin
            return child
        else:
            if len(child) < 2:
                return child
            i, j = random.sample(range(len(child)), 2)
            child[i], child[j] = child[j], child[i]
            return child

    def run(self, initial_state: List[List[str]] = None) -> tuple[List[List[str]], List[float], float, List[float], List[float]]:
        start_time = time.time()
        
        if initial_state is None:
            population = self.generate_initial_population()
        else:
            population = []
            assignment = self.state_to_assignment(initial_state)
            population.append(assignment)
            for _ in range(self.population_size - 1):
                random_state = self.problem.random_initialization()
                random_assignment = self.state_to_assignment(random_state)
                population.append(random_assignment)
        
        best_objective_history = []
        avg_objective_history = []
        
        for generation in range(self.generations):
            elites = self.get_elites(population, self.elite_size)

            selected_population = self.select(population)
            offspring_needed = self.population_size - len(elites)
            new_population = []

            i = 0
            while len(new_population) < offspring_needed:
                p1 = selected_population[i % len(selected_population)]
                p2 = selected_population[(i + 1) % len(selected_population)]
                i += 2
                child1 = self.crossover(p1, p2)
                child2 = self.crossover(p2, p1)
                child1 = self.mutate(child1)
                if len(new_population) + 1 < offspring_needed:
                    child2 = self.mutate(child2)
                    new_population.append(child2)
                new_population.append(child1)

            population = elites + new_population

            # Calculate best and average objective for this generation
            best = max(population, key=self.fitness)
            best_state = self.assignment_to_state(best)
            best_objective = self.problem.objective_function(best_state)
            best_objective_history.append(best_objective)
            
            # Calculate average objective
            all_objectives = []
            for individual in population:
                state = self.assignment_to_state(individual)
                obj = self.problem.objective_function(state)
                all_objectives.append(obj)
            avg_objective = sum(all_objectives) / len(all_objectives)
            avg_objective_history.append(avg_objective)
            
            if generation % 10 == 0 or generation == self.generations - 1:
                print(f"Generation {generation}: Best fitness = {self.fitness(best):.6f}, Bins = {len(best_state)}, Avg Objective = {avg_objective:.2f}")

        best = max(population, key=self.fitness)
        best_state = self.assignment_to_state(best)
        
        duration = time.time() - start_time
        print(f"\nGenetic Algorithm Selesai, Best Bins: {len(best_state)}, Duration: {duration:.2f}s")
        return best_state, best_objective_history, duration, avg_objective_history, best_objective_history
