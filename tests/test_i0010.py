"""Tests for I-0010 (Q-0015, touch). The numbers are those of analysis/results/i0010_summary.csv, written by
analysis/i0010_hoi_touch.py from the force and torque files of Hoi! (S-0025, not in the repository). Regeneration needs
the files: set SENSILICA_HOI_DATA to the directory that holds them. Level L1 for costs."""
import csv
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0010_hoi_touch as A  # noqa: E402

TABLE = os.path.join(ROOT, "analysis", "results", "i0010_summary.csv")


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return {r["operator"]: r for r in csv.DictReader(f)}


class I0010(unittest.TestCase):
    def test_selftest(self):
        A.selftest()

    def test_no_operator_reduces_bytes_on_six_inputs(self):
        """C-0024: every delta operator moves more bytes than dense int4 (1.26 to 1.50 times), though MACs fall to 0.17 to 0.75; no operator wins."""
        ops = {k: r for k, r in rows().items() if k != "R0_dense_int4"}
        self.assertEqual(len(ops), 7)
        for k, r in ops.items():
            self.assertGreater(float(r["bytes_rel0"]), 1.2, k)
            self.assertEqual(r["wins"], "0", k)
        x = ops["X_exact"]
        self.assertEqual(x["bit_exact"], "1")
        self.assertTrue(0.7 < float(x["macs_rel0"]) < 0.8)
        self.assertLess(float(ops["R2_thr1_cap1"]["macs_rel0"]), 0.2)

    def test_accuracy_follows_error_and_tolerates_cap_three_of_six(self):
        """C-0025: dense 0.95 on 60 test windows; caps 1 and 2 lose 3.3 to 6.7 points, cap 3 loses none; rank correlation 0.86."""
        r = rows()
        self.assertAlmostEqual(float(r["R0_dense_int4"]["acc"]), 0.95, places=2)
        self.assertEqual(r["R0_dense_int4"]["n_test"], "60")
        for k in ("R2_thr1_cap1", "R2_thr2_cap1"):
            self.assertAlmostEqual(float(r[k]["drop_pp"]), 6.67, places=1)
            self.assertEqual(r[k]["within_tol"], "0")
        self.assertEqual(r["R2_thr1_cap3"]["within_tol"], "1")
        self.assertGreater(float(r["R2_thr1_cap3"]["worst_macs_frac"]), 0.25)
        self.assertGreater(float(r["X_exact"]["spearman_err_vs_drop"]), 0.8)

    @unittest.skipUnless(os.environ.get("SENSILICA_HOI_DATA"), "needs the Hoi! force files (S-0025)")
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
