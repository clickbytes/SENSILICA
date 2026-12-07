"""Tests for I-0029 (Q-0004, the part answerable by counting). The numbers are those of analysis/results/i0029_summary.csv, written by
analysis/i0029_families.py from Hoi! and Speech Commands (not in the repository); regeneration needs torch, Pillow, pandas and the data.
Level L1: counted MAC slots and bytes, no energy, no speed, no calibration."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
TABLE = os.path.join(ROOT, "analysis", "results", "i0029_summary.csv")


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return {(r["task"], r["model"]): r for r in csv.DictReader(f)}


class I0029(unittest.TestCase):
    def test_selftest(self):
        import i0029_families as A
        A.selftest()

    def test_counted_work_and_frontier(self):
        """C-0050: SIMD-16 raises dense MAC slots 2.67 times on touch and not on DIGIT or audio; weight-stationary dense moves 59, 14 and 20
        per cent of the scalar dense bytes on touch, DIGIT and audio; with the weights resident, no delta model moves fewer bytes than the
        stationary dense model on any stream (they move 1.9, 2.0 and 2.4 times as many with thresholded delta), and each stream's frontier
        is stationary dense (fewest bytes) and stationary thresholded delta (fewest MACs)."""
        r = rows()
        f = lambda t, m, k: float(r[(t, m)][k])  # noqa: E731
        self.assertAlmostEqual(f("touch", "D2_simd16_dense", "mac_slots_per_s") / f("touch", "D1_scalar_dense", "mac_slots_per_s"), 2.667, places=2)
        for t in ("digit", "audio"):
            self.assertEqual(f(t, "D2_simd16_dense", "mac_slots_per_s"), f(t, "D1_scalar_dense", "mac_slots_per_s"))
        for t, lo, hi in (("touch", 0.55, 0.65), ("digit", 0.10, 0.17), ("audio", 0.18, 0.22)):
            ratio = f(t, "D3_stationary_dense", "bytes_per_s") / f(t, "D1_scalar_dense", "bytes_per_s")
            self.assertTrue(lo < ratio < hi, (t, ratio))
        for t in ("touch", "digit", "audio"):
            base = f(t, "D3_stationary_dense", "bytes_per_s")
            for m in ("X3_stationary_exact_delta", "R3_stationary_thr2_delta"):
                self.assertGreater(f(t, m, "bytes_lo"), base, (t, m))
            self.assertEqual({m for (tt, m), x in r.items() if tt == t and x["on_frontier"] == "1"},
                             {"D3_stationary_dense", "R3_stationary_thr2_delta"}, t)


if __name__ == "__main__":
    unittest.main()
