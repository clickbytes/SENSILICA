"""Tests for I-0028 (Q-0003). The numbers are those of analysis/results/i0028_summary.csv, written by analysis/i0028_interface.py from
the Hoi! files and Speech Commands (not in the repository); regeneration needs torch, Pillow, pandas and the data. Level L1."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
TABLE = os.path.join(ROOT, "analysis", "results", "i0028_summary.csv")

try:
    import torch  # noqa: F401
    import PIL  # noqa: F401
    import pandas  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False


def rows():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class I0028(unittest.TestCase):
    @unittest.skipUnless(HAVE, "needs torch, Pillow and pandas")
    def test_selftest(self):
        import i0028_interface as A
        A.selftest()

    def test_touch_channels_and_rate(self):
        """C-0048: of the 63 channel subsets 23 are within 3 points of all six, none of the six single channels, 7 of the 20 three-channel
        subsets (force alone, 0 1 2, among them), torque alone is not (drop 8.7); with all six channels decimation by 2 and 16 is within
        tolerance and by 4, 8 and 32 is not (non-monotonic: intervals of 322 windows); the smallest within-tolerance interface evaluated
        is force alone at 3.1 Hz, 9.4 values per second against 600."""
        r = [x for x in rows() if x["task"] == "touch"]
        sub = [x for x in r if x["config"].startswith("subset")]
        self.assertEqual((len(sub), sum(x["within_tol"] == "1" for x in sub)), (63, 23))
        self.assertEqual(sum(x["within_tol"] == "1" for x in sub if x["channels"] == "1"), 0)
        self.assertEqual(sum(x["within_tol"] == "1" for x in sub if x["channels"] == "3"), 7)
        by = {x["config"]: x for x in r}
        self.assertEqual(by["subset:012"]["within_tol"], "1")
        self.assertEqual(by["torque:k1"]["within_tol"], "0")
        self.assertEqual([by["all6:k%d" % k]["within_tol"] for k in (1, 2, 4, 8, 16, 32)], ["1", "1", "0", "0", "1", "0"])
        within = [x for x in r if x["within_tol"] == "1"]
        smallest = min(within, key=lambda x: float(x["interface_size"]))
        self.assertEqual((smallest["config"], float(smallest["interface_size"])), ("force:k32", 9.375))

    def test_audio_bands_and_frames(self):
        """C-0049: with truncated mel bands and frames, 32 bands and 16 bands at full frame rate and 16 bands with 4 times fewer frames are
        within 1.0 point (the first two above the 64-band baseline), 8 bands and any frame decimation of the full 64 bands is not; the
        smallest within tolerance is 16 bands at a quarter of the frames, 400 values against 6,272."""
        r = {x["config"]: x for x in rows() if x["task"] == "audio"}
        for c, w in (("bands/2,frames/1", "1"), ("bands/4,frames/1", "1"), ("bands/8,frames/1", "0"), ("bands/1,frames/2", "0"),
                     ("bands/1,frames/4", "0"), ("bands/1,frames/8", "0"), ("bands/2,frames/2", "1"), ("bands/4,frames/4", "1")):
            self.assertEqual(r[c]["within_tol"], w, c)
        self.assertGreater(float(r["bands/2,frames/1"]["acc"]), float(r["bands/1,frames/1"]["acc"]))
        within = [x for x in r.values() if x["within_tol"] == "1"]
        smallest = min(within, key=lambda x: float(x["interface_size"]))
        self.assertEqual((smallest["config"], float(smallest["interface_size"])), ("bands/4,frames/4", 400.0))


if __name__ == "__main__":
    unittest.main()
