"""Tests for I-0011 (Q-0015, vision). The numbers are those of analysis/results/i0011_summary.csv, written by
analysis/i0011_hoi_digit.py from the left DIGIT stream of Hoi! (S-0025, not in the repository). Regeneration needs the
files: set SENSILICA_HOI_DATA to the directory that holds them. Level L1 for costs."""
import csv
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0011_hoi_digit as A  # noqa: E402

try:
    import PIL  # noqa: F401
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False

TABLE = os.path.join(ROOT, "analysis", "results", "i0011_summary.csv")


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return {r["operator"]: r for r in csv.DictReader(f)}


class I0011(unittest.TestCase):
    @unittest.skipUnless(HAVE_PIL, "needs Pillow")
    def test_selftest(self):
        A.selftest()

    def test_uncapped_delta_saves_macs_and_bytes_but_not_the_worst_step(self):
        """C-0026: on 256 inputs exact delta (bit-exact) executes 0.38 of the MACs and moves 0.64 of the bytes, thresholded delta 0.16 and 0.42, with a worst step of a full dense step and 1.24 of its bytes."""
        r = rows()
        x, r1 = r["X_exact"], r["R1_thr2_refresh64"]
        self.assertEqual(x["bit_exact"], "1")
        self.assertTrue(0.3 < float(x["macs_rel0"]) < 0.45 and 0.55 < float(x["bytes_rel0"]) < 0.7)
        self.assertTrue(0.1 < float(r1["macs_rel0"]) < 0.2 and 0.35 < float(r1["bytes_rel0"]) < 0.5)
        for o in (x, r1):
            self.assertAlmostEqual(float(o["worst_macs_frac"]), 1.0, places=6)
            self.assertGreater(float(o["worst_bytes_rel0"]), 1.2)
            self.assertEqual(o["within_tol"], "1")

    def test_capped_operators_are_cheap_and_not_established_within_tolerance(self):
        """C-0027: capped operators execute 0.05 to 0.23 of the MACs, move 0.32 to 0.49 of the bytes, worst step at most 0.25, accuracy within 8 points of a dense reference of 0.667, none shown within tolerance; no capped operator wins; rank correlation 0.48."""
        r = rows()
        self.assertAlmostEqual(float(r["R0_dense_int4"]["acc"]), 0.667, places=2)
        capped = {k: v for k, v in r.items() if "cap" in k}
        self.assertEqual(len(capped), 5)
        for k, v in capped.items():
            self.assertLess(float(v["macs_rel0"]), 0.25, k)
            self.assertLess(float(v["bytes_rel0"]), 0.5, k)
            self.assertLessEqual(float(v["worst_macs_frac"]), 0.25 + 1e-9, k)
            self.assertEqual(v["within_tol"], "0", k)
            self.assertEqual(v["wins"], "0", k)
        self.assertLess(float(r["X_exact"]["spearman_err_vs_drop"]), 0.7)

    @unittest.skipUnless(os.environ.get("SENSILICA_HOI_DATA") and HAVE_PIL, "needs the Hoi! DIGIT files (S-0025) and Pillow")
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
