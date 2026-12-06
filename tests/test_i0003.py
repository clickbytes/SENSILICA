"""Tests for I-0003 (Q-0012). The numbers are those of analysis/results/i0003_summary.csv, written by
analysis/i0003_bounded_delta.py; test_saved_table_is_regenerated proves the file is what the script writes.
Level L1: counted operations and bytes on synthetic streams, no energy and no speed."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0003_bounded_delta as C  # noqa: E402

TABLE = os.path.join(ROOT, "analysis", "results", "i0003_summary.csv")
R0, R1, R2 = "R0_dense_int4", "R1_int4_delta", "R2_int4_delta_capped"


def get(stream, op):
    with open(TABLE, newline="", encoding="utf-8") as f:
        return next(r for r in csv.DictReader(f) if r["stream"] == stream and r["operator"] == op)


class I0003(unittest.TestCase):
    def test_capped_operator_stays_under_the_bound(self):
        """P1 of I-0003: on every stream and seed the worst step of R2 is under 25 per cent of dense MACs and under R0's bytes."""
        for s in C.STREAMS:
            r = get(s, R2)
            self.assertLessEqual(float(r["worst_macs_frac_max"]), C.BOUND_MACS, s)
            self.assertLessEqual(float(r["worst_bytes_rel0_max"]), 1.0, s)
            self.assertEqual(r["under_bound"], "yes", s)

    def test_capped_int4_delta_beats_dense_int4(self):
        """C-0013: R2 is eligible and executes under 13 per cent of R0's MACs and under 57 per cent of its bytes on all four streams."""
        for s in C.STREAMS:
            r = get(s, R2)
            self.assertEqual(r["beats_r0"], "yes", s)
            self.assertEqual(r["eligible"], "yes", s)
            self.assertLessEqual(float(r["macs_rel0"]), 0.13, s)
            self.assertLessEqual(float(r["bytes_rel0"]), 0.57, s)
            self.assertLessEqual(float(r["worst_macs_frac"]), 0.13, s)

    def test_uncapped_delta_has_no_worst_case_and_fails_where_change_is_dense(self):
        """C-0014: R1's worst step equals dense; on touch it is not eligible; on burst it moves more bytes than R0."""
        for s in C.STREAMS:
            self.assertAlmostEqual(float(get(s, R1)["worst_macs_frac"]), 1.0, places=6, msg=s)
        self.assertEqual(get("touch", R1)["eligible"], "no")
        self.assertEqual(get("touch", R1)["beats_r0"], "no")
        self.assertGreater(float(get("burst", R1)["bytes_rel0"]), 1.0)
        self.assertGreater(float(get("burst", R1)["worst_bytes_rel0"]), 1.0)

    def test_output_error_grows_where_recall_does_not_show_it(self):
        """C-0015: the capped operator is eligible on recall while its largest output error is far above the uncapped one's
        on burst, and grows several-fold from the cap n/8 to n/16 on audio."""
        self.assertGreater(float(get("burst", R2)["max_err"]), 5 * float(get("burst", R1)["max_err"]))
        self.assertGreater(float(get("audio", "R2_cap_n16")["max_err"]), 4 * float(get("audio", R2)["max_err"]))
        for s in C.STREAMS:
            self.assertEqual(get(s, "R2_cap_n16")["eligible"], "yes", s)

    def test_saved_table_is_regenerated(self):
        saved = open(TABLE, "rb").read()
        tmp = TABLE + ".test"
        C.B.write(C.build_rows(), tmp)
        try:
            self.assertEqual(open(tmp, "rb").read(), saved)
        finally:
            os.remove(tmp)


if __name__ == "__main__":
    unittest.main()
