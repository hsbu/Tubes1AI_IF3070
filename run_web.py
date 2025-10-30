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

def create_temperature_plot_base64(temp_history, color, title):
    plt.figure(figsize=(10, 6))
    plt.plot(temp_history, linewidth=2.5, color=color)
    plt.xlabel('Iteration', fontsize=12)
    plt.ylabel('Temperature (e^(-ΔE/T))', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=120, bbox_inches='tight')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{image_base64}"

def create_ga_plot_base64(best_history, avg_history, title):
    plt.figure(figsize=(10, 6))
    plt.plot(best_history, linewidth=2.5, color='#3498db', label='Best Objective')
    plt.plot(avg_history, linewidth=2.5, color='#e74c3c', label='Average Objective', linestyle='--')
    plt.xlabel('Generation', fontsize=12)
    plt.ylabel('Objective Function', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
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
        initial_method = request.form.get('initial_method', 'first_fit')
        
        # Get Genetic Algorithm parameters from form
        ga_population = int(request.form.get('ga_population', 50))
        ga_generations = int(request.form.get('ga_generations', 100))

        items_dict = json.loads(items_json_str)
        if not isinstance(items_dict, dict):
            raise ValueError("Format JSON barang harus berupa objek {\"id\": size}.")
            
        items_list = [{"id": k, "ukuran": v} for k, v in items_dict.items()]
        
        problem = BinPackingProblem(kapasitas_kontainer=capacity, barang=items_list)

        if initial_method == 'first_fit':
            shared_initial_state = problem.first_fit_initialization()
        else:
            shared_initial_state = problem.random_initialization()
        
        initial_cost = problem.objective_function(shared_initial_state)
        
        # Simulated Annealing - returns: solution, objective_history, duration, temperature_history, stuck_count
        sa_max_iterations = 5000
        sa = SimulatedAnnealing(problem, max_iterations=sa_max_iterations, cooling_rate=0.995)
        sa_solution, sa_history, sa_duration, sa_temp_history, sa_stuck_count = sa.run(initial_state=shared_initial_state)
        sa_cost = problem.objective_function(sa_solution)
        
        # Genetic Algorithm - returns: solution, best_history, duration, avg_history, best_history (duplicate)
        ga = GeneticAlgorithm(problem, generations=ga_generations, population_size=ga_population)
        ga_solution, ga_best_history, ga_duration, ga_avg_history, _ = ga.run(initial_state=shared_initial_state)
        ga_cost = problem.objective_function(ga_solution)
        
        hc = HillClimbing(problem)
        hc_solution, hc_history, hc_duration = hc.steepest_ascent(initial_state=shared_initial_state)
        hc_cost = problem.objective_function(hc_solution)
        
        sideway_solution, sideway_history, sideway_duration = hc.sideway(max_sideways=50, initial_state=shared_initial_state)
        sideway_cost = problem.objective_function(sideway_solution)
        
        stochastic_solution, stochastic_history, stochastic_duration = hc.stochastic(initial_state=shared_initial_state)
        stochastic_cost = problem.objective_function(stochastic_solution)
        
        rhc_max_restarts = 10;
        random_restart_solution, random_restart_history, random_restart_duration = hc.random_restart(max_restarts=rhc_max_restarts, initial_state=shared_initial_state)
        random_restart_cost = problem.objective_function(random_restart_solution)
        
        plt.style.use('seaborn-v0_8-darkgrid')
        
        # Create plots for Simulated Annealing (objective + temperature)
        sa_plot = create_plot_base64(sa_history, '#e74c3c', 'SA: Objective Function vs Iteration')
        sa_temp_plot = create_temperature_plot_base64(sa_temp_history, '#e67e22', 'SA: Temperature vs Iteration')
        
        # Create plot for Genetic Algorithm (best + average)
        ga_plot = create_ga_plot_base64(ga_best_history, ga_avg_history, 'GA: Best and Average Objective vs Generation')
        
        # Create plots for Hill Climbing variants
        shc_plot = create_plot_base64(hc_history, '#2ecc71', 'Steepest Ascent HC: Objective vs Iteration')
        sdhc_plot = create_plot_base64(sideway_history, '#f39c12', 'Sideways HC: Objective vs Iteration')
        sthc_plot = create_plot_base64(stochastic_history, '#9b59b6', 'Stochastic HC: Objective vs Iteration')
        rhc_plot = create_plot_base64(random_restart_history, '#1abc9c', 'Random Restart HC: Objective vs Iteration')
        
        initial_method_name = "First Fit" if initial_method == 'first_fit' else "Random Initialization"

        stats_list = [
            {
                "name": f"{initial_method_name} (Initial State)",
                "bins": len(shared_initial_state),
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
            "initial": helper_format_solution(problem, shared_initial_state),
            
            "sa": helper_format_solution(problem, sa_solution),
            "ga": helper_format_solution(problem, ga_solution),
            "shc": helper_format_solution(problem, hc_solution),
            "sdhc": helper_format_solution(problem, sideway_solution),
            "sthc": helper_format_solution(problem, stochastic_solution),
            "rhc": helper_format_solution(problem, random_restart_solution),
            
            "sa_plot": sa_plot,
            "sa_temp_plot": sa_temp_plot,
            "sa_stuck_count": sa_stuck_count,
            "ga_plot": ga_plot,
            "shc_plot": shc_plot,
            "sdhc_plot": sdhc_plot,
            "sthc_plot": sthc_plot,
            "rhc_plot": rhc_plot,
            
            "sa_duration": f"{sa_duration:.2f}",
            "ga_duration": f"{ga_duration:.2f}",
            "shc_duration": f"{hc_duration:.2f}",
            "sdhc_duration": f"{sideway_duration:.2f}",
            "sthc_duration": f"{stochastic_duration:.2f}",
            "rhc_duration": f"{random_restart_duration:.2f}",
            
            "sa_iterations": sa_max_iterations,
            "ga_population": ga_population,
            "ga_generations": ga_generations,
            "shc_iterations": len(hc_history) - 1, 
            "sdhc_iterations": len(sideway_history) - 1,
            "sthc_iterations": len(stochastic_history) - 1,
            "rhc_restarts": rhc_max_restarts,
            "rhc_total_iterations": len(random_restart_history) - 1,
            "initial_method_name": initial_method_name
        }
        
        return render_template('results.html', results=results_data)

    except Exception as e:
        return render_template('index.html', error=f"Terjadi Error: {e}")

if __name__ == '__main__':
    app.run(debug=True, port=5001)