"""Tests for I-0024 (T-0011, Q-0002). The inputs are fixed in data/inputs.tsv by analysis/i0024_inputs.py; the verdict table
analysis/results/i0024_summary.csv is built from saved tables and needs no data. Level L1 for costs."""
import csv
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0024_inputs as A  # noqa: E402

HOI = os.environ.get("SENSILICA_HOI_DATA")
SPEECH = os.environ.get("SENSILICA_SPEECH_ARCHIVE")


class I0024(unittest.TestCase):
    def test_inputs_are_fixed_by_checksum(self):
        """C-0042: data/inputs.tsv lists the Speech Commands archive with the hash recorded in S-0017 and the 218 Hoi! files
        (174 JSON, 44 zip) with sizes and SHA-256."""
        _, rows = A.read_tsv()
        by = {r[0]: r for r in rows}
        s17 = re.search(r"checksum: sha256:([0-9a-f]{64})", open(os.path.join(ROOT, "sources", "S-0017.md")).read()).group(1)
        self.assertEqual(by["speech_commands_v0.02.tar.gz"][4], s17)
        hoi = [r for r in rows if r[0].startswith("hoi/")]
        self.assertEqual(len(hoi), 218)
        self.assertEqual((sum(r[0].endswith(".json") for r in hoi), sum(r[0].endswith(".zip") for r in hoi)), (174, 44))
        for r in rows:
            self.assertTrue(re.fullmatch(r"[0-9a-f]{64}", r[4]) and int(r[3]) >= 0, r[0])   # a few Hoi! window files are empty (the loaders count them)
        self.assertEqual(len(by), len(rows))

    @unittest.skipUnless(HOI and SPEECH, "set SENSILICA_HOI_DATA and SENSILICA_SPEECH_ARCHIVE to the local copies")
    def test_local_copies_match(self):
        self.assertEqual(A.verify(HOI, SPEECH), [])

    def test_verdicts_on_real_recordings(self):
        """C-0043: thresholded delta (threshold 2, refresh 64) executes 0.91, 0.44 and 0.16 of dense MACs and moves 1.21, 1.30 and 0.41 of
        the dense int4 bytes on real audio, touch and DIGIT; exact delta 0.96, 0.68, 0.37 of the MACs and 1.26, 1.47, 0.63 of the bytes."""
        with open(os.path.join(ROOT, "analysis", "results", "i0024_summary.csv"), newline="", encoding="utf-8") as f:
            r = {x["task"]: {k: float(v) for k, v in x.items() if k in ("exact_macs", "exact_bytes", "r1_macs", "r1_bytes")} for x in csv.DictReader(f)}
        self.assertEqual(sorted(r), ["audio", "touch", "vision_digit"])
        self.assertAlmostEqual(r["audio"]["r1_macs"], 0.905, places=2)
        self.assertAlmostEqual(r["touch"]["r1_macs"], 0.438, places=2)
        self.assertAlmostEqual(r["vision_digit"]["r1_macs"], 0.156, places=2)
        self.assertGreater(r["audio"]["r1_bytes"], 1.2)
        self.assertGreater(r["touch"]["r1_bytes"], 1.2)
        self.assertLess(r["vision_digit"]["r1_bytes"], 0.5)
        self.assertTrue(all(v["exact_macs"] >= 0.35 for v in r.values()))
        self.assertTrue(r["audio"]["exact_bytes"] > 1.0 and r["touch"]["exact_bytes"] > 1.0 and 0.5 < r["vision_digit"]["exact_bytes"] < 0.7)


if __name__ == "__main__":
    unittest.main()
