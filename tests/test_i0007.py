"""Tests for I-0007 (Q-0015, audio). The numbers are those of analysis/results/i0007_summary.csv, written by
analysis/i0007_speech_commands.py from Speech Commands v0.02 (S-0017, not in the repository). Regeneration takes about
30 minutes and needs the archive: set SENSILICA_SC_DATA to the extracted directory to run it. Level L1 for costs."""
import csv
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0007_speech_commands as A  # noqa: E402

TABLE = os.path.join(ROOT, "analysis", "results", "i0007_summary.csv")


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return {r["operator"]: r for r in csv.DictReader(f)}


class I0007(unittest.TestCase):
    def test_selftest(self):
        A.selftest()

    def test_exact_delta_is_bit_exact_but_saves_little(self):
        """C-0022: X is identical to dense int4 on 3000 clips, executes 95.7 per cent of its MACs and moves 126 per cent of its bytes."""
        x, r1 = rows()["X_exact"], rows()["R1_thr2_refresh64"]
        self.assertEqual((x["bit_exact"], x["same_pred"]), ("1", "1"))
        self.assertTrue(0.9 < float(x["macs_rel0"]) < 1.0 and float(x["bytes_rel0"]) > 1.2)
        self.assertTrue(0.85 < float(r1["macs_rel0"]) < 0.95 and float(r1["bytes_rel0"]) > 1.1)
        self.assertLessEqual(float(r1["drop_hi_pp"]), 1.0)
        self.assertTrue(all(r["wins"] == "0" for k, r in rows().items() if k != "R0_dense_int4"))

    def test_capped_operators_lose_accuracy_in_step_with_error(self):
        """C-0023: drops of 2.1 to 17.1 points, none within the tolerance; rank correlation of error and drop at least 0.95."""
        ops = {k: r for k, r in rows().items() if k != "R0_dense_int4"}
        for k, r in ops.items():
            if k.startswith("R2"):
                self.assertEqual(r["within_tol"], "0", k)
                self.assertGreater(float(r["drop_pp"]), 2.0, k)
        self.assertAlmostEqual(float(ops["R2_thr2_cap4"]["drop_pp"]), 17.07, places=1)
        self.assertGreater(float(next(iter(ops.values()))["spearman_err_vs_drop"]), 0.95)
        within = [float(r["err_mean"]) for r in ops.values() if r["within_tol"] == "1"]
        self.assertLess(max(within), 0.001)
        self.assertGreater(min(float(r["err_mean"]) for r in ops.values() if r["within_tol"] == "0"), 0.02)

    @unittest.skipUnless(os.environ.get("SENSILICA_SC_DATA"), "needs the Speech Commands archive (S-0017)")
    def test_saved_table_is_regenerated(self):
        saved = open(TABLE, encoding="utf-8").read()
        tmp = tempfile.mkdtemp()
        try:
            A.OUT = os.path.join(tmp, "t.csv")
            A.main(os.environ["SENSILICA_SC_DATA"])
            self.assertEqual(open(A.OUT, encoding="utf-8").read(), saved)
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
