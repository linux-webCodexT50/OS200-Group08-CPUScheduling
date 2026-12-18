"""Entry point for the Module 3 MLFQ simulator. Owner: Abraham Kyere."""

import argparse

from src.loader import load_processes
from src.module3_mlfq import run_mlfq


def run_cli(
    input_file: str,
    mlfq_quantums: tuple[int, ...] = (2, 4),
    cs_cost: int = 1,
    save_chart: str = "",
) -> None:
    processes = load_processes(input_file)
    result = run_mlfq(processes, quantums=mlfq_quantums, context_switch_cost=cs_cost)

    print(f"\n{result.algorithm_name}")
    print(f"Average waiting time: {result.avg_waiting_time:.2f}")
    print(f"Average turnaround time: {result.avg_turnaround_time:.2f}")
    print(f"Average response time: {result.avg_response_time:.2f}")
    print(f"Context switches: {result.context_switches}")
    print(f"CPU utilization: {result.cpu_utilization:.2f}%")
    print("\nPer-process metrics")
    print("PID  Arrival  Burst  Completion  Turnaround  Waiting  Response")
    for metric in result.process_metrics:
        print(
            f"{metric.pid:<4} {metric.arrival_time:>7} {metric.burst_time:>6} "
            f"{metric.completion_time:>11} {metric.turnaround_time:>11} "
            f"{metric.waiting_time:>8} {metric.response_time:>9}"
        )

    if save_chart:
        from src.ui_charts import save_static_chart

        save_static_chart(result, save_chart)
        print(f"\nSaved MLFQ Gantt chart to: {save_chart}")


def main() -> None:
    parser = argparse.ArgumentParser(description="OS200 Group 08 - Module 3 MLFQ Simulator")
    parser.add_argument("--file", default="data/test1_standard.csv", help="Path to CSV or JSON process file")
    parser.add_argument(
        "--mlfq-quantums",
        nargs="+",
        type=int,
        default=(2, 4),
        help="Time quantum for each MLFQ round-robin queue; the lowest queue uses FCFS",
    )
    parser.add_argument("--cs-cost", type=int, default=1, help="MLFQ context-switch cost")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode instead of launching GUI")
    parser.add_argument("--save-chart", default="", help="Optional PNG path to save the MLFQ Gantt chart")
    args = parser.parse_args()

    if args.cli:
        run_cli(
            input_file=args.file,
            mlfq_quantums=tuple(args.mlfq_quantums),
            cs_cost=args.cs_cost,
            save_chart=args.save_chart,
        )
    else:
        from src.ui_charts import launch_gui

        launch_gui(default_file=args.file)


if __name__ == "__main__":
    main()
