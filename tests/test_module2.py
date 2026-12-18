"""
Unit Tests for Module 2 (Round Robin & Priority with Aging)
Owner: Oti
"""

import unittest

from src.models import Process
from src.module2_rr_priority import run_priority_aging, run_round_robin


class TestModule2(unittest.TestCase):
    def test_round_robin_hand_worked(self) -> None:
        procs = [
            Process("P1", arrival_time=0, burst_time=5),
            Process("P2", arrival_time=1, burst_time=3),
            Process("P3", arrival_time=2, burst_time=1),
        ]
        res = run_round_robin(procs, quantum=4)
        self.assertAlmostEqual(res.avg_waiting_time, 4.00)
        self.assertAlmostEqual(res.avg_turnaround_time, 7.00)

    def test_priority_aging_prevents_starvation(self) -> None:
        procs = [
            Process("P1", arrival_time=0, burst_time=6, priority=1),
            Process("P2", arrival_time=0, burst_time=2, priority=3),
            Process("P3", arrival_time=2, burst_time=4, priority=2),
        ]
        res = run_priority_aging(procs, aging_interval=5, aging_step=1)
        # P2's effective priority improves from 3 to 2 at t=6 and beats P3 via earlier arrival
        order = [s.pid for s in res.timeline]
        self.assertEqual(order, ["P1", "P2", "P3"])
        self.assertAlmostEqual(res.avg_waiting_time, 4.00)


if __name__ == "__main__":
    unittest.main()
