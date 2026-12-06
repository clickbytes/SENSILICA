"""Tests for I-0025 (Q-0008, arithmetic part). The numbers are those of analysis/results/i0025_summary.csv, written by
analysis/i0025_widths.py from Speech Commands and the Hoi! files (not in the repository); regeneration needs torch, Pillow, pandas
and the data. Level L1."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
TABLE = os.path.join(ROOT, "analysis", "results", "i0025_summary.csv")

try:
    import torch  # noqa: F401
    import PIL  # noqa: F401
    import pandas  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return {(r["task"], int(r["weight_bits"]), int(r["input_bits_dropped"])): r for r in csv.DictReader(f)}


class I0025(unittest.TestCase):
    @unittest.skipUnless(HAVE, "needs torch, Pillow and pandas")
    def test_selftest(self):
        import i0025_widths as A
        A.selftest()

    def test_weights_and_input_widths(self):
        """C-0044: int4 weights are the narrowest within tolerance on audio (int3: drop 2.8, upper end 3.5 against 1.0); dropping up to 3
        input bits is within tolerance on all three tasks and 5 is not on touch, audio or DIGIT; on touch and DIGIT narrower weights are
        within tolerance except touch int3 (upper end 3.16), with intervals too wide to rank them."""
        r = rows()
        w = lambda t, b, s=0: r[(t, b, s)]  # noqa: E731
        self.assertEqual(w("audio", 4)["within_tol"], "1")
        self.assertEqual((w("audio", 3)["within_tol"], w("audio", 2)["within_tol"]), ("0", "0"))
        self.assertGreater(float(w("audio", 3)["drop_hi_pp"]), 3.0)
        for t in ("audio", "touch", "digit"):
            self.assertEqual(w(t, 4, 3)["within_tol"], "1", t)
        for t in ("audio", "touch", "digit"):
            self.assertEqual(w(t, 4, 5)["within_tol"], "0", t)
        self.assertEqual((w("touch", 3)["within_tol"], w("touch", 2)["within_tol"]), ("0", "1"))
        self.assertEqual((w("digit", 3)["within_tol"], w("digit", 2)["within_tol"]), ("1", "1"))
        self.assertEqual((w("touch", 3, 2)["within_tol"], w("digit", 3, 2)["within_tol"], w("audio", 3, 2)["within_tol"]), ("1", "1", "0"))

    def test_accumulator_widths(self):
        """C-0044: at int4 and full input the exact accumulator needs 18 (touch), 20 (DIGIT) and 20 (audio) bits; at most 21 in any configuration."""
        r = rows()
        self.assertEqual([int(r[(t, 4, 0)]["acc_bits"]) for t in ("touch", "digit", "audio")], [18, 20, 20])
        self.assertLessEqual(max(int(x["acc_bits"]) for x in r.values()), 21)


if __name__ == "__main__":
    unittest.main()
