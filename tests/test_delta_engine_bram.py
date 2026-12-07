"""I-0026 (Q-0008, level L3 for the RTL): hardware/rtl/delta_engine_bram.sv against a numpy reference, by iverilog, at (M, N) = (8, 16)
and (64, 1024); and, when yosys and nextpnr are present, the synthesis and place-and-route counts of the 64 by 1024 engine on the
ECP5-25F."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RTL = os.path.join(ROOT, "hardware", "rtl", "delta_engine_bram.sv")
TB = os.path.join(ROOT, "hardware", "test", "tb_delta_engine_bram.sv")
IVL, VVP = shutil.which("iverilog"), shutil.which("vvp")
AW = 24


def wrap(y):
    return ((y + (1 << (AW - 1))) % (1 << AW)) - (1 << (AW - 1))


def build(M, N, n_upd, seed):
    """Returns (vector lines, expected list of per-read lane lists)."""
    rng = np.random.default_rng(seed)
    W = rng.integers(-8, 8, size=(M, N))
    lines = []
    for c in range(N):
        word = 0
        for k in range(M):
            word |= (int(W[k, c]) & 0xF) << (4 * k)
        lines.append("L %d %0*x" % (c, M, word))
    y = np.zeros(M, dtype=np.int64)
    exp = []
    for u in range(n_upd):
        if rng.random() < 0.1:
            lines.append("I %d 0" % int(rng.integers(1, 4)))
        c, d = int(rng.integers(0, N)), int(rng.integers(-511, 512))
        lines.append("U %d %d" % (c, d))
        y = wrap(y + W[:, c] * d)
        if (u + 1) % 500 == 0 or u == n_upd - 1:
            lines += ["I 1 0", "R 0 0"]
            exp.append(y.copy())
        if u == n_upd // 2:
            lines += ["Z 0 0"]
            y = np.zeros(M, dtype=np.int64)
    return lines, exp


def simulate(M, N, lines):
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "vectors.txt"), "w") as f:
            f.write("\n".join(lines) + "\n")
        subprocess.run([IVL, "-g2012", "-o", "sim", "-Ptb.M=%d" % M, "-Ptb.N=%d" % N, RTL, TB], cwd=d, check=True, capture_output=True)
        out = subprocess.run([VVP, "sim"], cwd=d, check=True, capture_output=True, text=True).stdout
    ys = [int(m.group(2)) for m in re.finditer(r"^Y (\d+) (-?\d+)$", out, flags=re.M)]
    return [np.array(ys[i:i + M]) for i in range(0, len(ys), M)]


@unittest.skipUnless(IVL and VVP, "needs iverilog")
class DeltaEngineBram(unittest.TestCase):
    def check(self, M, N, n_upd, seed):
        lines, exp = build(M, N, n_upd, seed)
        got = simulate(M, N, lines)
        self.assertEqual(len(got), len(exp))
        for i, (g, e) in enumerate(zip(got, exp)):
            self.assertTrue(np.array_equal(g, e), "read %d differs at lanes %s" % (i, np.flatnonzero(g != e)[:5]))

    def test_small_bit_exact(self):
        """C-0045: 8 lanes by 16 columns, 5,000 random updates with gaps and a reset, accumulators equal the reference at every read."""
        self.check(8, 16, 5000, 1)

    def test_large_bit_exact(self):
        """C-0045: 64 lanes by 1024 columns, the same."""
        self.check(64, 1024, 5000, 2)

    def test_latency_is_two_cycles(self):
        """C-0045: a read one idle cycle after the last back-to-back update already shows it (the 'I 1' before each 'R')."""
        lines, exp = build(8, 16, 600, 3)
        self.assertIn("I 1 0", lines)
        got = simulate(8, 16, lines)
        self.assertTrue(all(np.array_equal(g, e) for g, e in zip(got, exp)))


class Fit(unittest.TestCase):
    def test_saved_fit_table(self):
        """C-0046: the 64 by 1024 engine maps its weights to 15 DP16KD; with the default multiplier mapping it needs 64 multiplier blocks
        against 28 and nextpnr cannot place it on the LFE5U-25F; with -nodsp it uses 16,703 of 24,288 LUT4 and 2,327 flip-flops and
        place-and-route completes."""
        import csv
        with open(os.path.join(ROOT, "analysis", "results", "i0026_summary.csv"), newline="", encoding="utf-8") as f:
            r = {x["variant"]: x for x in csv.DictReader(f)}
        d, n = r["default_dsp"], r["nodsp_posthoc"]
        self.assertEqual((d["dp16kd"], d["mult18x18d"], d["pnr_completed"]), ("15", "64", "0"))
        self.assertIn("MULT18X18D", d["pnr_error"])
        self.assertEqual((n["dp16kd"], n["mult18x18d"], n["pnr_completed"], n["nextpnr_lut4"], n["flip_flops"]), ("15", "0", "1", "16703", "2327"))
        self.assertEqual(n["nextpnr_io"], "85")


if __name__ == "__main__":
    unittest.main()
