# OS200 Group 08 — CPU Scheduling Simulator (Option 1)

An interactive CPU scheduling simulator built in Python for OS200. It compares First-Come, First-Served (FCFS), non-preemptive Shortest Job First (SJF), and preemptive Shortest Remaining Time First (SRTF) on shared CSV/JSON workloads with Gantt charts and a combined metrics table.

## Installation
1. Ensure Python 3.10+ is installed (with Tkinter support, included in standard Python installers).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run
### Interactive GUI (Recommended)
Launches the visual Gantt chart, comparison bar chart, and metrics table:
```bash
python main.py
```

### Command-Line Mode (CLI)
Run all three algorithms on a specific input file and print the comparison table:
```bash
python main.py --cli --file data/test1_standard.csv
```
To also export a PNG chart in CLI mode:
```bash
python main.py --cli --file data/test2_mixed.json --save-chart output_chart.png
```

## Included Test Datasets (`data/`)
- `data/test1_standard.csv` — Standard multi-process workload.
- `data/test2_mixed.json` — JSON workload with staggered arrivals and varied burst lengths.
- `data/test3_edge_case.csv` — Edge-case workload featuring simultaneous arrivals (`t=0`), a CPU idle gap (`t=15..20`), and mixed burst lengths.

## How to Run Unit Tests
Run the unit tests for the scheduling algorithms and file loader:
```bash
python -m unittest discover -s tests -v
```
