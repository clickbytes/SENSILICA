"""Tests for I-0002 (Q-0002). The numbers are those of analysis/results/i0002_summary.csv, written by
analysis/i0002_delta_bench.py; test_saved_table_is_regenerated proves the file is what the script writes.
Level L1: counted operations and bytes on synthetic streams, no energy and no speed."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0002_delta_bench as B  # noqa: E402

TABLE = os.path.join(ROOT, "analysis", "results", "i0002_summary.csv")


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def get(stream, op, sigma="0.4"):
    return next(r for r in rows() if r["stream"] == stream and r["operator"] == op and r["sigma"] == sigma)


class I0002(unittest.TestCase):
    def test_exact_delta_is_bit_identical_to_dense(self):
        """P1: in integer arithmetic exact delta reproduces dense exactly, on every seed and every stream."""
        for kind in B.N_IN:
            self.assertEqual(float(get(kind, "exact_delta")["bit_exact_min"]), 1.0, kind)
        for r in rows():
            if r["operator"] == "exact_delta":
                self.assertEqual(float(r["bit_exact_min"]), 1.0)
                self.assertEqual(float(r["max_err_max"]), 0.0)

    def test_thresholded_delta_row(self):
        """C-0009: threshold 2, refresh 64: 3.7 to 7 per cent of dense MACs, 19 to 36 per cent of bytes."""
        for kind in B.N_IN:
            r = get(kind, "thr_delta_2")
            self.assertTrue(0.035 < float(r["macs_min"]) and float(r["macs_max"]) < 0.07, kind)
            self.assertTrue(0.19 < float(r["bytes"]) < 0.36, kind)
        self.assertLessEqual(abs(float(get("audio", "thr_delta_2")["recall_drop_max"])), 2.0)
        self.assertGreater(float(get("touch", "thr_delta_2")["recall_drop_max"]), 2.0)
        self.assertGreater(float(get("touch", "thr_delta_2")["missed_vs_dense"]), 0.0)

    def test_worst_case_step_equals_dense(self):
        """C-0010: the worst step of every delta operator costs as many MACs as the dense one."""
        for r in rows():
            if r["operator"] == "exact_delta" or r["operator"].startswith("thr_delta"):
                self.assertAlmostEqual(float(r["worst_macs"]), 1.0, places=6, msg=r["operator"])
                self.assertGreaterEqual(float(r["worst_bytes_min"]), 1.0 - 1e-9)
        self.assertGreater(float(get("vision", "exact_delta")["worst_bytes_min"]), 1.0)

    def test_exact_delta_gain_falls_with_noise(self):
        """C-0011: the MAC fraction of exact delta rises monotonically with sensor noise."""
        for kind in B.N_IN:
            f = [float(get(kind, "exact_delta", "%.1f" % s)["macs"]) for s in B.NOISE_SWEEP]
            self.assertEqual(f, sorted(f), kind)
            self.assertLess(f[0], 0.08)
            self.assertGreater(f[-1], 0.6)

    def test_quantised_dense_matches_exact_delta_on_bytes(self):
        """C-0012: dense with int4 weights moves 54 to 58 per cent of dense bytes, no worse than exact delta on audio and touch."""
        for kind in B.N_IN:
            self.assertTrue(0.53 < float(get(kind, "dense_int4")["bytes"]) < 0.59, kind)
        for kind in ("audio", "touch"):
            self.assertLessEqual(float(get(kind, "dense_int4")["bytes"]), float(get(kind, "exact_delta")["bytes"]))

    def test_saved_table_is_regenerated(self):
        saved = open(TABLE, "rb").read()
        B.write(B.build_rows(), TABLE + ".test")
        try:
            self.assertEqual(open(TABLE + ".test", "rb").read(), saved)
        finally:
            os.remove(TABLE + ".test")


if __name__ == "__main__":
    unittest.main()
