"""
Shared Data Models for OS200 Group 08 - CPU Scheduling Simulator
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Process:
    pid: str
    arrival_time: int
    burst_time: int
    priority: int = 0  # Lower number = higher priority (standard convention)

    def copy(self) -> "Process":
        return Process(
            pid=self.pid,
            arrival_time=self.arrival_time,
            burst_time=self.burst_time,
            priority=self.priority,
        )


@dataclass
class GanttSlice:
    pid: str          # Process ID, "IDLE", or "CS" (Context Switch)
    start: int
    end: int
    queue_level: Optional[int] = None


@dataclass
class ProcessMetrics:
    pid: str
    arrival_time: int
    burst_time: int
    completion_time: int
    turnaround_time: int
    waiting_time: int
    response_time: int


@dataclass
class SimulationResult:
    algorithm_name: str
    timeline: List[GanttSlice]
    process_metrics: List[ProcessMetrics]
    avg_waiting_time: float
    avg_turnaround_time: float
    avg_response_time: float
    context_switches: int = 0
    cpu_utilization: float = 100.0


def compute_summary_metrics(
    algorithm_name: str,
    processes: List[Process],
    completion_times: dict,
    first_run_times: dict,
    timeline: List[GanttSlice],
    context_switches: int = 0,
) -> SimulationResult:
    """Helper to compute standard scheduling metrics from completion and first-run times."""
    metrics: List[ProcessMetrics] = []
    for p in processes:
        ct = completion_times[p.pid]
        tat = ct - p.arrival_time
        wt = tat - p.burst_time
        rt = first_run_times[p.pid] - p.arrival_time
        metrics.append(
            ProcessMetrics(
                pid=p.pid,
                arrival_time=p.arrival_time,
                burst_time=p.burst_time,
                completion_time=ct,
                turnaround_time=tat,
                waiting_time=wt,
                response_time=rt,
            )
        )

    n = len(metrics) if metrics else 1
    avg_wt = sum(m.waiting_time for m in metrics) / n
    avg_tat = sum(m.turnaround_time for m in metrics) / n
    avg_rt = sum(m.response_time for m in metrics) / n

    total_time = timeline[-1].end - timeline[0].start if timeline else 0
    busy_time = sum(s.end - s.start for s in timeline if s.pid not in ("IDLE", "CS"))
    cpu_util = (busy_time / total_time * 100.0) if total_time > 0 else 0.0

    return SimulationResult(
        algorithm_name=algorithm_name,
        timeline=timeline,
        process_metrics=metrics,
        avg_waiting_time=round(avg_wt, 2),
        avg_turnaround_time=round(avg_tat, 2),
        avg_response_time=round(avg_rt, 2),
        context_switches=context_switches,
        cpu_utilization=round(cpu_util, 2),
    )
