import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import doctor  # noqa: E402


class DoctorTest(unittest.TestCase):
    def test_self_test(self):
        self.assertEqual(doctor.self_test(), 0)

    def test_runs_and_never_fails_on_missing_tools(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "doctor.py"), "--stage", "17"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("tool", r.stdout)

    def test_every_tool_is_documented(self):
        with open(os.path.join(ROOT, "docs", "TOOLCHAIN.md"), encoding="utf-8") as f:
            text = f.read()
        for t in doctor.TOOLS:
            self.assertIn("`%s`" % t[0], text, "%s is probed by doctor.py but not in docs/TOOLCHAIN.md" % t[0])


if __name__ == "__main__":
    unittest.main()
