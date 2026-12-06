"""I-0020 (Q-0023, level L3 for the RTL): hardware/rtl/appraisal_core.sv against analysis/appraisal_core_ref.py on 20,000 shared
vectors (iverilog), the formal properties (SymbiYosys, k-induction, z3) and three mutants that the formal run must refute."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import appraisal_core_ref as R  # noqa: E402

RTL = os.path.join(ROOT, "hardware", "rtl")
TB = os.path.join(ROOT, "hardware", "test", "tb_appraisal_core.sv")
SBY = shutil.which("sby") or os.path.join(os.path.expanduser("~"), ".local", "bin", "sby")
IVL = shutil.which("iverilog")
N_STEPS = 20000
MUTANTS = {
    "safety cap taken from want": ("assign s_cap = 2'd3;", "assign s_cap = want;"),
    "fault override removed": ("wire [1:0] want = fault ? 2'd3 : w2;", "wire [1:0] want = w2;"),
    "state clamp removed": ("(v > 10'd256) ? 9'd256 : v[8:0]", "v[8:0]"),
    "reset state back to zero": ("begin U <= 9'd256; N <= 9'd256;", "begin U <= '0; N <= '0;"),
}


def vectors(n=N_STEPS, seed=0):
    rng = np.random.default_rng(seed)
    v, fault_left, stuck_left, f = [], 0, 0, 0
    for _ in range(n):
        if stuck_left:
            stuck_left -= 1
        elif fault_left:
            fault_left -= 1
        else:
            r = rng.random()
            if r < 0.01:
                stuck_left, f = 200 + int(rng.integers(0, 100)), 1
            elif r < 0.03:
                fault_left, f = int(rng.integers(1, 20)), 1
            else:
                f = 0
        if not stuck_left and not fault_left:
            f = 0
        v.append((int(rng.integers(0, 301)), int(rng.integers(0, 301)), int(rng.integers(0, 301)), f))
    return v


def expected(vs):
    core = R.AppraisalCore([R.Group("sensor", safety=True), R.Group("frame", floor=0)], start_fine=True)
    rc = {32: 0, 64: 1, 128: 2}
    out = []
    for c, d, m, f in vs:
        o = core.step(c, d, m, f)
        s, g = o["sensor"], o["frame"]
        out.append((s.cap_index, s.threshold - 1, rc[s.refresh], g.cap_index, g.threshold - 1, rc[g.refresh]))
    return out


def run_sby(rtl_text):
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "appraisal_core.sv"), "w") as fh:
            fh.write(rtl_text)
        shutil.copy(os.path.join(RTL, "appraisal_core.sby"), d)
        env = dict(os.environ, PATH=os.path.dirname(SBY) + os.pathsep + os.environ["PATH"])
        r = subprocess.run([SBY, "-f", "appraisal_core.sby"], cwd=d, capture_output=True, text=True, env=env)
        return r.returncode, r.stdout


def simulate(rtl_text, vs):
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "appraisal_core.sv"), "w") as fh:
            fh.write(rtl_text)
        with open(os.path.join(d, "vectors.txt"), "w") as fh:
            fh.writelines("%d %d %d %d\n" % v for v in vs)
        subprocess.run([IVL, "-g2012", "-o", "sim", os.path.join(d, "appraisal_core.sv"), TB], cwd=d, check=True, capture_output=True)
        out = subprocess.run(["vvp", "sim"], cwd=d, check=True, capture_output=True, text=True).stdout
    return [tuple(int(x) for x in ln.split()) for ln in out.splitlines() if re.fullmatch(r"(\d+ ){5}\d+", ln.strip())]


class AppraisalRtl(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(RTL, "appraisal_core.sv")) as fh:
            self.rtl = fh.read()

    def test_default_reference_is_unchanged(self):
        """C-0039: the default of the reference still starts at zero (the tables of I-0017 to I-0019); start_fine starts at the finest."""
        a = R.AppraisalCore([R.Group("f")]).step(0, 0, 0, 0)["f"]
        b = R.AppraisalCore([R.Group("f")], start_fine=True).step(0, 0, 0, 0)["f"]
        self.assertEqual((a.cap_index, b.cap_index), (0, 3))
        self.assertEqual((b.threshold, b.refresh), (1, 32))

    @unittest.skipUnless(IVL and shutil.which("vvp"), "needs iverilog")
    def test_rtl_equals_reference(self):
        """C-0038 (a): 20,000 steps, outputs of both groups equal at every step."""
        vs = vectors()
        got, exp = simulate(self.rtl, vs), expected(vs)
        self.assertEqual(len(got), len(exp))
        bad = [i for i, (a, b) in enumerate(zip(got, exp)) if a != b]
        self.assertEqual(bad[:5], [], "first mismatches at steps %s" % bad[:5])
        self.assertTrue(any(f for *_, f in vs) and sum(f for *_, f in vs) > 1000)

    @unittest.skipUnless(os.path.isfile(SBY) and shutil.which("yosys") and shutil.which("z3"), "needs sby, yosys and z3")
    def test_formal_properties_hold(self):
        """C-0038 (b): P-A to P-D proved by k-induction at depth 20, inputs unconstrained."""
        code, out = run_sby(self.rtl)
        self.assertEqual(code, 0, out[-2000:])
        self.assertIn("prove", out)

    @unittest.skipUnless(os.path.isfile(SBY) and shutil.which("yosys") and shutil.which("z3"), "needs sby, yosys and z3")
    def test_mutants_are_refuted(self):
        """C-0038 (c): each deliberate fault is refuted, so the properties are not vacuous."""
        for name, (old, new) in MUTANTS.items():
            self.assertIn(old, self.rtl, name)
            code, _ = run_sby(self.rtl.replace(old, new))
            self.assertNotEqual(code, 0, "mutant survived: " + name)


if __name__ == "__main__":
    unittest.main()
