import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import base64
from io import BytesIO
from flask import Flask, render_template, request, jsonify
from src.algorithms.bin_packing_problem import BinPackingProblem
from src.algorithms.simulated_annealing import SimulatedAnnealing
from src.algorithms.Genetic_algorithm import GeneticAlgorithm
from src.algorithms.Hill_climbing import HillClimbing

app = Flask(__name__)

def create_plot_base64(history, color, title):
    plt.figure(figsize=(10, 6))
    plt.plot(history, linewidth=2.5, color=color)
    plt.xlabel('Iteration', fontsize=12)
    plt.ylabel('Objective Function', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=120, bbox_inches='tight')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{image_base64}"

def helper_format_solution(problem, solution_list):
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
        
        sa = SimulatedAnnealing(problem, max_iterations=500, cooling_rate=0.993)
        sa_solution, sa_history = sa.run()
        sa_cost = problem.objective_function(sa_solution)
        
        ga = GeneticAlgorithm(problem, generations=100, population_size=50)
        ga_solution, ga_history = ga.run()
        ga_cost = problem.objective_function(ga_solution)
        
        hc = HillClimbing(problem)
        hc_solution, hc_history = hc.steepest_ascent()
        hc_cost = problem.objective_function(hc_solution)
        
        sideway_solution, sideway_history = hc.sideway(max_sideways=50)
        sideway_cost = problem.objective_function(sideway_solution)
        
        stochastic_solution, stochastic_history = hc.stochastic()
        stochastic_cost = problem.objective_function(stochastic_solution)
        
        random_restart_solution, random_restart_history = hc.random_restart(max_restarts=10)
        random_restart_cost = problem.objective_function(random_restart_solution)
        
        plt.style.use('seaborn-v0_8-darkgrid')
        
        sa_plot = create_plot_base64(sa_history, '#e74c3c', 'Simulated Annealing Convergence')
        ga_plot = create_plot_base64(ga_history, '#3498db', 'Genetic Algorithm Convergence')
        shc_plot = create_plot_base64(hc_history, '#2ecc71', 'Steepest Ascent Hill Climbing Convergence')
        sdhc_plot = create_plot_base64(sideway_history, '#f39c12', 'Sideways Hill Climbing Convergence')
        sthc_plot = create_plot_base64(stochastic_history, '#9b59b6', 'Stochastic Hill Climbing Convergence')
        rhc_plot = create_plot_base64(random_restart_history, '#1abc9c', 'Random Restart Hill Climbing Convergence')
        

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
                "name": "Steepest Ascent Hill Climbing",
                "bins": len(hc_solution),
                "cost": f"{hc_cost:.2f}",
                "improvement": f"{initial_cost - hc_cost:.2f}"
            },
            {
                "name": "Sideway Hill Climbing",
                "bins": len(sideway_solution),
                "cost": f"{sideway_cost:.2f}",
                "improvement": f"{initial_cost - sideway_cost:.2f}"
            },
            {
                "name": "Stochastic Hill Climbing",
                "bins": len(stochastic_solution),
                "cost": f"{stochastic_cost:.2f}",
                "improvement": f"{initial_cost - stochastic_cost:.2f}"
            },
            {
                "name": "Random Restart Hill Climbing",
                "bins": len(random_restart_solution),
                "cost": f"{random_restart_cost:.2f}",
                "improvement": f"{initial_cost - random_restart_cost:.2f}"
            }
        ]
        
        results_data = {
            "stats_list": stats_list,
            "initial": helper_format_solution(problem, initial_solution),
            "sa": helper_format_solution(problem, sa_solution),
            "ga": helper_format_solution(problem, ga_solution),
            "shc": helper_format_solution(problem, hc_solution),
            "sdhc": helper_format_solution(problem, sideway_solution),
            "sthc": helper_format_solution(problem, stochastic_solution),
            "rhc": helper_format_solution(problem, random_restart_solution),
            "sa_plot": sa_plot,
            "ga_plot": ga_plot,
            "shc_plot": shc_plot,
            "sdhc_plot": sdhc_plot,
            "sthc_plot": sthc_plot,
            "rhc_plot": rhc_plot
        }
        
        return render_template('results.html', results=results_data)

    except Exception as e:
        return render_template('index.html', error=f"Terjadi Error: {e}")

if __name__ == '__main__':
    app.run(debug=True, port=5001)