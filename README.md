# 🎯 Bin Packing Problem Solver

A comprehensive solution for the Bin Packing Problem using multiple optimization algorithms with both CLI and GUI interfaces.

## Features

- **Three Optimization Algorithms:**
  - 🧬 Genetic Algorithm
  - 🔥 Simulated Annealing
  - ⛰️ Hill Climbing (Steepest Ascent)

- **Dual Interface:**
  - 📊 Interactive Textual UI (TUI)
  - 💻 Command Line Interface (CLI)

## Project Structure

```
Tubes1AI_IF3070/
├── src/
│   ├── algorithms/
│   │   ├── __init__.py
│   │   ├── bin_packing_problem.py
│   │   ├── Genetic_algorithm.py
│   │   ├── simulated_annealing.py
│   │   ├── steepest_ascent.py
│   │   └── state.py
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   ├── app.tcss (CSS styling)
│   │   ├── screens/
│   │   │   ├── __init__.py
│   │   │   ├── main_screen.py
│   │   │   ├── input_screen.py
│   │   │   └── results_screen.py
│   │   └── widgets/
│   │       ├── __init__.py
│   │       ├── algorithm_selector.py
│   │       ├── container_display.py
│   │       └── statistics_panel.py
│   └── utils/
│       ├── __init__.py
│       └── helpers.py
├── main.py
├── requirements.txt
└── README.md
```

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install textual rich
```

## Usage

### Running the Application

```bash
python main.py
```

You'll be prompted to choose between:
1. **GUI Mode** - Interactive Textual interface
2. **CLI Mode** - Command line output

### GUI Mode Features

#### Main Menu
- Configure problem parameters
- Run all algorithms
- View detailed results
- Compare algorithm performance

#### Configure Problem
- Set container capacity
- Add/remove items with ID and size
- Default sample data included

#### Results View
- Tabbed interface for each algorithm
- Detailed container contents
- Statistics (H-value, fitness, utilization)
- Comparison table across all algorithms

### Keyboard Shortcuts

- `q` - Quit application
- `h` - Return to home screen
- Arrow keys - Navigate menus
- Enter - Select button/option

## Algorithm Details

### Genetic Algorithm
- Population-based optimization
- Uses crossover and mutation
- Parameters: population_size=10, generations=100

### Simulated Annealing
- Temperature-based probabilistic search
- Parameters: max_iterations=1000, cooling_rate=0.995

### Hill Climbing
- Steepest ascent variant
- Evaluates all neighbors
- Selects best improvement

## Example Output

The GUI displays:
- Number of containers used
- H-value (optimization cost)
- Container utilization percentages
- Detailed item placement
- Algorithm comparison

## Requirements

- Python 3.10+
- textual >= 0.40.0
- rich >= 13.0.0

## Development

### Adding New Algorithms

1. Create algorithm class in `src/algorithms/`
2. Add import to `src/algorithms/__init__.py`
3. Update screens to include new algorithm
4. Modify comparison table

### Customizing UI

- Edit `src/ui/app.tcss` for styling
- Modify screen layouts in `src/ui/screens/`
- Create custom widgets in `src/ui/widgets/`

## License

Educational project for AI coursework.

## Contributors

Tubes1AI_IF3070 Team