from typing import List, Dict
import random
import time
import matplotlib.pyplot as plt
from .bin_packing_problem import BinPackingProblem

class HillClimbing:
    def __init__(self, prob : BinPackingProblem):
        self.problem = prob

    def steepest_ascent(self, initial_state: List[List[str]] = None):
        start_time = time.time()
        if initial_state is None:
            cur_state = self.problem.random_initialization()
        else:
            cur_state = [list(c) for c in initial_state]
        
        initial_state_copy = [list(c) for c in cur_state]
        initial_state_objective = self.problem.objective_function(initial_state_copy)
        cur_objective = self.problem.objective_function(cur_state)
        objective_history = [cur_objective]
        iterations = 0

        while True:
            iterations += 1
            neighbors = self.get_all_neighbors(cur_state)

            print(f"\n--- Iteration {iterations} stepest---")
            print(f"Generated {len(neighbors)} neighbors")
            print(f"Current objective: {cur_objective}")

            best_state = None
            best_value = float('inf')
            valid_neighbors = 0
            better_neighbors = 0

            for state in neighbors:
                valid_neighbors += 1
                value = self.problem.objective_function(state)

                if value < best_value:
                    best_value = value
                    best_state = state
                    
                if value < cur_objective:
                    better_neighbors += 1
            
            print(f"Valid neighbors: {valid_neighbors}")
            print(f"Better neighbors: {better_neighbors}")
            print(f"Best neighbor objective: {best_value}")
            
            if best_value < cur_objective:
                cur_state = best_state
                cur_objective = best_value
                objective_history.append(cur_objective)
            else:
                break
        duration = time.time() - start_time
        print(f"\nSteepest Ascent Hill Climbing Selesai, Best Bins: {len(cur_state)}, Duration: {duration:.2f}s")
        return cur_state, objective_history, duration
    
    def sideway(self, max_sideways: int = 50, initial_state: List[List[str]] = None):
        start_time = time.time()
        if initial_state is None:
            cur_state = [list(c) for c in self.problem.random_initialization()]
        else:
            cur_state = [list(c) for c in initial_state]
        initial_state = [list(c) for c in cur_state]
        cur_objective = self.problem.objective_function(cur_state)
        objective_history = [cur_objective]
        iterations = 0
        sideways_used = 0  # hitung langkah "=" berturut-turut

        while True:
            iterations += 1
            neighbors = self.get_all_neighbors(cur_state)

            print(f"\n--- Iteration {iterations} sideway---")
            print(f"Generated {len(neighbors)} neighbors")
            print(f"Current objective: {cur_objective}")

            best_state = None
            best_value = float('inf')
            valid_neighbors = 0
            better_or_equal_neighbors = 0

            for state in neighbors:
                valid_neighbors += 1
                value = self.problem.objective_function(state)

                if value < best_value:
                    best_value = value
                    best_state = state

                if value <= cur_objective:
                    better_or_equal_neighbors += 1

            print(f"Valid neighbors: {valid_neighbors}")
            print(f"Better/Equal neighbors: {better_or_equal_neighbors}")
            print(f"Best neighbor objective: {best_value}")

            if best_state is None:
                break

            if best_value < cur_objective:
                cur_state = best_state
                cur_objective = best_value
                objective_history.append(cur_objective)
                sideways_used = 0
            elif best_value == cur_objective and sideways_used < max_sideways:
                cur_state = best_state
                cur_objective = best_value
                objective_history.append(cur_objective)
                sideways_used += 1
            else:
                break

        duration = time.time() - start_time
        print(f"\nSideway Hill Climbing Selesai, Best Bins: {len(cur_state)}, Duration: {duration:.2f}s")
        return cur_state, objective_history, duration
    
    def stochastic(self, initial_state: List[List[str]] = None):
        MAX_ITERS = 1000
        start_time = time.time()
        if initial_state is None:
            cur_state = self.problem.random_initialization()
        else:
            cur_state = [list(c) for c in initial_state]
        
        initial_state_copy = [list(c) for c in cur_state]
        cur_objective = self.problem.objective_function(cur_state)
        objective_history = [cur_objective]
        iterations = 0

        while iterations < MAX_ITERS:
            iterations += 1
            neighbors = self.get_all_neighbors(cur_state)

            random_neighbor = random.choice(neighbors)
            neighbor_value = self.problem.objective_function(random_neighbor)

            # hanya print untuk iterasi 1–10 dan kelipatan 100
            if iterations <= 10 or iterations % 100 == 0:
                print(f"\n--- Iteration {iterations} stochastic---")
                print(f"Generated {len(neighbors)} neighbors")
                print(f"Current objective: {cur_objective}")
                print(f"Random neighbor objective: {neighbor_value}")

            if neighbor_value < cur_objective:
                cur_state = random_neighbor
                cur_objective = neighbor_value
                objective_history.append(cur_objective)

        print(f"stop  iterasi tercapai: {MAX_ITERS}")
        duration = time.time() - start_time
        print(f"\nStochastic Hill Climbing Selesai, Best Bins: {len(cur_state)}, Duration: {duration:.2f}s")
        return cur_state, objective_history, duration
    
    def random_restart(self, max_restarts: int = 10, initial_state: List[List[str]] = None):
        best_state = None
        best_objective = float('inf')
        best_restart_idx = None
        best_duration = 0.0
        tot_duration = 0.0
        restart_done = 0
        restart_detail = []
        all_objective_history = []
        iterations_per_restart = []  

        for i in range(1, max_restarts + 1):
            restart_done += 1
            
            start_time = time.time()
            if i == 1 and initial_state is not None:
                final_state, obj_history, _ = self.steepest_ascent(initial_state=initial_state)
            else:
                final_state, obj_history, _ = self.steepest_ascent()
            duration = time.time() - start_time

            final_obj = self.problem.objective_function(final_state)
            
            restart_iterations = len(obj_history) - 1
            iterations_per_restart.append(restart_iterations)

            restart_detail.append((i, final_obj, duration))
            tot_duration += duration
            
            if i == 1:
                all_objective_history.extend(obj_history)
            else:
                all_objective_history.extend(obj_history[1:])  

            if i == 1 or i == max_restarts or i % 2 == 0:
                print(f"Restart {i}/{max_restarts}: objective = {final_obj:.2f}, iterations = {restart_iterations}, duration = {duration:.2f}s")

            if final_obj < best_objective:
                best_objective = final_obj
                best_state = final_state
                best_restart_idx = i
                best_duration = duration

            if restart_done >= max_restarts:
                break
        
        print(f"\nBest found at restart {best_restart_idx} with objective {best_objective:.2f}")
        print(f"Random Restart Hill Climbing Selesai, Total Duration: {tot_duration:.2f}s")
        return best_state, all_objective_history, tot_duration, iterations_per_restart

        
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

    def run(self):
        for trial in range(10):
            initial_state, initial_state_objective, final_state, final_objective, iterations, duration, objective_history = self.steepest_ascent(self.problem)
            print(f"Trial {trial + 1}:")
            print("Initial State:", initial_state)
            print("Initial Objective Value:", initial_state_objective)
            print("Final State:", final_state)
            print("Final Objective Value:", final_objective)
            print("Iterations:", iterations)
            print("Duration:", duration)
            print("Objective History:", objective_history)
            print()
