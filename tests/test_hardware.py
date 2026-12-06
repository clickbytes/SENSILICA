import os
import shutil
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV_PY = os.path.join(ROOT, ".venv", "bin", "python")


@unittest.skipUnless(shutil.which("verilator") and shutil.which("gcc") and os.path.isfile(VENV_PY),
                     "needs verilator, gcc and the project .venv with cocotb (docs/TOOLCHAIN.md)")
class HardwarePath(unittest.TestCase):
    def test_c_reference_and_rtl_agree(self):
        env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, "hardware", "test"),
                   PATH=os.path.join(ROOT, ".venv", "bin") + os.pathsep + os.environ["PATH"])
        r = subprocess.run([VENV_PY, os.path.join(ROOT, "hardware", "test", "run.py")], capture_output=True, text=True,
                           env=env, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])
        self.assertIn("RTL thresholded delta == C reference: ok", r.stdout)


if __name__ == "__main__":
    unittest.main()
