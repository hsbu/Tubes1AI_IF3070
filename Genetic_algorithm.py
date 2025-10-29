import random
from typing import List
from bin_packing_problem import BinPackingProblem

class GeneticAlgorithm:
    def __init__(self, problem: BinPackingProblem, population_size: int = 4, generations: int = 100):
        self.problem = problem
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = 0.8
        self.crossover_rate = 0.6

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

    def select(self, population: List[List[int]]) -> List[List[int]]:
        fitness_values = [self.fitness(ind) for ind in population]
        total_fitness = sum(fitness_values)
        probabilities = [f / total_fitness for f in fitness_values]
        selected = []
        for _ in range(self.population_size):
            r = random.random()
            cumulative = 0
            for ind, prob in zip(population, probabilities):
                cumulative += prob
                if r <= cumulative:
                    selected.append(ind.copy())
                    break
        return selected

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


    def run(self) -> List[List[str]]:
        population = self.generate_initial_population()
        for generation in range(self.generations):
            selected_population = self.select(population)
            new_population = []
            for i in range(0, self.population_size, 2):
                parent1 = selected_population[i]
                parent2 = selected_population[min(i + 1, self.population_size - 1)]
                child1 = self.crossover(parent1, parent2)
                child2 = self.crossover(parent2, parent1)
                new_population.extend([
                    self.mutate(child1),
                    self.mutate(child2)
                ])
            population = new_population[:self.population_size]
            
            #visualisasi sementara
            if generation % 10 == 0 or generation == self.generations - 1:
                best = max(population, key=self.fitness)
                print(f"Generation {generation}: Best fitness = {self.fitness(best):.6f}, Bins = {len(self.assignment_to_state(best))}")
                
        best = max(population, key=self.fitness)
        best_state = self.assignment_to_state(best)
        return best_state