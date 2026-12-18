"""
Module 1 - FCFS, SJF (Non-Preemptive), and SRTF (Preemptive) Schedulers
Owner: [Member 1 Name]
"""

from typing import List

from src.models import GanttSlice, Process, SimulationResult, compute_summary_metrics


def run_fcfs(processes: List[Process]) -> SimulationResult:
    """First-Come, First-Served (Non-Preemptive)."""
    procs = sorted((p.copy() for p in processes), key=lambda p: (p.arrival_time, p.pid))
    time = 0
    timeline: List[GanttSlice] = []
    completion_times = {}
    first_run_times = {}
    context_switches = 0
    last_pid = None

    for p in procs:
        if time < p.arrival_time:
            timeline.append(GanttSlice(pid="IDLE", start=time, end=p.arrival_time))
            time = p.arrival_time

        if last_pid is not None and last_pid != p.pid:
            context_switches += 1

        first_run_times[p.pid] = time
        start = time
        time += p.burst_time
        timeline.append(GanttSlice(pid=p.pid, start=start, end=time))
        completion_times[p.pid] = time
        last_pid = p.pid

    return compute_summary_metrics(
        "FCFS", processes, completion_times, first_run_times, timeline, context_switches
    )


def run_sjf(processes: List[Process]) -> SimulationResult:
    """Shortest Job First (Non-Preemptive)."""
    remaining = [p.copy() for p in processes]
    n = len(remaining)
    completed = 0
    time = 0
    timeline: List[GanttSlice] = []
    completion_times = {}
    first_run_times = {}
    context_switches = 0
    last_pid = None

    while completed < n:
        ready = [p for p in remaining if p.arrival_time <= time]
        if not ready:
            next_arrival = min(p.arrival_time for p in remaining)
            timeline.append(GanttSlice(pid="IDLE", start=time, end=next_arrival))
            time = next_arrival
            continue

        ready.sort(key=lambda p: (p.burst_time, p.arrival_time, p.pid))
        chosen = ready[0]
        remaining.remove(chosen)

        if last_pid is not None and last_pid != chosen.pid:
            context_switches += 1

        first_run_times[chosen.pid] = time
        start = time
        time += chosen.burst_time
        timeline.append(GanttSlice(pid=chosen.pid, start=start, end=time))
        completion_times[chosen.pid] = time
        completed += 1
        last_pid = chosen.pid

    return compute_summary_metrics(
        "SJF (Non-Preemptive)", processes, completion_times, first_run_times, timeline, context_switches
    )


def run_srtf(processes: List[Process]) -> SimulationResult:
    """Shortest Remaining Time First (Preemptive SJF)."""
    procs = [p.copy() for p in processes]
    rem_burst = {p.pid: p.burst_time for p in procs}
    n = len(procs)
    completed = 0
    time = 0
    timeline: List[GanttSlice] = []
    completion_times = {}
    first_run_times = {}
    context_switches = 0
    last_pid = None

    while completed < n:
        ready = [p for p in procs if p.arrival_time <= time and rem_burst[p.pid] > 0]
        if not ready:
            next_arrival = min(p.arrival_time for p in procs if rem_burst[p.pid] > 0)
            timeline.append(GanttSlice(pid="IDLE", start=time, end=next_arrival))
            time = next_arrival
            last_pid = "IDLE"
            continue

        ready.sort(key=lambda p: (rem_burst[p.pid], p.arrival_time, p.pid))
        chosen = ready[0]

        if last_pid is not None and last_pid not in ("IDLE", chosen.pid):
            context_switches += 1

        if chosen.pid not in first_run_times:
            first_run_times[chosen.pid] = time

        # Execute for 1 time unit (step-by-step preemption check)
        if timeline and timeline[-1].pid == chosen.pid and timeline[-1].end == time:
            timeline[-1].end += 1
        else:
            timeline.append(GanttSlice(pid=chosen.pid, start=time, end=time + 1))

        rem_burst[chosen.pid] -= 1
        time += 1
        last_pid = chosen.pid

        if rem_burst[chosen.pid] == 0:
            completion_times[chosen.pid] = time
            completed += 1

    return compute_summary_metrics(
        "SRTF (Preemptive)", processes, completion_times, first_run_times, timeline, context_switches
    )
