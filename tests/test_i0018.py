"""Tests for I-0018 (Q-0021). Numbers are those of analysis/results/i0018_summary.csv, written by analysis/i0018_tuned_core.py from
the Hoi! DIGIT files (S-0025, not in the repository); regeneration needs torch, Pillow, pandas and the files. Level L1 for costs."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
TABLE = os.path.join(ROOT, "analysis", "results", "i0018_summary.csv")

try:
    import torch  # noqa: F401
    import PIL  # noqa: F401
    import pandas  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False


class I0018(unittest.TestCase):
    @unittest.skipUnless(HAVE, "needs torch, Pillow and pandas")
    def test_selftest(self):
        import i0018_tuned_core as A
        A.selftest()

    def test_tuned_core_is_within_tolerance_but_costs_more_than_the_cheapest_static(self):
        """C-0036: the core with a divisor chosen on training windows (k = 64 in every fold) is within tolerance (drop 0.9, upper end 2.3)
        and executes 0.273 of the network's MACs, more than the cheapest static setting within tolerance (0.176, I-0017)."""
        with open(TABLE, newline="", encoding="utf-8") as f:
            r = next(csv.DictReader(f))
        self.assertEqual((r["within_tol"], r["outputs_in_sets"], r["chosen_k"]), ("1", "1", "64 64 64 64 64"))
        self.assertTrue(0.26 < float(r["macs_rel0"]) < 0.29)
        self.assertGreater(float(r["macs_rel0"]), 0.176)
        self.assertLess(float(r["drop_hi_pp"]), 3.0)


if __name__ == "__main__":
    unittest.main()
