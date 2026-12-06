"""Tests for I-0014 (Q-0018). The numbers are those of analysis/results/i0014_summary.csv, written by
analysis/i0014_digit_frontends.py from the Hoi! DIGIT files (S-0025, not in the repository). Regeneration needs them
(SENSILICA_HOI_DATA, torch, Pillow, pandas). Level L1."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
TABLE = os.path.join(ROOT, "analysis", "results", "i0014_summary.csv")


class I0014(unittest.TestCase):
    def test_no_random_int4_front_end_reaches_the_selection_accuracy(self):
        """C-0031: the three front ends have dense accuracies of 0.619, 0.591 and 0.573 on 323 windows, all below the 0.65 that
        was fixed before the run, and no operator row exists."""
        with open(TABLE, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["operator"] for r in rows], ["F1_left_32", "F2_both_16", "F3_both_32"])
        self.assertTrue(all(r["task"] == "frontend_dense" and r["n_windows"] == "323" for r in rows))
        acc = [float(r["acc"]) for r in rows]
        self.assertAlmostEqual(acc[0], 0.6192, places=3)
        self.assertTrue(all(a < 0.65 for a in acc))
        self.assertTrue(all(a > 0.5 for a in acc))


if __name__ == "__main__":
    unittest.main()
