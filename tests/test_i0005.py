"""Tests for I-0005 (Q-0014). The numbers are those of analysis/results/i0005_summary.csv, written by
analysis/i0005_age_and_cap.py; test_saved_table_is_regenerated proves the file is what the script writes.
Level L1: counted operations and bytes on synthetic streams, no energy and no speed."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0005_age_and_cap as A  # noqa: E402

TABLE = os.path.join(ROOT, "analysis", "results", "i0005_summary.csv")
SPARSE = ("audio", "vision", "touch")


def table():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def get(stream, op):
    return next(r for r in table() if r["stream"] == stream and r["operator"] == op)


class I0005(unittest.TestCase):
    def test_exact_delta_worst_step_is_below_dense(self):
        """C-0021, and the counterexample to C-0010: with the initialisation step left out, the worst step of exact delta
        is 60 to 89 per cent of a dense step on audio, vision and touch, and a full step only on burst."""
        for s in SPARSE:
            r = get(s, "X_exact_uncapped")
            self.assertEqual(float(r["err_mean"]), 0.0, s)
            self.assertTrue(0.55 < float(r["worst_macs_frac_max"]) < 0.9, s)
        self.assertAlmostEqual(float(get("burst", "X_exact_uncapped")["worst_macs_frac_max"]), 1.0, places=6)

    def test_error_against_worst_step_frontier(self):
        """C-0019: at threshold 1 the cap n/2 is exact to 0.005 of the event response with worst step 0.5 of dense; the cap n/4
        (worst step 0.25) leaves 0.052 to 0.065, above the bound 0.05; no capped operator under the worst-step bound wins."""
        for s in SPARSE:
            self.assertLess(float(get(s, "M_cap_n2")["err_mean"]), 0.005, s)
            self.assertAlmostEqual(float(get(s, "M_cap_n2")["worst_macs_frac_max"]), 0.5, places=2)
            e4 = float(get(s, "M_cap_n4")["err_mean"])
            self.assertTrue(0.05 < e4 < 0.07, s)
            self.assertLessEqual(float(get(s, "M_cap_n4")["worst_macs_frac_max"]), 0.25 + 1e-9)
        for r in table():
            if r["operator"] != "X_exact_uncapped" and r["worst_step_bound"] == "yes":
                self.assertEqual(r["wins"], "no", (r["stream"], r["operator"]))
        self.assertTrue(all(r["wins"] == "no" for r in table()))

    def test_age_rule_raises_the_error(self):
        """C-0020: at cap n/8 the age-weighted selection has a mean error 30 to 40 per cent higher than selection by magnitude."""
        for s in SPARSE:
            m, a = float(get(s, "M_cap_n8")["err_mean"]), float(get(s, "A_cap_n8")["err_mean"])
            self.assertTrue(1.25 < a / m < 1.45, s)

    def test_saved_table_is_regenerated(self):
        saved = open(TABLE, "rb").read()
        tmp = TABLE + ".test"
        A.B.write(A.build_rows(), tmp)
        try:
            self.assertEqual(open(tmp, "rb").read(), saved)
        finally:
            os.remove(tmp)


if __name__ == "__main__":
    unittest.main()
