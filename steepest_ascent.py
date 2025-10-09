from typing import List, Dict
import time
import matplotlib.pyplot as plt
from bin_packing_problem import BinPackingProblem

class HillClimbing:
    def __init__(self, prob : BinPackingProblem):
        self.problem = prob
    
    def swap_item(self, state: List[List[str]], a: int, item_idx: int, b: int) -> List[List[str]]: # one state
        new_state = [container.copy() for container in state]
        item = new_state[a].pop(item_idx)
        new_state[b].append(item)
        new_state = [container for container in new_state if container]
        return new_state

    # probably ada masalah di sini
    def get_successor(self, state: List[List[str]]) -> List[List[List[str]]]: #list of states
        successors = []
        for i in range(len(state)):
            for j in range(len(state[i])):
                for k in range(len(state)):
                    if i != k:
                        successor = self.swap_item(state, i, j, k)
                        if self.problem.is_valid_state(successor):
                            successors.append(successor)
        return successors

    def steepest_ascent(self):
        start_time = time.time()
        initial_state = self.problem.first_fit_initialization()
        cur_state = self.problem.first_fit_initialization()
        cur_objective = self.problem.objective_function(cur_state)
        objective_history = []
        objective_history.append(cur_objective)
        neighbors = self.get_successor(cur_state)
        iterations = 0
        #gak pernah masuk ke loop ini kayaknya
        for i in range(len(neighbors)):
            neighbor = neighbors[i]
            neighbor_objective = self.problem.objective_function(neighbor)
            if neighbor_objective < cur_objective:
                cur_state = neighbor
                cur_objective = neighbor_objective
                objective_history.append(cur_objective)
                iterations += 1
            if neighbor_objective >= cur_objective:
                break
        duration = time.time() - start_time
        return initial_state, cur_state, cur_objective, iterations, duration, objective_history

    # def steepest_ascent(self, log = False):
    #     start_time = time.time()
    #     cur_state = self.problem.first_fit_initialization()
    #     cur_objective = self.problem.objective_function(cur_state)
    #     objective_history = [cur_objective]
    #     iterations = 0

    #     if log:
    #         print(f"Initial state: {cur_state} with objective value = {cur_objective}")

    #     while True:
    #         iterations +=1
    #         successors = self.get_successor(cur_state)

    #         best_state = None
    #         best_value = float('inf')

    #         for state in successors:
    #             value = self.problem.objective_function(state)
    #             if value < best_value:
    #                 best_value = value
    #                 best_state = state

    #         if best_value >= cur_objective:
    #             if log:
    #                 print(f"Local optimum reached at iteration {iterations}")
    #             break
            
    #         cur_state = best_state
    #         cur_objective = best_value
    #         objective_history.append(cur_objective)
    #         if log:
    #             print(f"Iteration {iterations}: {cur_state} with objective value = {cur_objective}")

    #     duration = time.time() - start_time

    #     return cur_state, cur_objective, iterations, duration, objective_history