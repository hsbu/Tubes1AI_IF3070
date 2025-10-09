import random
from typing import List
from bin_packing_problem import BinPackingProblem

class GeneticAlgorithm:
    def __init__(self, problem: BinPackingProblem, population_size=4, generations=100, mutation_rate=0.1, crossover_rate=0.8):
        self.problem = problem
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate

    # Fitness score = 1 / (1 + h_value)
    def calculate_fitness(self, h_value: float) -> float:
        return 1 / (1 + h_value)

    def initialize_population(self) -> List[List[int]]:
        population = []
        num_items = len(self.problem.barang_dict)
        for _ in range(self.population_size):
            individual = [random.randint(0, num_items - 1) for _ in range(num_items)]
            population.append(individual)
        return population

    def assignment_to_state(self, assignment: List[int]) -> List[List[str]]:
        item_ids = list(self.problem.barang_dict.keys())
        bins = {}
        for i, bin_id in enumerate(assignment):
            if bin_id not in bins:
                bins[bin_id] = []
            bins[bin_id].append(item_ids[i])
        return list(bins.values())

    def fitness(self, individual: List[int]) -> float:
        state = self.assignment_to_state(individual)
        h_value = self.problem.objective_function(state)
        return self.calculate_fitness(h_value)

    # Seleksi dengan Roulette Wheel
    def roulette_wheel_selection(self, population: List[List[int]]) -> List[List[int]]:
        fitness_values = [self.fitness(ind) for ind in population]
        total_fitness = sum(fitness_values)
        
        probabilities = [f / total_fitness for f in fitness_values]

        selected = []
        for _ in range(self.population_size):
            r = random.random()  # nilai antara 0–1
            cumulative = 0
            for i, p in enumerate(probabilities):
                cumulative += p
                if r <= cumulative:
                    selected.append(population[i])
                    break
        return selected

    def crossover(self, parent1: List[int], parent2: List[int]) -> List[int]:
        if random.random() > self.crossover_rate:
            return parent1.copy()
        point = random.randint(1, len(parent1) - 1)
        return parent1[:point] + parent2[point:]

    def mutate(self, individual: List[int]) -> List[int]:
        if random.random() < self.mutation_rate:
            idx = random.randint(0, len(individual) - 1)
            individual[idx] = random.randint(0, len(individual) - 1)
        return individual

    def run(self) -> List[List[str]]:
        population = self.initialize_population()
        for generation in range(self.generations):
            
            selected = self.roulette_wheel_selection(population)
            new_population = []
            for i in range(0, self.population_size, 2):
                parent1 = selected[i]
                parent2 = selected[min(i+1, self.population_size - 1)]
                child1 = self.crossover(parent1, parent2)
                child2 = self.crossover(parent2, parent1)
                new_population.extend([self.mutate(child1), self.mutate(child2)])

            population = new_population[:self.population_size]

            # visualisasi sementara
            if generation % 10 == 0 or generation == 99:
                best = max(population, key=self.fitness)
                print(f"Generation {generation}: Best fitness = {self.fitness(best):.4f}")

        best = max(population, key=self.fitness)
        return self.assignment_to_state(best)
