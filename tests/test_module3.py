"""Hand-worked tests for Module 3 MLFQ. Owner: Abraham Kyere."""

import unittest

from src.models import Process
from src.module3_mlfq import run_mlfq


class TestModule3(unittest.TestCase):
    def test_mlfq_with_context_switch_hand_worked(self) -> None:
        processes = [
            Process("P1", arrival_time=0, burst_time=5),
            Process("P2", arrival_time=0, burst_time=2),
        ]
        result = run_mlfq(processes, quantums=(2, 4), context_switch_cost=1)
        self.assertEqual(result.context_switches, 2)
        self.assertAlmostEqual(result.avg_waiting_time, 3.50)
        self.assertAlmostEqual(result.avg_turnaround_time, 7.00)

    def test_mlfq_zero_context_switch(self) -> None:
        processes = [
            Process("P1", arrival_time=0, burst_time=5),
            Process("P2", arrival_time=0, burst_time=2),
        ]
        result = run_mlfq(processes, quantums=(2, 4), context_switch_cost=0)
        self.assertEqual(result.context_switches, 2)
        self.assertAlmostEqual(result.avg_waiting_time, 2.00)
        self.assertAlmostEqual(result.avg_turnaround_time, 5.50)

    def test_rejects_non_positive_quantum(self) -> None:
        with self.assertRaises(ValueError):
            run_mlfq([Process("P1", arrival_time=0, burst_time=1)], quantums=(0,))


if __name__ == "__main__":
    unittest.main()
