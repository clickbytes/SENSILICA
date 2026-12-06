"""Formal check of hardware/rtl/safety_supervisor.sv with SymbiYosys (bounded model check and k-induction, z3), and a
check that the properties are not vacuous: three deliberate faults in a copy of the RTL must each be refuted."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RTL = os.path.join(ROOT, "hardware", "rtl")
SBY = shutil.which("sby") or os.path.join(os.path.expanduser("~"), ".local", "bin", "sby")

MUTANTS = {
    "timeout three cycles late": (r"hb_age >= CW'\(HB_TIMEOUT\)\) && !heartbeat", "hb_age >= CW'(HB_TIMEOUT+3)) && !heartbeat"),
    "negative limit moved": (r"\(req < NLIM\)", "(req < -LIM-100)"),
    "restart in one cycle": (r"good \+ 1'b1 >= RW'\(RESTART_GOOD\)", "1'b1"),
}


def run_sby(rtl_text):
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "safety_supervisor.sv"), "w") as f:
            f.write(rtl_text)
        shutil.copy(os.path.join(RTL, "safety_supervisor.sby"), d)
        env = dict(os.environ, PATH=os.path.dirname(SBY) + os.pathsep + os.environ["PATH"])
        r = subprocess.run([SBY, "-f", "safety_supervisor.sby"], cwd=d, capture_output=True, text=True, env=env)
        return r.returncode, r.stdout


@unittest.skipUnless(os.path.isfile(SBY) and shutil.which("yosys") and shutil.which("z3"),
                     "needs sby, yosys and z3 (docs/TOOLCHAIN.md)")
class SupervisorFormal(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(RTL, "safety_supervisor.sv")) as f:
            self.rtl = f.read()

    def test_properties_hold(self):
        code, out = run_sby(self.rtl)
        self.assertEqual(code, 0, out[-2500:])
        self.assertIn("[safety_supervisor_prove] DONE (PASS", out)
        self.assertIn("[safety_supervisor_bmc] DONE (PASS", out)

    def test_each_fault_is_refuted(self):
        for name, (pattern, replacement) in MUTANTS.items():
            mutant, n = re.subn(pattern, replacement, self.rtl)
            self.assertEqual(n, 1, "the fault '%s' does not apply to the RTL any more" % name)
            code, _ = run_sby(mutant)
            self.assertNotEqual(code, 0, "the fault '%s' was not caught by any property" % name)


if __name__ == "__main__":
    unittest.main()
