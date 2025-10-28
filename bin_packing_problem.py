import random
from typing import List, Dict

from sklearn import neighbors

class BinPackingProblem:
    def __init__(self, kapasitas_kontainer: int, barang: List[Dict]):
        
        self.kapasitas_kontainer = kapasitas_kontainer
        self.barang_dict = {item['id']: item['ukuran'] for item in barang}
        
    def objective_function(self, state: List[List[str]]) -> float:
        overloaded_containers_count = 0
        
        wasted_space = 0
        
        num_containers = len(state)
        
        for container in state:
            if container:
                container_load = sum(self.barang_dict[item_id] for item_id in container)
                
                if container_load > self.kapasitas_kontainer:
                    overloaded_containers_count += 1
                else:    
                    wasted_space += self.kapasitas_kontainer - container_load
        
        container_count_penalty = num_containers * 100
        overload_penalty = overloaded_containers_count * 10000
        
        h_value = overload_penalty + container_count_penalty + wasted_space
        
        return h_value
    
    def is_valid_state(self, state: List[List[str]]) -> bool:
        for container in state:
            container_load = sum(self.barang_dict[item_id] for item_id in container)
            if container_load > self.kapasitas_kontainer:
                return False
        return True
    
    def first_fit_initialization(self) -> List[List[str]]:
        containers = []
        
        for item_id, item_size in self.barang_dict.items():
            placed = False
            
            for container in containers:
                current_load = sum(self.barang_dict[existing_id] for existing_id in container)
                if current_load + item_size <= self.kapasitas_kontainer:
                    container.append(item_id)
                    placed = True
                    break
            
            if not placed:
                containers.append([item_id])
        
        return containers
    
    def random_initialization(self) -> List[List[str]]:
        items = list(self.barang_dict.keys())
        random.shuffle(items)
        
        containers = []
        for item_id in items:
            item_size = self.barang_dict[item_id]
            placed = False
            
            random.shuffle(containers)
            for container in containers:
                current_load = sum(self.barang_dict[existing_id] for existing_id in container)
                if current_load + item_size <= self.kapasitas_kontainer:
                    container.append(item_id)
                    placed = True
                    break
            
            if not placed:
                containers.append([item_id])
        
        return containers
    
    def get_neighbors(self, state: List[List[str]]) -> List[List[List[str]]]:
        neighbors = []
        for i in range(len(state)):
            for j in range(len(state[i])):
                for k in range(len(state)):
                    if i != k:
                        new_state = self.swap(state, i, j, k)
                        neighbors.append(new_state)
        return neighbors

    def swap(self, state: List[List[str]], a: int, item_idx: int, b: int) -> List[List[str]]:
        new_state = []
        for container in state:
            new_state.append(container.copy())
        item = new_state[a].pop(item_idx)
        new_state[b].append(item)
        new_state = [container for container in new_state if container]
        return new_state

        
    