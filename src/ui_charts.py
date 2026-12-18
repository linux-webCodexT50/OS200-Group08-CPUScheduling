"""
Gantt charts and comparison controls for the CPU scheduling simulator.
"""

from typing import List

import matplotlib
from matplotlib.figure import Figure
import matplotlib.patches as mpatches

from src.comparison import format_comparison_table
from src.loader import load_processes
from src.models import SimulationResult
from src.module1_fcfs_sjf import run_fcfs, run_sjf, run_srtf


def _build_color_map(results: List[SimulationResult]) -> dict:
    pids = sorted(
        {
            s.pid
            for r in results
            for s in r.timeline
            if s.pid != "IDLE"
        }
    )
    palette = [
        "#2563EB", "#16A34A", "#D97706", "#DC2626",
        "#7C3AED", "#0891B2", "#DB2777", "#4F46E5",
        "#059669", "#EA580C",
    ]
    cmap = {pid: palette[i % len(palette)] for i, pid in enumerate(pids)}
    cmap["IDLE"] = "#E5E7EB"
    return cmap


def plot_results_on_figure(fig: Figure, results: List[SimulationResult]) -> None:
    """Draw Gantt charts (top) and Avg Wait/Turnaround comparison (bottom) on a Matplotlib Figure."""
    fig.clear()
    ax_gantt = fig.add_subplot(2, 1, 1)
    ax_bar = fig.add_subplot(2, 1, 2)

    cmap = _build_color_map(results)

    # --- 1. Gantt Chart for All Algorithms ---
    y_labels = [r.algorithm_name for r in results]
    for idx, res in enumerate(results):
        for s in res.timeline:
            width = s.end - s.start
            if width <= 0:
                continue
            color = cmap.get(s.pid, "#6B7280")
            ax_gantt.barh(
                idx,
                width,
                left=s.start,
                height=0.6,
                color=color,
                edgecolor="white",
                linewidth=0.6,
            )
            if width >= 1 and s.pid != "IDLE":
                ax_gantt.text(
                    s.start + width / 2,
                    idx,
                    s.pid,
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=7.5,
                    fontweight="bold",
                )

    ax_gantt.set_yticks(range(len(y_labels)))
    ax_gantt.set_yticklabels(y_labels, fontsize=8.5)
    ax_gantt.invert_yaxis()
    ax_gantt.set_xlabel("Time Units")
    ax_gantt.set_title("Step-by-Step Gantt Chart Across Algorithms", fontweight="bold", pad=26)
    ax_gantt.grid(axis="x", linestyle="--", alpha=0.4)

    legend_handles = [
        mpatches.Patch(color=color, label=pid)
        for pid, color in cmap.items()
    ]
    ax_gantt.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=min(len(legend_handles), 8),
        fontsize=7.5,
        framealpha=0.9,
    )

    # --- 2. Comparison Bar Chart ---
    x = list(range(len(results)))
    width = 0.35
    avg_waits = [r.avg_waiting_time for r in results]
    avg_tats = [r.avg_turnaround_time for r in results]

    bars1 = ax_bar.bar([i - width / 2 for i in x], avg_waits, width, label="Avg Waiting Time", color="#2563EB")
    bars2 = ax_bar.bar([i + width / 2 for i in x], avg_tats, width, label="Avg Turnaround Time", color="#16A34A")

    for bar in list(bars1) + list(bars2):
        h = bar.get_height()
        ax_bar.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.2,
            f"{h:.1f}",
            ha="center",
            va="bottom",
            fontsize=7.5,
        )

    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels([r.algorithm_name for r in results], rotation=15, ha="right", fontsize=8)
    ax_bar.set_ylabel("Time Units")
    ax_bar.set_title("Average Waiting Time vs. Average Turnaround Time", fontweight="bold")
    ax_bar.legend(fontsize=8.5)
    ax_bar.grid(axis="y", linestyle="--", alpha=0.4)

    fig.tight_layout(pad=2.0)


def save_static_chart(results: List[SimulationResult], output_path: str) -> None:
    """Save Gantt + Comparison chart to a PNG file (useful for headless runs or reports)."""
    matplotlib.use("Agg", force=True)
    fig = Figure(figsize=(12, 8), dpi=150)
    plot_results_on_figure(fig, results)
    fig.savefig(output_path, bbox_inches="tight")


def launch_gui(default_file: str = "data/test1_standard.csv") -> None:
    """Launch the interactive Tkinter + Matplotlib simulator."""
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    root = tk.Tk()
    root.title("OS200 Group 08 - CPU Scheduling Simulator (Option 1)")
    root.geometry("1180x820")

    # --- Control Panel ---
    ctrl_frame = ttk.LabelFrame(root, text="Simulation Controls", padding=10)
    ctrl_frame.pack(fill=tk.X, padx=10, pady=6)

    file_var = tk.StringVar(value=default_file)

    ttk.Label(ctrl_frame, text="Input File:").grid(row=0, column=0, sticky=tk.W, padx=4)
    ttk.Entry(ctrl_frame, textvariable=file_var, width=32).grid(row=0, column=1, padx=4)

    def browse_file() -> None:
        chosen = filedialog.askopenfilename(
            filetypes=[("CSV and JSON", "*.csv *.json"), ("All files", "*.*")]
        )
        if chosen:
            file_var.set(chosen)
            run_and_refresh()

    ttk.Button(ctrl_frame, text="Browse...", command=browse_file).grid(row=0, column=2, padx=4)

    # --- Chart Area ---
    fig = Figure(figsize=(11, 6.2), dpi=100)
    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

    # --- Comparison Table Text Box ---
    table_frame = ttk.LabelFrame(root, text="Comparison Table", padding=6)
    table_frame.pack(fill=tk.X, padx=10, pady=(0, 8))
    table_text = tk.Text(table_frame, height=9, font=("Courier New", 9))
    table_text.pack(fill=tk.X)

    def run_and_refresh() -> None:
        try:
            procs = load_processes(file_var.get())
            results = [
                run_fcfs(procs),
                run_sjf(procs),
                run_srtf(procs),
            ]
            plot_results_on_figure(fig, results)
            canvas.draw()

            table_text.delete("1.0", tk.END)
            table_text.insert(tk.END, format_comparison_table(results))
        except Exception as exc:
            messagebox.showerror("Simulation Error", str(exc))

    ttk.Button(ctrl_frame, text="Run / Update Simulation", command=run_and_refresh).grid(
        row=0, column=3, padx=14, sticky=tk.EW
    )

    run_and_refresh()
    root.mainloop()
