"""Tests for I-0017 (Q-0011, cost side). The numbers are those of analysis/results/i0017_summary.csv, written by
analysis/i0017_core_cost.py from the Hoi! DIGIT files (S-0025, not in the repository); regeneration needs torch, Pillow,
pandas and the files. Level L1 for costs."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
TABLE = os.path.join(ROOT, "analysis", "results", "i0017_summary.csv")

try:
    import torch  # noqa: F401
    import PIL  # noqa: F401
    import pandas  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return {r["operator"]: r for r in csv.DictReader(f)}


class I0017(unittest.TestCase):
    @unittest.skipUnless(HAVE, "needs torch, Pillow and pandas")
    def test_selftest(self):
        import i0017_core_cost as A
        A.selftest()

    def test_core_matches_a_static_setting_and_is_not_within_tolerance(self):
        """C-0035: the core-controlled operator executes 0.147 of the network's MACs at accuracy 0.622 (drop 3.1, upper end 5.7, not within
        3 points); the static threshold-2 cap n/4 executes 0.148 at 0.619; the cheapest static settings within tolerance execute 0.176 and 0.190."""
        r = rows()
        core, st = r["CORE"], r["S_thr2_cap_n4"]
        self.assertEqual((core["within_tol"], core["outputs_in_sets"], core["safety_decisions_changed"]), ("0", "1", "0"))
        self.assertAlmostEqual(float(core["macs_rel0"]), float(st["macs_rel0"]), delta=0.005)
        self.assertAlmostEqual(float(core["acc"]), float(st["acc"]), delta=0.01)
        within = [float(v["macs_rel0"]) for k, v in r.items() if k.startswith("S_") and v["within_tol"] == "1"]
        self.assertAlmostEqual(min(within), 0.176, places=2)
        self.assertGreater(float(core["macs_rel0"]), 0.14)
        self.assertLess(float(core["macs_rel0"]), min(within))


if __name__ == "__main__":
    unittest.main()
