"""
Module 1 - Combined Comparison Table
Owner: [Member 1 Name]
"""

from typing import List

from src.models import SimulationResult


def format_comparison_table(results: List[SimulationResult]) -> str:
    """Return a formatted comparison table of all scheduling algorithms."""
    headers = [
        "Algorithm",
        "Avg Wait",
        "Avg Turnaround",
        "Avg Response",
        "Context Switches",
        "CPU Util (%)",
    ]
    rows = [
        [
            r.algorithm_name,
            f"{r.avg_waiting_time:.2f}",
            f"{r.avg_turnaround_time:.2f}",
            f"{r.avg_response_time:.2f}",
            str(r.context_switches),
            f"{r.cpu_utilization:.2f}%",
        ]
        for r in results
    ]

    col_widths = [
        max(len(headers[i]), max((len(row[i]) for row in rows), default=0))
        for i in range(len(headers))
    ]

    sep = "+-" + "-+-".join("-" * w for w in col_widths) + "-+"
    header_line = "| " + " | ".join(headers[i].ljust(col_widths[i]) for i in range(len(headers))) + " |"

    lines = [sep, header_line, sep]
    for row in rows:
        lines.append("| " + " | ".join(row[i].ljust(col_widths[i]) for i in range(len(row))) + " |")
    lines.append(sep)
    return "\n".join(lines)


def print_comparison_table(results: List[SimulationResult]) -> None:
    print("\n=== CPU Scheduling Comparison Table ===")
    print(format_comparison_table(results))
