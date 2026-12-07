"""Tests for I-0032 (Q-0004, energy part): the modelled energy of dense and delta designs on the five scenarios of the simulator, from
analysis/results/i0032_summary.csv written by analysis/i0032_energy.py. Assumed 45 nm dynamic-energy model (D-0013; C-0053, C-0054, C-0055);
modelled, not measured. The test regenerates two scenarios and compares them with the table."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
sys.path.insert(0, ROOT)
TABLE = os.path.join(ROOT, "analysis", "results", "i0032_summary.csv")


def table():
    with open(TABLE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def R(rows, scenario, coeff_set, operator="thr2_delta"):
    return float([r for r in rows if r["kind"] == "power" and r["scenario"] == scenario and r["coeff_set"] == coeff_set and r["operator"] == operator][0]["ratio_vs_dense"])


class I0032(unittest.TestCase):
    def test_selftest(self):
        import i0032_energy as A
        A.selftest()

    def test_table_is_what_the_code_gives(self):
        import i0032_energy as A
        from sim import engine as E
        rows = table()
        for sid in ("grip-and-release", "voice-in-noise"):
            sc = E.load_scenario(sid)
            for mode in E.OPERATORS:
                p, _ = A.power(sc, mode, {})
                got = [float(r["avg_power_pw"]) for r in rows if r["scenario"] == sid and r["operator"] == mode and r["coeff_set"] == "default" and r["kind"] == "power"][0]
                self.assertAlmostEqual(got / p, 1.0, places=5)

    def test_ranking_and_its_sensitivity(self):
        """C-0056: at the assumed defaults thresholded delta uses less modelled energy than dense on idle (0.69), touch-and-vision (0.84) and
        wide-and-sparse (0.61), 4.5 per cent more on grip-and-release and 24 per cent more on voice-in-noise; the sign of each follows the MAC
        energy (crossings 0.39, 0.08, 0.16, 1.01, 0.08 pJ for the five scenarios) and reverses on every scenario if memory is ten times dearer;
        with resident weights at 1.25 pJ per byte delta wins on four of five. The memory term of dense exceeds its MAC term on four of five
        (not on wide-and-sparse)."""
        rows = table()
        d = {s: R(rows, s, "default") for s in ("grip-and-release", "idle", "touch-and-vision", "voice-in-noise", "wide-and-sparse")}
        self.assertTrue(d["idle"] < 1 and d["touch-and-vision"] < 1 and d["wide-and-sparse"] < 1 and d["voice-in-noise"] > 1)
        self.assertTrue(0.9 <= d["grip-and-release"] <= 1.1 and d["grip-and-release"] > 1)
        self.assertAlmostEqual(d["voice-in-noise"], 1.238, places=2)
        self.assertLess(R(rows, "grip-and-release", "mac0.6"), 1.0)
        self.assertGreater(R(rows, "voice-in-noise", "mac0.6"), 1.0)
        self.assertLess(R(rows, "voice-in-noise", "mac3.0"), 1.0)
        cross = {r["scenario"]: float(r["ratio_vs_dense"]) for r in rows if r["kind"] == "crossing"}
        self.assertTrue(0.6 < cross["voice-in-noise"] < 3.0)
        self.assertTrue(all(c < 0.4 for s, c in cross.items() if s != "voice-in-noise"))
        for s in d:
            self.assertGreater(R(rows, s, "mem_x10"), 1.0, s)
            self.assertLess(R(rows, s, "mac3.0"), 1.0, s)
        self.assertEqual(sum(R(rows, s, "res1.25") < 1.0 for s in d), 4)
        terms = {s: [r for r in rows if r["kind"] == "power" and r["scenario"] == s and r["coeff_set"] == "default" and r["operator"] == "dense"][0] for s in d}
        self.assertEqual(sorted(s for s, r in terms.items() if float(r["state_pw"]) > float(r["mac_pw"])), ["grip-and-release", "idle", "touch-and-vision", "voice-in-noise"])
        self.assertGreater(float(terms["wide-and-sparse"]["mac_pw"]), float(terms["wide-and-sparse"]["state_pw"]))


if __name__ == "__main__":
    unittest.main()
