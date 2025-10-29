import math
import random
from typing import List, Tuple
from .bin_packing_problem import BinPackingProblem 

class SimulatedAnnealing:
    def __init__(self, 
                 problem: BinPackingProblem, 
                 max_iterations: int, 
                 cooling_rate: float):
        
        self.problem = problem
        self.max_iterations = max_iterations
        self.cooling_rate = cooling_rate
        self.initial_temperature: float = 1.0
        self.current_solution: List[List[str]] = []
        self.best_solution: List[List[str]] = []
        self.current_cost: float = float('inf')
        self.best_cost: float = float('inf')
        
        # Tracking metrics
        self.acceptance_probabilities: List[Tuple[int, float]] = []  # Plot dengan format (iteration, e^(-ΔE/T))
        self.stuck_count: int = 0  # Frekuensi stuck di local optima

    def run(self, initial_state: List[List[str]] = None) -> tuple[List[List[str]], List[float], float, List[float], int]:
        import time
        start_time = time.time()
        
        # Inisialisasi State Awal
        if initial_state is None:
            self.current_solution = self.problem.random_initialization()
        else:
            self.current_solution = [list(container) for container in initial_state]
        
        self.current_cost = self.problem.objective_function(self.current_solution)
        self.best_solution = [list(container) for container in self.current_solution]
        self.best_cost = self.current_cost
        
        objective_history = [self.current_cost]
        temperature_history = []
        
        print("\nMemulai Simulated Annealing")
        self.initial_temperature = self.calculate_initial_temperature(
            initial_state=self.current_solution,
            target_acceptance_ratio=0.8,
            sample_size=500
        )
        print(f"    Temperatur Awal: {self.initial_temperature:.4f}\n")
        
        current_temp = self.initial_temperature
        temperature_history.append(current_temp)
        
        self.acceptance_probabilities = []
        self.stuck_count = 0

        print("Memulai iterasi")
        for i in range(self.max_iterations):
            neighbors = self.get_all_neighbors(self.current_solution)
            if not neighbors:
                continue
            neighbor_solution = random.choice(neighbors)
            neighbor_cost = self.problem.objective_function(neighbor_solution)
            
            cost_diff = neighbor_cost - self.current_cost

            if cost_diff < 0:
                self.current_solution = neighbor_solution
                self.current_cost = neighbor_cost
            elif random.uniform(0, 1) < math.exp(-cost_diff / current_temp):
                acceptance_prob = math.exp(-cost_diff / current_temp)
                self.acceptance_probabilities.append((i, acceptance_prob))
                
                self.current_solution = neighbor_solution
                self.current_cost = neighbor_cost
                self.stuck_count += 1   
            else:
                self.stuck_count += 1
                
            if self.current_cost < self.best_cost:
                self.best_solution = list(self.current_solution)
                self.best_cost = self.current_cost
            
            objective_history.append(self.best_cost)
            current_temp = current_temp * self.cooling_rate
            temperature_history.append(current_temp)
            
            if i % 100 == 0:
                print(f"    Iter {i}: T={current_temp:.2f}, Cost={self.current_cost:.2f}, Best={self.best_cost:.2f}")

        duration = time.time() - start_time
        print(f"\nSimulated Annealing Selesai, Best Cost: {self.best_cost:.2f}, Duration: {duration:.2f}s")
        print(f"Stuck Count (Local Optima): {self.stuck_count}")
        return self.best_solution, objective_history, duration, temperature_history, self.stuck_count

    def get_all_neighbors(self, state: List[List[str]]) -> List[List[List[str]]]:
        neighbors = []
        
        for container_from_idx, container in enumerate(state):
            if not container:
                continue
                
            for item_idx, item_id in enumerate(container):
                for container_to_idx in range(len(state)):
                    if container_from_idx == container_to_idx:
                        continue
                    
                    new_state = [list(c) for c in state]
                    item = new_state[container_from_idx].pop(item_idx)
                    new_state[container_to_idx].append(item)
                    new_state = [c for c in new_state if c]
                    neighbors.append(new_state)
                
                new_state = [list(c) for c in state]
                item = new_state[container_from_idx].pop(item_idx)
                new_state.append([item])
                new_state = [c for c in new_state if c]
                neighbors.append(new_state)
        
        return neighbors

    def calculate_initial_temperature(self, 
                                       initial_state: List[List[str]], 
                                       target_acceptance_ratio: float = 0.8,
                                       sample_size: int = 500,
                                       p_param: float = 2.0,
                                       max_iterations: int = 100, 
                                       tolerance: float = 1e-5) -> float:

        positive_delta_e = []
        current_state = initial_state
        current_cost = self.problem.objective_function(current_state)
        
        while len(positive_delta_e) < sample_size:
            neighbors = self.get_all_neighbors(current_state)
            if not neighbors:
                break
            neighbor_state = random.choice(neighbors)
            neighbor_cost = self.problem.objective_function(neighbor_state)
            delta_e = neighbor_cost - current_cost
            
            if delta_e > 0:
                positive_delta_e.append(delta_e)
            
            current_state = neighbor_state
            current_cost = neighbor_cost

        if not positive_delta_e:
            print("Tidak ditemukan transisi positif. Menggunakan T = 1.0")
            return 1.0

        avg_delta_e = sum(positive_delta_e) / len(positive_delta_e)
        print(f"    Sampling selesai. Rata-rata DeltaE positif: {avg_delta_e:.2f}")

        # Inisialisasi Suhu (T1)
        target_log = math.log(target_acceptance_ratio)
        temp_n = -avg_delta_e / target_log
        
        # Iterasi
        for i in range(max_iterations):
            sum_probs = 0.0
            for delta_e in positive_delta_e:
                if temp_n <= 0:
                    return 1e-6
                sum_probs += math.exp(-delta_e / temp_n)
            
            estimated_ratio = sum_probs / len(positive_delta_e)
            
            if abs(estimated_ratio - target_acceptance_ratio) <= tolerance:
                print(f"    Konvergensi tercapai pada iterasi ke-{i+1}.")
                return temp_n
                
            if estimated_ratio <= 0:
                estimated_ratio = 1e-9
            log_estimated = math.log(estimated_ratio)
            
            ratio_log = log_estimated / target_log
            if ratio_log < 0:
                ratio_log = 0.01
                
            temp_n = temp_n * (ratio_log)**(1.0 / p_param)
            
        return temp_n
