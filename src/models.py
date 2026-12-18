"""Module 3 process and result models. Owner: Abraham Kyere."""

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class Process:
    pid: str
    arrival_time: int
    burst_time: int

    def copy(self) -> "Process":
        return Process(
            pid=self.pid,
            arrival_time=self.arrival_time,
            burst_time=self.burst_time,
        )


@dataclass
class GanttSlice:
    pid: str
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
    completion_times: Dict[str, int],
    first_run_times: Dict[str, int],
    timeline: List[GanttSlice],
    context_switches: int = 0,
) -> SimulationResult:
    """Compute standard scheduling metrics from completion and first-run times."""
    metrics: List[ProcessMetrics] = []
    for process in processes:
        completion_time = completion_times[process.pid]
        turnaround_time = completion_time - process.arrival_time
        waiting_time = turnaround_time - process.burst_time
        response_time = first_run_times[process.pid] - process.arrival_time
        metrics.append(
            ProcessMetrics(
                pid=process.pid,
                arrival_time=process.arrival_time,
                burst_time=process.burst_time,
                completion_time=completion_time,
                turnaround_time=turnaround_time,
                waiting_time=waiting_time,
                response_time=response_time,
            )
        )

    process_count = len(metrics) or 1
    average_waiting_time = sum(metric.waiting_time for metric in metrics) / process_count
    average_turnaround_time = sum(metric.turnaround_time for metric in metrics) / process_count
    average_response_time = sum(metric.response_time for metric in metrics) / process_count

    total_time = timeline[-1].end - timeline[0].start if timeline else 0
    busy_time = sum(
        segment.end - segment.start
        for segment in timeline
        if segment.pid not in ("IDLE", "CS")
    )
    cpu_utilization = busy_time / total_time * 100.0 if total_time > 0 else 0.0

    return SimulationResult(
        algorithm_name=algorithm_name,
        timeline=timeline,
        process_metrics=metrics,
        avg_waiting_time=round(average_waiting_time, 2),
        avg_turnaround_time=round(average_turnaround_time, 2),
        avg_response_time=round(average_response_time, 2),
        context_switches=context_switches,
        cpu_utilization=round(cpu_utilization, 2),
    )
