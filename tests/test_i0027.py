"""Tests for I-0027 (Q-0005). The numbers are those of analysis/results/i0027_summary.csv, written by analysis/i0027_fusion.py from the
Hoi! files (S-0025, not in the repository); regeneration needs torch, Pillow, pandas and the data. Level L1."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
TABLE = os.path.join(ROOT, "analysis", "results", "i0027_summary.csv")

try:
    import torch  # noqa: F401
    import PIL  # noqa: F401
    import pandas  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False


class I0027(unittest.TestCase):
    @unittest.skipUnless(HAVE, "needs torch, Pillow and pandas")
    def test_selftest(self):
        import i0027_fusion as A
        A.selftest()

    def test_fusion_does_not_beat_touch_and_costs_more(self):
        """C-0047: on 322 common windows touch alone 0.898, DIGIT alone 0.547, early fusion 0.823 (7.5 points below touch, interval -11.2 to
        -3.7), late fusion 0.845 (5.3 below, -8.9 to -1.6); the fused pipeline's MACs per second are 9.5 times touch's dense, 5.7 times
        with exact delta and 4.0 times with thresholded delta."""
        with open(TABLE, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        acc = {r["pipeline"]: r for r in rows if r["kind"] == "accuracy"}
        self.assertEqual(acc["touch"]["n_windows"], "322")
        self.assertAlmostEqual(float(acc["touch"]["acc"]), 0.8975, places=3)
        self.assertLess(float(acc["digit"]["acc"]), 0.62)
        for k in ("early", "late"):
            self.assertLess(float(acc[k]["diff_hi_pp"]), 0.0, k)
        self.assertAlmostEqual(float(acc["early"]["diff_vs_touch_pp"]), -7.45, places=1)
        self.assertAlmostEqual(float(acc["late"]["diff_vs_touch_pp"]), -5.28, places=1)
        ratio = {r["operator"]: float(r["ratio_vs_touch"]) for r in rows if r["kind"] == "macs_per_second" and r["pipeline"] == "fused"}
        self.assertAlmostEqual(ratio["dense"], 9.53, places=1)
        self.assertGreater(ratio["thr2_refresh64"], 3.0)
        self.assertGreater(ratio["exact_delta"], ratio["thr2_refresh64"])


if __name__ == "__main__":
    unittest.main()
