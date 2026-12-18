# OS200 Group 08 — CPU Scheduling Simulator

An interactive CPU scheduling simulator built in Python for OS200. It compares Round Robin and Priority Scheduling with Aging on CSV/JSON workloads, with Gantt charts, a metrics table, and live parameter controls.

## Included Algorithms
- **Module 2 owner:** Oti
- Round Robin with a configurable time quantum.
- Non-preemptive Priority Scheduling with configurable aging.

## Installation
1. Ensure Python 3.10+ is installed (with Tkinter support, included in standard Python installers).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run
### Interactive GUI (Recommended)
Launches the visual Gantt chart, comparison bar chart, metrics table, and live parameter controls (Time Quantum and Aging Interval):
```bash
python main.py
```

### Command-Line Mode (CLI)
Run both scheduling algorithms on a specific input file and print the comparison table:
```bash
python main.py --cli --file data/test1_standard.csv --quantum 4 --aging 5
```
To also export a PNG chart in CLI mode:
```bash
python main.py --cli --file data/test2_mixed.json --save-chart output_chart.png
```

## Included Test Datasets (`data/`)
- `data/test1_standard.csv` — Standard multi-process workload.
- `data/test2_mixed.json` — JSON workload with staggered arrivals and varied priorities.
- `data/test3_edge_case.csv` — Edge-case workload featuring simultaneous arrivals (`t=0`), a CPU idle gap (`t=15..20`), and mixed burst lengths.

## How to Run Unit Tests
Unit tests verify hand-worked examples for both included algorithms:
```bash
python -m unittest discover -s tests -v
```
