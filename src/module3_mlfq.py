"""
Module 3 - Multilevel Feedback Queue (MLFQ) and Context-Switch Cost.
Owner: Abraham Kyere.
"""

from collections import deque
from typing import Deque, Dict, List, Optional, Tuple

from src.models import GanttSlice, Process, SimulationResult, compute_summary_metrics


def run_mlfq(
    processes: List[Process],
    quantums: Tuple[int, ...] = (2, 4),
    context_switch_cost: int = 1,
    boost_interval: Optional[int] = None,
) -> SimulationResult:
    """
    Run MLFQ with configurable context-switch cost.

    - Queues 0 .. len(quantums)-1 use round-robin with the corresponding quantum.
    - The lowest queue (index == len(quantums)) uses FCFS.
    - New processes enter queue 0.
    - A process that uses its full quantum in queue i is demoted to queue i+1.
    - Higher-priority queues preempt lower-priority queues on arrival.
    - Switching between different processes incurs context-switch cost.
    """
    if not quantums:
        raise ValueError("At least one MLFQ quantum is required.")
    if any(quantum <= 0 for quantum in quantums):
        raise ValueError("All queue quantums must be positive integers.")
    if context_switch_cost < 0:
        raise ValueError("context_switch_cost cannot be negative.")
    if boost_interval is not None and boost_interval <= 0:
        raise ValueError("boost_interval must be positive when provided.")

    num_queues = len(quantums) + 1
    queues: List[Deque[Process]] = [deque() for _ in range(num_queues)]
    sorted_processes = sorted(
        (process.copy() for process in processes),
        key=lambda process: (process.arrival_time, process.pid),
    )
    remaining_burst = {process.pid: process.burst_time for process in sorted_processes}
    process_count = len(sorted_processes)
    next_process_index = 0
    completed = 0
    time = 0

    timeline: List[GanttSlice] = []
    completion_times: Dict[str, int] = {}
    first_run_times: Dict[str, int] = {}
    context_switches = 0
    last_pid: Optional[str] = None

    current_process: Optional[Process] = None
    current_level = 0
    slice_used = 0
    last_boost_time = 0

    def admit_arrivals(up_to_time: int) -> None:
        nonlocal next_process_index
        while (
            next_process_index < process_count
            and sorted_processes[next_process_index].arrival_time <= up_to_time
        ):
            queues[0].append(sorted_processes[next_process_index])
            next_process_index += 1

    def highest_non_empty_queue() -> Optional[int]:
        for level, queue in enumerate(queues):
            if queue:
                return level
        return None

    while completed < process_count:
        admit_arrivals(time)

        if (
            boost_interval is not None
            and time - last_boost_time >= boost_interval
        ):
            for level in range(1, num_queues):
                while queues[level]:
                    queues[0].append(queues[level].popleft())
            if current_process is not None and current_level > 0:
                queues[0].appendleft(current_process)
                current_process = None
                slice_used = 0
            last_boost_time = time

        top_level = highest_non_empty_queue()
        if current_process is not None and top_level is not None and top_level < current_level:
            queues[current_level].append(current_process)
            current_process = None
            slice_used = 0

        if current_process is None:
            top_level = highest_non_empty_queue()
            if top_level is None:
                next_arrival = sorted_processes[next_process_index].arrival_time
                timeline.append(GanttSlice(pid="IDLE", start=time, end=next_arrival))
                time = next_arrival
                last_pid = "IDLE"
                continue

            current_process = queues[top_level].popleft()
            current_level = top_level
            slice_used = 0

            if last_pid is not None and last_pid not in ("IDLE", current_process.pid):
                context_switches += 1
                if context_switch_cost > 0:
                    switch_start = time
                    time += context_switch_cost
                    timeline.append(GanttSlice(pid="CS", start=switch_start, end=time))
                    admit_arrivals(time)

        if current_process.pid not in first_run_times:
            first_run_times[current_process.pid] = time

        if (
            timeline
            and timeline[-1].pid == current_process.pid
            and timeline[-1].end == time
            and timeline[-1].queue_level == current_level
        ):
            timeline[-1].end += 1
        else:
            timeline.append(
                GanttSlice(
                    pid=current_process.pid,
                    start=time,
                    end=time + 1,
                    queue_level=current_level,
                )
            )

        remaining_burst[current_process.pid] -= 1
        slice_used += 1
        time += 1
        last_pid = current_process.pid

        if remaining_burst[current_process.pid] == 0:
            completion_times[current_process.pid] = time
            completed += 1
            current_process = None
            slice_used = 0
        elif current_level < len(quantums) and slice_used >= quantums[current_level]:
            next_level = min(current_level + 1, num_queues - 1)
            admit_arrivals(time)
            queues[next_level].append(current_process)
            current_process = None
            slice_used = 0

    return compute_summary_metrics(
        f"MLFQ (q={list(quantums)}, cs={context_switch_cost})",
        processes,
        completion_times,
        first_run_times,
        timeline,
        context_switches,
    )
