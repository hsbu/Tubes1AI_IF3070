from bin_packing_problem import BinPackingProblem
from Genetic_algorithm import GeneticAlgorithm
from simulated_annealing import SimulatedAnnealing
from steepest_ascent import HillClimbing

def main():
    input_data = {
        "kapasitas_kontainer": 100,
        "barang": [
            {"id": "BRG001", "ukuran": 150},  # Lebih besar dari kapasitas!
            {"id": "BRG002", "ukuran": 120},  # Lebih besar dari kapasitas!
            {"id": "BRG003", "ukuran": 30},
            {"id": "BRG004", "ukuran": 40}
        ]
    }
    
    problem = BinPackingProblem(input_data["kapasitas_kontainer"], input_data["barang"])
    
    # Genetic Algorithm
    ga = GeneticAlgorithm(problem, population_size=4, generations=100, mutation_rate=0.1, crossover_rate=0.8)
    best_solution = ga.run()
    
    # hasil Genetic Algorithm
    print("\nSolusi terbaik Genetic Algorithm")
    for i, container in enumerate(best_solution):
        print(f"Kontainer {i+1}: {container}")

    h_value = problem.objective_function(best_solution)
    fitness = ga.calculate_fitness(h_value)
    print(f"\nH-value: {h_value}")
    print(f"Fitness: {fitness}")
    print(f"Jumlah kontainer: {len(best_solution)}")

    # Simulated Annealing
    sa = SimulatedAnnealing(problem, max_iterations=1000, cooling_rate=0.995)    
    best_solution_sa = sa.run()

    # hasil Simulated Annealing
    print("\nSolusi terbaik Simulated Annealing:")
    for i, container in enumerate(best_solution_sa):
        print(f"  Kontainer {i+1}: {container}")

    h_value_sa = problem.objective_function(best_solution_sa)
    print(f"\nH-value (Biaya): {h_value_sa}")
    print(f"Jumlah kontainer: {len(best_solution_sa)}")
    
    # Hill Climbing
    sta = HillClimbing(problem)
    best_solution_sta = sta.steepest_ascent()

    # hasil Hill Climbing
    print("\nSolusi terbaik Hill Climbing:")
    for i, container in enumerate(best_solution_sta):
        print(f"  Kontainer {i+1}: {container}")

    h_value_sta = problem.objective_function(best_solution_sta)
    print(f"\nH-value (Biaya): {h_value_sta}")
    print(f"Jumlah kontainer: {len(best_solution_sta)}")

if __name__ == "__main__":
    main()