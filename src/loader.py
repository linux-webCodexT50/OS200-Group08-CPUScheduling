"""
CSV and JSON process input loader.
"""

import csv
import json
from pathlib import Path
from typing import List

from src.models import Process


def load_processes(file_path: str) -> List[Process]:
    """Load a list of Process objects from a CSV or JSON file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {file_path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        processes = _load_csv(path)
    elif suffix == ".json":
        processes = _load_json(path)
    else:
        raise ValueError(f"Unsupported file format '{suffix}'. Use .csv or .json.")

    if not processes:
        raise ValueError(f"No processes found in {file_path}.")

    _validate_processes(processes)
    return processes


def _load_csv(path: Path) -> List[Process]:
    processes: List[Process] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pid = str(row["pid"]).strip()
            arrival = int(row["arrival_time"])
            burst = int(row["burst_time"])
            priority = int(row.get("priority", 0) or 0)
            processes.append(Process(pid=pid, arrival_time=arrival, burst_time=burst, priority=priority))
    return processes


def _load_json(path: Path) -> List[Process]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    items = data.get("processes", data) if isinstance(data, dict) else data
    processes: List[Process] = []
    for item in items:
        processes.append(
            Process(
                pid=str(item["pid"]).strip(),
                arrival_time=int(item["arrival_time"]),
                burst_time=int(item["burst_time"]),
                priority=int(item.get("priority", 0)),
            )
        )
    return processes


def _validate_processes(processes: List[Process]) -> None:
    seen_pids = set()
    for p in processes:
        if not p.pid:
            raise ValueError("Process PID cannot be empty.")
        if p.pid in seen_pids:
            raise ValueError(f"Duplicate PID detected: {p.pid}")
        seen_pids.add(p.pid)
        if p.arrival_time < 0:
            raise ValueError(f"Negative arrival_time for {p.pid}: {p.arrival_time}")
        if p.burst_time <= 0:
            raise ValueError(f"burst_time must be positive for {p.pid}: {p.burst_time}")
