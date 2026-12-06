"""Tests for I-0013 (Q-0017). The numbers are those of analysis/results/i0013_summary.csv, written by analysis/i0013_cv.py from
the Hoi! gripper files (S-0025, not in the repository). Regeneration needs them: set SENSILICA_HOI_DATA (and Pillow, pandas,
torch). Level L1 for costs."""
import csv
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0013_cv as A  # noqa: E402

try:
    import torch  # noqa: F401
    import PIL  # noqa: F401
    import pandas  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False

TABLE = os.path.join(ROOT, "analysis", "results", "i0013_summary.csv")


def rows(task):
    with open(TABLE, newline="", encoding="utf-8") as f:
        return {r["operator"]: r for r in csv.DictReader(f) if r["task"] == task}


class I0013(unittest.TestCase):
    @unittest.skipUnless(HAVE, "needs torch, Pillow and pandas")
    def test_selftest(self):
        A.selftest()

    def test_touch_tolerance_is_resolved(self):
        """C-0029: on 322 windows the dense reference is 0.898; caps 1 and 2 of six lose 3.1 to 4.0 points and are not within 3 points;
        cap 3 loses none and is within; exact and thresholded delta are within; every operator moves more bytes than dense; no win."""
        r = rows("touch")
        self.assertEqual(r["R0_dense_int4"]["n_windows"], "322")
        self.assertAlmostEqual(float(r["R0_dense_int4"]["acc"]), 0.8975, places=3)
        for k in ("R2_thr1_cap1", "R2_thr1_cap2", "R2_thr2_cap1", "R2_thr2_cap2"):
            self.assertEqual(r[k]["within_tol"], "0", k)
            self.assertTrue(3.0 < float(r[k]["drop_pp"]) < 4.1, k)
        self.assertEqual(r["R2_thr1_cap3"]["within_tol"], "1")
        self.assertEqual(r["X_exact"]["within_tol"], "1")
        for k, v in r.items():
            if k != "R0_dense_int4":
                self.assertGreater(float(v["bytes_rel0"]), 1.2, k)
                self.assertEqual(v["wins"], "0", k)
        self.assertGreater(float(r["X_exact"]["spearman_err_vs_drop"]), 0.9)

    def test_digit_task_is_not_above_chance(self):
        """C-0030: the dense reference classifies 323 windows at 0.545, within two standard errors of chance (0.5); the accuracy-based
        tolerance and the wins of the DIGIT operators are therefore not informative, and the costs stand."""
        r = rows("digit")
        acc = float(r["R0_dense_int4"]["acc"])
        n = int(r["R0_dense_int4"]["n_windows"])
        self.assertEqual(n, 323)
        se = (0.25 / n) ** 0.5
        self.assertLess(acc, 0.5 + 2 * se)
        self.assertTrue(0.35 < float(r["X_exact"]["macs_rel0"]) < 0.4 and float(r["X_exact"]["bytes_rel0"]) < 0.7)
        self.assertLess(float(r["R2_thr2_cap64"]["macs_rel0"]), 0.11)
        self.assertLess(float(r["X_exact"]["spearman_err_vs_drop"]), 0.7)

    @unittest.skipUnless(os.environ.get("SENSILICA_HOI_DATA") and HAVE, "needs the Hoi! files (S-0025), torch, Pillow and pandas")
    def test_saved_table_is_regenerated(self):
        saved = open(TABLE, encoding="utf-8").read()
        tmp = tempfile.mkdtemp()
        try:
            A.OUT = os.path.join(tmp, "t.csv")
            A.main(os.environ["SENSILICA_HOI_DATA"])
            self.assertEqual(open(A.OUT, encoding="utf-8").read(), saved)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
