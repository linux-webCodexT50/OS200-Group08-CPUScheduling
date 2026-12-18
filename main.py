"""
OS200 Group 08 - CPU Scheduling Simulator Entry Point
"""

import argparse

from src.comparison import print_comparison_table
from src.loader import load_processes
from src.module1_fcfs_sjf import run_fcfs, run_sjf, run_srtf


def run_cli(
    input_file: str,
    save_chart: str = "",
) -> None:
    processes = load_processes(input_file)
    results = [
        run_fcfs(processes),
        run_sjf(processes),
        run_srtf(processes),
    ]
    print_comparison_table(results)

    if save_chart:
        from src.ui_charts import save_static_chart

        save_static_chart(results, save_chart)
        print(f"\nSaved visual chart to: {save_chart}")


def main() -> None:
    parser = argparse.ArgumentParser(description="OS200 Group 08 - CPU Scheduling Simulator")
    parser.add_argument("--file", default="data/test1_standard.csv", help="Path to CSV or JSON process file")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode instead of launching GUI")
    parser.add_argument("--save-chart", default="", help="Optional PNG path to save Gantt & comparison charts")
    args = parser.parse_args()

    if args.cli:
        run_cli(
            input_file=args.file,
            save_chart=args.save_chart,
        )
    else:
        from src.ui_charts import launch_gui

        launch_gui(default_file=args.file)


if __name__ == "__main__":
    main()
