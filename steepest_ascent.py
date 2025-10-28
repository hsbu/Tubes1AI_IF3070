from typing import List, Dict
import random
import time
import matplotlib.pyplot as plt
from bin_packing_problem import BinPackingProblem

class HillClimbing:
    def __init__(self, prob : BinPackingProblem):
        self.problem = prob

    def steepest_ascent(self):
        start_time = time.time()
        cur_state = self.problem.random_initialization()
        initial_state = cur_state.copy()
        initial_state_objective = self.problem.objective_function(initial_state)
        cur_objective = self.problem.objective_function(cur_state)
        objective_history = [cur_objective]
        iterations = 0

        while True:
            iterations += 1
            neighbors = self.get_all_neighbors(cur_state)

            print(f"\n--- Iteration {iterations} ---")
            print(f"Generated {len(neighbors)} neighbors")
            print(f"Current objective: {cur_objective}")

            best_state = None
            best_value = float('inf')
            valid_neighbors = 0
            better_neighbors = 0

            for state in neighbors:
                if self.problem.is_valid_state(state):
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

        return cur_state
    
    def get_all_neighbors(self, state: List[List[str]]) -> List[List[List[str]]]:
        neighbors = []
        
        for container_from_idx, container in enumerate(state):
            if not container:
                continue
                
            for item_idx, item_id in enumerate(container):
                # Move to existing containers
                for container_to_idx in range(len(state)):
                    if container_from_idx == container_to_idx:
                        continue
                    
                    new_state = [list(c) for c in state]
                    item = new_state[container_from_idx].pop(item_idx)
                    new_state[container_to_idx].append(item)
                    new_state = [c for c in new_state if c]
                    neighbors.append(new_state)
                
                # Move to new container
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
