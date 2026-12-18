# OS200 Group 08 - Module 3 MLFQ Simulator

An interactive CPU scheduling simulator focused on Module 3's Multilevel Feedback Queue (MLFQ), with configurable queue quantums, context-switch cost, a Gantt chart, and process metrics.

## Module 3 ownership

**Owner:** Abraham Kyere
**Responsibilities:** MLFQ scheduling, context-switch cost, unit tests, and this module's visual simulator.

## Installation

Use Python 3.10 or newer with Tkinter available. Install the project dependency:

```bash
python -m pip install -r requirements.txt
```

## Run

Launch the interactive GUI:

```bash
python main.py
```

Run MLFQ in the terminal:

```bash
python main.py --cli --file data/test1_standard.csv --mlfq-quantums 2 4 --cs-cost 1
```

Export the MLFQ Gantt chart as a PNG:

```bash
python main.py --cli --file data/test2_mixed.json --save-chart output_chart.png
```

The GUI and CLI allow the MLFQ queue quantums and context-switch cost to be changed. Each configured quantum controls a round-robin queue; the lowest queue uses FCFS.

## Test inputs

- `data/test1_standard.csv` - Standard workload.
- `data/test2_mixed.json` - JSON workload with staggered arrivals and varied burst lengths.
- `data/test3_edge_case.csv` - Simultaneous arrivals followed by a CPU idle gap and later arrivals.

## Tests

Run the Module 3 unit tests:

```bash
python -m unittest discover -s tests -v
```
