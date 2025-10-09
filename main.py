from bin_packing_problem import BinPackingProblem
from steepest_ascent import HillClimbing
import matplotlib.pyplot as plt

def main():
    input_data = {
        "kapasitas_kontainer": 100,
        "barang": [
            {"id": "BRG001", "ukuran": 40},
            {"id": "BRG002", "ukuran": 55},
            {"id": "BRG003", "ukuran": 25},
            {"id": "BRG004", "ukuran": 60},
            {"id": "BRG005", "ukuran": 30},
            {"id": "BRG006", "ukuran": 45},
            {"id": "BRG007", "ukuran": 50}
        ]
    }
    
    problem = BinPackingProblem(input_data["kapasitas_kontainer"], input_data["barang"])
    hc = HillClimbing(problem)
    a = hc.get_successor(problem.first_fit_initialization())
    print(a)
    for i in range(len(a)):
        print(problem.objective_function(a[i]))
if __name__ == "__main__":
    main()