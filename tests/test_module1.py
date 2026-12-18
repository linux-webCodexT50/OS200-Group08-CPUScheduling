"""
Unit Tests for Module 1 (FCFS, SJF, SRTF, and File Loader)
Owner: [Member 1 Name]
"""

import unittest

from src.loader import load_processes
from src.models import Process
from src.module1_fcfs_sjf import run_fcfs, run_sjf, run_srtf


class TestModule1(unittest.TestCase):
    def setUp(self) -> None:
        self.processes = [
            Process("P1", arrival_time=0, burst_time=8),
            Process("P2", arrival_time=1, burst_time=4),
            Process("P3", arrival_time=2, burst_time=9),
            Process("P4", arrival_time=3, burst_time=5),
        ]

    def test_fcfs_hand_worked(self) -> None:
        res = run_fcfs(self.processes)
        self.assertAlmostEqual(res.avg_waiting_time, 8.75)
        self.assertAlmostEqual(res.avg_turnaround_time, 15.25)

    def test_sjf_hand_worked(self) -> None:
        res = run_sjf(self.processes)
        self.assertAlmostEqual(res.avg_waiting_time, 7.75)
        self.assertAlmostEqual(res.avg_turnaround_time, 14.25)

    def test_srtf_hand_worked(self) -> None:
        res = run_srtf(self.processes)
        self.assertAlmostEqual(res.avg_waiting_time, 6.50)
        self.assertAlmostEqual(res.avg_turnaround_time, 13.00)

    def test_loaders(self) -> None:
        csv_procs = load_processes("data/test1_standard.csv")
        json_procs = load_processes("data/test2_mixed.json")
        edge_procs = load_processes("data/test3_edge_case.csv")
        self.assertEqual(len(csv_procs), 4)
        self.assertEqual(len(json_procs), 5)
        self.assertEqual(len(edge_procs), 6)


if __name__ == "__main__":
    unittest.main()
