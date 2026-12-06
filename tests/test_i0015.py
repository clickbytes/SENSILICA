"""Tests for I-0015 (Q-0019). The numbers are those of analysis/results/i0015_summary.csv, written by analysis/i0015_trained.py
from the Hoi! DIGIT files (S-0025, not in the repository); regeneration needs torch, Pillow, pandas and the files."""
import csv
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "analysis", "results", "i0015_summary.csv")


class I0015(unittest.TestCase):
    def test_trained_int4_operator_does_not_reach_the_bar(self):
        """C-0032: after training in each fold and quantisation to int4, the dense accuracy is 0.610 on 323 windows, below the 0.65 fixed
        before the run and no better than the random operator of I-0014 (0.619)."""
        with open(TABLE, newline="", encoding="utf-8") as f:
            rows = {r["operator"]: r for r in csv.DictReader(f)}
        d = rows["R0_dense_int4"]
        self.assertEqual((d["n_windows"], d["n_inputs"]), ("323", "1024"))
        self.assertAlmostEqual(float(d["acc"]), 0.6099, places=3)
        self.assertLess(float(d["acc"]), 0.65)
        self.assertEqual(rows["X_exact"]["bit_exact"], "1")
        self.assertAlmostEqual(float(rows["X_exact"]["acc"]), float(d["acc"]), places=6)


if __name__ == "__main__":
    unittest.main()
