"""
Module 2 - Round Robin and Priority Scheduling with Aging
Owner: Oti
"""

from collections import deque
from typing import List

from src.models import GanttSlice, Process, SimulationResult, compute_summary_metrics


def run_round_robin(processes: List[Process], quantum: int = 4) -> SimulationResult:
    """Round Robin scheduling with a configurable time quantum."""
    if quantum <= 0:
        raise ValueError("Time quantum must be a positive integer.")

    procs = sorted((p.copy() for p in processes), key=lambda p: (p.arrival_time, p.pid))
    rem_burst = {p.pid: p.burst_time for p in procs}
    n = len(procs)
    idx = 0
    time = 0
    ready = deque()
    timeline: List[GanttSlice] = []
    completion_times = {}
    first_run_times = {}
    completed = 0
    context_switches = 0
    last_pid = None

    while completed < n:
        while idx < n and procs[idx].arrival_time <= time:
            ready.append(procs[idx])
            idx += 1

        if not ready:
            next_arrival = procs[idx].arrival_time
            timeline.append(GanttSlice(pid="IDLE", start=time, end=next_arrival))
            time = next_arrival
            last_pid = "IDLE"
            continue

        chosen = ready.popleft()
        if last_pid is not None and last_pid not in ("IDLE", chosen.pid):
            context_switches += 1

        if chosen.pid not in first_run_times:
            first_run_times[chosen.pid] = time

        run_time = min(quantum, rem_burst[chosen.pid])
        start = time
        time += run_time
        rem_burst[chosen.pid] -= run_time
        timeline.append(GanttSlice(pid=chosen.pid, start=start, end=time))
        last_pid = chosen.pid

        # Enqueue processes that arrived during [start, time] before re-enqueuing chosen
        while idx < n and procs[idx].arrival_time <= time:
            ready.append(procs[idx])
            idx += 1

        if rem_burst[chosen.pid] > 0:
            ready.append(chosen)
        else:
            completion_times[chosen.pid] = time
            completed += 1

    return compute_summary_metrics(
        f"Round Robin (q={quantum})",
        processes,
        completion_times,
        first_run_times,
        timeline,
        context_switches,
    )


def run_priority_aging(
    processes: List[Process],
    aging_interval: int = 5,
    aging_step: int = 1,
) -> SimulationResult:
    """
    Priority Scheduling (Non-Preemptive) with Aging.
    Lower priority number = higher priority.
    Every `aging_interval` time units spent waiting, a process's effective priority
    decreases by `aging_step` (down to 0) to prevent starvation.
    """
    if aging_interval <= 0:
        raise ValueError("aging_interval must be positive.")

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
            last_pid = "IDLE"
            continue

        def effective_priority(proc: Process) -> tuple:
            wait_so_far = time - proc.arrival_time
            boost = (wait_so_far // aging_interval) * aging_step
            eff_prio = max(0, proc.priority - boost)
            return (eff_prio, proc.arrival_time, proc.pid)

        ready.sort(key=effective_priority)
        chosen = ready[0]
        remaining.remove(chosen)

        if last_pid is not None and last_pid not in ("IDLE", chosen.pid):
            context_switches += 1

        first_run_times[chosen.pid] = time
        start = time
        time += chosen.burst_time
        timeline.append(GanttSlice(pid=chosen.pid, start=start, end=time))
        completion_times[chosen.pid] = time
        completed += 1
        last_pid = chosen.pid

    return compute_summary_metrics(
        f"Priority + Aging (int={aging_interval})",
        processes,
        completion_times,
        first_run_times,
        timeline,
        context_switches,
    )
