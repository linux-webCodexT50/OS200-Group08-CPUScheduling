"""Module 3 workload loader for CSV and JSON files. Owner: Abraham Kyere."""

import csv
import json
from pathlib import Path
from typing import List

from src.models import Process


def load_processes(file_path: str) -> List[Process]:
    """Load and validate processes from a CSV or JSON workload."""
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
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            processes.append(
                Process(
                    pid=str(row["pid"]).strip(),
                    arrival_time=int(row["arrival_time"]),
                    burst_time=int(row["burst_time"]),
                )
            )
    return processes


def _load_json(path: Path) -> List[Process]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    items = data.get("processes", data) if isinstance(data, dict) else data
    return [
        Process(
            pid=str(item["pid"]).strip(),
            arrival_time=int(item["arrival_time"]),
            burst_time=int(item["burst_time"]),
        )
        for item in items
    ]


def _validate_processes(processes: List[Process]) -> None:
    seen_pids = set()
    for process in processes:
        if not process.pid:
            raise ValueError("Process PID cannot be empty.")
        if process.pid in seen_pids:
            raise ValueError(f"Duplicate PID detected: {process.pid}")
        seen_pids.add(process.pid)
        if process.arrival_time < 0:
            raise ValueError(f"Negative arrival_time for {process.pid}: {process.arrival_time}")
        if process.burst_time <= 0:
            raise ValueError(f"burst_time must be positive for {process.pid}: {process.burst_time}")
