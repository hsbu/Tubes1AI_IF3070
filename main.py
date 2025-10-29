from bin_packing_problem import BinPackingProblem
from Genetic_algorithm import GeneticAlgorithm
from simulated_annealing import SimulatedAnnealing
from steepest_ascent import HillClimbing

def main():
    input_data = {
        "kapasitas_kontainer": 100,
        "barang": [
            {"id": "BRG001", "ukuran": 25},
            {"id": "BRG002", "ukuran": 25},
            {"id": "BRG003", "ukuran": 25},
            {"id": "BRG004", "ukuran": 25},
            {"id": "BRG005", "ukuran": 25},
            {"id": "BRG006", "ukuran": 25},
            {"id": "BRG007", "ukuran": 25},
            {"id": "BRG008", "ukuran": 25}
        ]
    }
    
    problem = BinPackingProblem(input_data["kapasitas_kontainer"], input_data["barang"])
    
    # Genetic Algorithm
    ga = GeneticAlgorithm(problem, population_size=10, generations=100)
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