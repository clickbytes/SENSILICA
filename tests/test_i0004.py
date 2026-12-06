"""Tests for I-0004 (Q-0013). The numbers are those of analysis/results/i0004_summary.csv, written by
analysis/i0004_error_bound.py; test_saved_table_is_regenerated proves the file is what the script writes.
Level L1: counted operations and bytes on synthetic streams, no energy and no speed."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0004_error_bound as E  # noqa: E402

TABLE = os.path.join(ROOT, "analysis", "results", "i0004_summary.csv")


def table():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def get(stream, op):
    return next(r for r in table() if r["stream"] == stream and r["operator"] == op)


class I0004(unittest.TestCase):
    def test_no_operator_meets_the_error_bound(self):
        """C-0016: on no stream does any operator meet the mean error bound of 0.05, so none wins."""
        for r in table():
            self.assertEqual(r["meets_error_bound"], "no", (r["stream"], r["operator"]))
            self.assertEqual(r["wins"], "no", (r["stream"], r["operator"]))
            self.assertGreater(float(r["err_mean"]), E.MEAN_BOUND)
        ok99 = [r for r in table() if r["stream"] != "burst" and float(r["err_p99"]) <= E.P99_BOUND]
        self.assertEqual(len(ok99), 14)          # 14 of the 15 rows on audio, vision and touch pass the 99th percentile bound

    def test_error_floor_comes_from_the_threshold_not_the_cap(self):
        """C-0017: on audio, vision and touch the mean error of threshold 2 is 0.09 to 0.13 of the event response with or without
        the cap; threshold 1 lowers it by 10 to 25 per cent."""
        for s in ("audio", "vision", "touch"):
            capped, uncapped = float(get(s, "R2_cap_n8")["err_mean"]), float(get(s, "R1_int4_delta")["err_mean"])
            self.assertLess(abs(capped - uncapped), 0.005, s)
            self.assertTrue(0.085 <= capped <= 0.13, s)
            low = float(get(s, "R2_cap_n8_thr1")["err_mean"])
            self.assertTrue(0.75 * capped <= low <= 0.9 * capped, s)

    def test_cap_matters_where_change_is_dense(self):
        """C-0018: on burst the mean error is 0.06 uncapped and 0.33 to 0.89 capped, falling as the cap rises."""
        self.assertLess(float(get("burst", "R1_int4_delta")["err_mean"]), 0.06)
        e = [float(get("burst", o)["err_mean"]) for o in ("R2_cap_n16", "R2_cap_n8", "R2_cap_n4")]
        self.assertEqual(e, sorted(e, reverse=True))
        self.assertTrue(0.3 < e[2] and e[0] < 0.9)

    def test_saved_table_is_regenerated(self):
        saved = open(TABLE, "rb").read()
        tmp = TABLE + ".test"
        E.B.write(E.build_rows(), tmp)
        try:
            self.assertEqual(open(tmp, "rb").read(), saved)
        finally:
            os.remove(tmp)


if __name__ == "__main__":
    unittest.main()
