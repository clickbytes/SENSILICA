"""Tests for I-0019 (Q-0022). Numbers are those of analysis/results/i0019_summary.csv, written by analysis/i0019_safety_floor.py
from the Hoi! DIGIT files (S-0025, not in the repository). Level L1: counted property over executed steps."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
TABLE = os.path.join(ROOT, "analysis", "results", "i0019_summary.csv")


class I0019(unittest.TestCase):
    def test_selftest(self):
        import i0019_safety_floor as A
        A.selftest()

    def test_floor_holds_on_real_streams_with_injected_faults(self):
        """C-0037: over 66,622 steps of 323 real DIGIT windows with faults injected at 5 per cent (3,302 fault steps), the safety group was
        at its finest setting in every step, the non-safety group was at the finest cap in every fault step, every output was in its set;
        the non-safety group was below the finest cap in every fault-free step (the stimulus never asked for finer sensing)."""
        with open(TABLE, newline="", encoding="utf-8") as f:
            r = next(csv.DictReader(f))
        self.assertEqual((r["steps"], r["fault_steps"], r["windows"]), ("66622", "3302", "323"))
        self.assertEqual((r["p1_viol"], r["p2_viol"], r["p4_viol"]), ("0", "0", "0"))
        self.assertEqual(r["lowered"], r["nofault_steps"])


if __name__ == "__main__":
    unittest.main()
