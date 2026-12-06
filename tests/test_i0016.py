"""Tests for I-0016 (Q-0020). The numbers are those of analysis/results/i0016_summary.csv, written by analysis/i0016_network.py
from the Hoi! DIGIT files (S-0025, not in the repository); regeneration needs torch, Pillow, pandas and the files."""
import csv
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "analysis", "results", "i0016_summary.csv")


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return {r["operator"]: r for r in csv.DictReader(f)}


class I0016(unittest.TestCase):
    def test_network_reaches_the_bar_and_uncapped_delta_wins(self):
        """C-0033: the trained, quantised two-layer network has a dense accuracy of 0.653 on 323 windows (bar 0.65); exact delta (bit-exact)
        executes 0.48 of the network's MACs and 0.62 of its bytes, thresholded delta 0.19 and 0.34 at a 0.9-point drop; both win, with a full worst step."""
        r = rows()
        d = r["R0_dense_network"]
        self.assertEqual(d["n_windows"], "323")
        self.assertTrue(0.65 <= float(d["acc"]) < 0.66)
        x, r1 = r["X_exact"], r["R1_thr2_refresh64"]
        self.assertEqual((x["bit_exact"], x["wins"], r1["wins"]), ("1", "1", "1"))
        self.assertTrue(0.45 < float(x["macs_rel0"]) < 0.5 and 0.6 < float(x["bytes_rel0"]) < 0.65)
        self.assertTrue(0.17 < float(r1["macs_rel0"]) < 0.21 and float(r1["drop_hi_pp"]) < 3.0)
        self.assertAlmostEqual(float(x["worst_macs_frac"]), 1.0, places=6)

    def test_no_capped_operator_is_within_tolerance(self):
        """C-0034: the five capped operators lose 2.8 to 4.0 points (upper ends 5.7 to 8.1), none is within 3 points, none wins; the cap n/4 has
        a worst step of 0.27 because the dense second layer adds 3 per cent; rank correlation of error and drop 0.94."""
        r = {k: v for k, v in rows().items() if "cap" in k}
        self.assertEqual(len(r), 5)
        for k, v in r.items():
            self.assertEqual((v["within_tol"], v["wins"]), ("0", "0"), k)
            self.assertTrue(2.7 < float(v["drop_pp"]) < 4.1, k)
        self.assertGreater(float(r["R2_thr2_cap_n4"]["worst_macs_frac"]), 0.25)
        self.assertGreater(float(rows()["X_exact"]["spearman_err_vs_drop"]), 0.9)


if __name__ == "__main__":
    unittest.main()
