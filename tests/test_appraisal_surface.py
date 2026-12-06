"""I-0022 (Q-0025, level L3 for the RTL): what hardware/rtl/appraisal_core.sv exposes, read from the source and from Yosys.
Needs yosys; skips without it."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "hardware", "rtl", "appraisal_core.sv")
YOSYS = shutil.which("yosys")


def netlist():
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "n.json")
        subprocess.run([YOSYS, "-q", "-p", "read_verilog -sv %s; synth -top appraisal_core; write_json %s" % (SRC, out)],
                       check=True, capture_output=True)
        with open(out) as fh:
            return json.load(fh)


@unittest.skipUnless(YOSYS, "needs yosys")
class Surface(unittest.TestCase):
    def test_ports_state_and_structure(self):
        """C-0040: only the declared ports, 27 flip-flops, one module, no memory, no system task outside FORMAL."""
        n = netlist()
        self.assertEqual(list(n["modules"]), ["appraisal_core"])
        ports = {k: (v["direction"], len(v["bits"])) for k, v in n["modules"]["appraisal_core"]["ports"].items()}
        self.assertEqual(ports, {"clk": ("input", 1), "rst": ("input", 1), "changed": ("input", 10), "delta_out": ("input", 10),
                                 "mac_used": ("input", 10), "fault": ("input", 1), "s_cap": ("output", 2), "s_thr": ("output", 2),
                                 "s_ref": ("output", 2), "f_cap": ("output", 2), "f_thr": ("output", 2), "f_ref": ("output", 2)})
        cells = n["modules"]["appraisal_core"]["cells"].values()
        ff = [c for c in cells if c["type"].startswith("$_") and "DFF" in c["type"]]
        self.assertEqual(len(ff), 27)
        self.assertFalse([c for c in cells if "$mem" in c["type"] or c["type"].startswith("$_TBUF")])
        text = open(SRC).read()
        formal = text.index("`ifdef FORMAL")
        live = text[:formal]
        for bad in ("inout", "$readmem", "$display", "$fopen", "initial"):
            self.assertNotIn(bad, live, bad)
        self.assertEqual(len(re.findall(r"^\s*module\s", text, flags=re.M)), 1)


if __name__ == "__main__":
    unittest.main()
