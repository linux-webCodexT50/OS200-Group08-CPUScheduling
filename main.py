"""
OS200 Group 08 - CPU Scheduling Simulator Entry Point
"""

import argparse

from src.comparison import print_comparison_table
from src.loader import load_processes
from src.module2_rr_priority import run_priority_aging, run_round_robin


def run_cli(
    input_file: str,
    quantum: int = 4,
    aging_interval: int = 5,
    save_chart: str = "",
) -> None:
    processes = load_processes(input_file)
    results = [
        run_round_robin(processes, quantum=quantum),
        run_priority_aging(processes, aging_interval=aging_interval),
    ]
    print_comparison_table(results)

    if save_chart:
        from src.ui_charts import save_static_chart

        save_static_chart(results, save_chart)
        print(f"\nSaved visual chart to: {save_chart}")


def main() -> None:
    parser = argparse.ArgumentParser(description="OS200 Group 08 - CPU Scheduling Simulator")
    parser.add_argument("--file", default="data/test1_standard.csv", help="Path to CSV or JSON process file")
    parser.add_argument("--quantum", type=int, default=4, help="Round Robin time quantum")
    parser.add_argument("--aging", type=int, default=5, help="Priority aging interval")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode instead of launching GUI")
    parser.add_argument("--save-chart", default="", help="Optional PNG path to save Gantt & comparison charts")
    args = parser.parse_args()

    if args.cli:
        run_cli(
            input_file=args.file,
            quantum=args.quantum,
            aging_interval=args.aging,
            save_chart=args.save_chart,
        )
    else:
        from src.ui_charts import launch_gui

        launch_gui(default_file=args.file)


if __name__ == "__main__":
    main()
