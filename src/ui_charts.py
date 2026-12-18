"""
Module 3 - MLFQ Gantt Chart and Interactive Controls.
Owner: Abraham Kyere.
"""

import matplotlib
import matplotlib.patches as mpatches
from matplotlib.figure import Figure

from src.loader import load_processes
from src.models import SimulationResult
from src.module3_mlfq import run_mlfq


def _build_color_map(result: SimulationResult) -> dict[str, str]:
    pids = sorted(
        {
            segment.pid
            for segment in result.timeline
            if segment.pid not in ("IDLE", "CS")
        }
    )
    palette = [
        "#2563EB", "#16A34A", "#D97706", "#DC2626",
        "#7C3AED", "#0891B2", "#DB2777", "#4F46E5",
        "#059669", "#EA580C",
    ]
    color_map = {pid: palette[index % len(palette)] for index, pid in enumerate(pids)}
    color_map["IDLE"] = "#E5E7EB"
    color_map["CS"] = "#111827"
    return color_map


def plot_result_on_figure(fig: Figure, result: SimulationResult) -> None:
    """Draw the MLFQ Gantt chart on a Matplotlib figure."""
    fig.clear()
    axis = fig.add_subplot(1, 1, 1)
    color_map = _build_color_map(result)

    for segment in result.timeline:
        width = segment.end - segment.start
        if width <= 0:
            continue
        axis.barh(
            0,
            width,
            left=segment.start,
            height=0.6,
            color=color_map.get(segment.pid, "#6B7280"),
            edgecolor="white",
            linewidth=0.6,
        )
        if width >= 1:
            label = segment.pid
            if segment.queue_level is not None and width >= 2:
                label = f"{label}\nQ{segment.queue_level}"
            axis.text(
                segment.start + width / 2,
                0,
                label,
                ha="center",
                va="center",
                color="#111827" if segment.pid == "IDLE" else "white",
                fontsize=7.5,
                fontweight="bold",
            )

    axis.set_yticks([])
    axis.set_xlabel("Time Units")
    axis.set_title("MLFQ Gantt Chart", fontweight="bold", pad=26)
    axis.grid(axis="x", linestyle="--", alpha=0.4)
    legend_handles = [
        mpatches.Patch(color=color, label=pid)
        for pid, color in color_map.items()
    ]
    axis.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=min(len(legend_handles), 8),
        fontsize=7.5,
        framealpha=0.9,
    )
    fig.tight_layout(pad=2.0)


def save_static_chart(result: SimulationResult, output_path: str) -> None:
    """Save an MLFQ Gantt chart as a PNG."""
    matplotlib.use("Agg", force=True)
    figure = Figure(figsize=(12, 4), dpi=150)
    plot_result_on_figure(figure, result)
    figure.savefig(output_path, bbox_inches="tight")


def launch_gui(default_file: str = "data/test1_standard.csv") -> None:
    """Launch the interactive MLFQ simulator."""
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    root = tk.Tk()
    root.title("OS200 Group 08 - Module 3 MLFQ Simulator")
    root.geometry("1180x820")

    control_frame = ttk.LabelFrame(root, text="MLFQ Simulation Controls", padding=10)
    control_frame.pack(fill=tk.X, padx=10, pady=6)

    file_var = tk.StringVar(value=default_file)
    q0_var = tk.IntVar(value=2)
    q1_var = tk.IntVar(value=4)
    context_switch_var = tk.IntVar(value=1)

    ttk.Label(control_frame, text="Input File:").grid(row=0, column=0, sticky=tk.W, padx=4)
    ttk.Entry(control_frame, textvariable=file_var, width=32).grid(row=0, column=1, padx=4)

    figure = Figure(figsize=(11, 6.2), dpi=100)
    canvas = FigureCanvasTkAgg(figure, master=root)
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

    results_frame = ttk.LabelFrame(root, text="MLFQ Results", padding=6)
    results_frame.pack(fill=tk.X, padx=10, pady=(0, 8))
    results_text = tk.Text(results_frame, height=9, font=("Courier New", 9))
    results_text.pack(fill=tk.X)

    def run_and_refresh() -> None:
        try:
            processes = load_processes(file_var.get())
            result = run_mlfq(
                processes,
                quantums=(q0_var.get(), q1_var.get()),
                context_switch_cost=context_switch_var.get(),
            )
            plot_result_on_figure(figure, result)
            canvas.draw()

            results_text.delete("1.0", tk.END)
            results_text.insert(
                tk.END,
                f"Average waiting time: {result.avg_waiting_time:.2f}    "
                f"Average turnaround time: {result.avg_turnaround_time:.2f}    "
                f"Average response time: {result.avg_response_time:.2f}\n"
                f"Context switches: {result.context_switches}    "
                f"CPU utilization: {result.cpu_utilization:.2f}%\n\n"
                "PID  Arrival  Burst  Completion  Turnaround  Waiting  Response\n"
                + "\n".join(
                    f"{metric.pid:<4} {metric.arrival_time:>7} {metric.burst_time:>6} "
                    f"{metric.completion_time:>11} {metric.turnaround_time:>11} "
                    f"{metric.waiting_time:>8} {metric.response_time:>9}"
                    for metric in result.process_metrics
                )
            )
        except Exception as exc:
            messagebox.showerror("Simulation Error", str(exc))

    def browse_file() -> None:
        chosen = filedialog.askopenfilename(
            filetypes=[("CSV and JSON", "*.csv *.json"), ("All files", "*.*")]
        )
        if chosen:
            file_var.set(chosen)
            run_and_refresh()

    ttk.Button(control_frame, text="Browse...", command=browse_file).grid(row=0, column=2, padx=4)
    ttk.Label(control_frame, text="MLFQ Q0/Q1:").grid(row=0, column=3, sticky=tk.W, padx=(14, 4))
    quantum_frame = ttk.Frame(control_frame)
    quantum_frame.grid(row=0, column=4, padx=4)
    ttk.Spinbox(quantum_frame, from_=1, to=15, textvariable=q0_var, width=4).pack(side=tk.LEFT)
    ttk.Label(quantum_frame, text="/").pack(side=tk.LEFT, padx=2)
    ttk.Spinbox(quantum_frame, from_=1, to=20, textvariable=q1_var, width=4).pack(side=tk.LEFT)
    ttk.Label(control_frame, text="Context-Switch Cost:").grid(
        row=0, column=5, sticky=tk.W, padx=(14, 4)
    )
    ttk.Spinbox(
        control_frame,
        from_=0,
        to=10,
        textvariable=context_switch_var,
        width=5,
    ).grid(row=0, column=6, padx=4)
    ttk.Button(control_frame, text="Run / Update", command=run_and_refresh).grid(
        row=0, column=7, padx=14, sticky=tk.EW
    )

    run_and_refresh()
    root.mainloop()
