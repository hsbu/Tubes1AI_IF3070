import json
from flask import Flask, render_template, request, jsonify
from src.algorithms.bin_packing_problem import BinPackingProblem
from src.algorithms.simulated_annealing import SimulatedAnnealing
from src.algorithms.Genetic_algorithm import GeneticAlgorithm
from src.algorithms.steepest_ascent import HillClimbing

app = Flask(__name__)

def helper_format_solution(problem, solution_list):
    """
    Helper untuk mengubah daftar ID item menjadi daftar yang lebih detail
    untuk ditampilkan di HTML.
    """
    formatted_bins = []
    if not solution_list:
        return []
        
    for i, bin_items in enumerate(solution_list):
        if not bin_items:
            continue
        
        try:
            total_weight = sum(problem.barang_dict[item] for item in bin_items)
            items_str = " | ".join(bin_items)
            formatted_bins.append({
                "id": i + 1,
                "items_str": items_str,
                "total_weight": total_weight,
                "capacity": problem.kapasitas_kontainer
            })
        except KeyError as e:
            print(f"Error: Item {e} not found in problem.barang_dict. Skipping bin.")
            continue
    return formatted_bins

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/load_sample')
def load_sample():
    try:
        with open('sample_data.json', 'r') as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/run', methods=['POST'])
def run_algorithms():
    try:
        capacity = int(request.form['capacity'])
        items_json_str = request.form['items_json']

        items_dict = json.loads(items_json_str)
        if not isinstance(items_dict, dict):
            raise ValueError("Format JSON barang harus berupa objek {\"id\": size}.")
            
        items_list = [{"id": k, "ukuran": v} for k, v in items_dict.items()]
        
        problem = BinPackingProblem(kapasitas_kontainer=capacity, barang=items_list)

        initial_solution = problem.first_fit_initialization()
        initial_cost = problem.objective_function(initial_solution)
        
        sa = SimulatedAnnealing(problem, max_iterations=1000, cooling_rate=0.995)
        sa_solution = sa.run()
        sa_cost = problem.objective_function(sa_solution)
        
        ga = GeneticAlgorithm(problem, generations=100, population_size=50)
        ga_solution = ga.run()
        ga_cost = problem.objective_function(ga_solution)
        
        hc = HillClimbing(problem)
        hc_solution = hc.steepest_ascent()
        hc_cost = problem.objective_function(hc_solution)

        stats_list = [
            {
                "name": "First Fit (Awal)",
                "bins": len(initial_solution),
                "cost": f"{initial_cost:.2f}",
                "improvement": f"0.00"
            },
            {
                "name": "Simulated Annealing",
                "bins": len(sa_solution),
                "cost": f"{sa_cost:.2f}",
                "improvement": f"{initial_cost - sa_cost:.2f}"
            },
            {
                "name": "Genetic Algorithm",
                "bins": len(ga_solution),
                "cost": f"{ga_cost:.2f}",
                "improvement": f"{initial_cost - ga_cost:.2f}"
            },
            {
                "name": "Hill Climbing",
                "bins": len(hc_solution),
                "cost": f"{hc_cost:.2f}",
                "improvement": f"{initial_cost - hc_cost:.2f}"
            }
        ]
        
        results_data = {
            "stats_list": stats_list,
            "initial": helper_format_solution(problem, initial_solution),
            "sa": helper_format_solution(problem, sa_solution),
            "ga": helper_format_solution(problem, ga_solution),
            "hc": helper_format_solution(problem, hc_solution)
        }
        
        return render_template('results.html', results=results_data)

    except Exception as e:
        return render_template('index.html', error=f"Terjadi Error: {e}")

if __name__ == '__main__':
    app.run(debug=True, port=5001)