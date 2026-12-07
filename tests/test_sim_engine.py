"""Tests for the simulator engine (sim/engine.py): scenario validation, determinism, and the agreement of its counted costs with the
earlier analyses (analysis/i0007_speech_commands.py:run_clip, C-0050). Needs numpy only. Level L1: counted MACs and bytes."""
import copy
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from sim import engine as E  # noqa: E402

B, C, M = E.B, E.C, E.M


def design(sc, mode, resident=True, bits=4):
    return E.simulate(sc, {"mode": mode, "resident": resident, "weight_bits": bits})


class Scenarios(unittest.TestCase):
    def test_all_scenarios_valid_and_named_by_file(self):
        names = sorted(f for f in os.listdir(E.SCENARIOS) if f.endswith(".json"))
        scs = E.list_scenarios()
        self.assertGreaterEqual(len(scs), 5)
        self.assertEqual([s["id"] + ".json" for s in scs], names)
        self.assertEqual(len({s["id"] for s in scs}), len(scs))

    def test_validation_rejects(self):
        sc = E.load_scenario("grip-and-release")
        bad = []
        for edit in (lambda s: s.update(extra=1), lambda s: s["operator"].update(weight_bits=3), lambda s: s["operator"].update(mode="x"),
                     lambda s: s["sensors"].append(copy.deepcopy(s["sensors"][0])), lambda s: s.update(id="Bad Id"),
                     lambda s: s["sensors"][0].update(inputs=0), lambda s: s.update(duration_s=500), lambda s: s["operator"].update(resident=1)):
            s = copy.deepcopy(sc)
            edit(s)
            bad.append(s)
        for s in bad:
            with self.assertRaises(ValueError):
                E.validate_scenario(s)
        with self.assertRaises(ValueError):
            E.simulate(sc, {"weight_bits": 5})


class Costs(unittest.TestCase):
    def test_deterministic_and_seeded(self):
        sc = E.load_scenario("touch-and-vision")
        self.assertEqual(E.simulate(sc), E.simulate(sc))
        other = copy.deepcopy(sc)
        other["seed"] += 1
        self.assertNotEqual(E.simulate(sc)["blocks"]["o0"], E.simulate(other)["blocks"]["o0"])

    def test_dense_is_closed_form(self):
        for sc in E.list_scenarios():
            r = design(sc, "dense")
            expect = sum(s["rate_hz"] * M * s["inputs"] for s in sc["sensors"]) + sc["decision_hz"] * E.HEAD_OUT * M * len(sc["sensors"])
            self.assertAlmostEqual(r["totals"]["avg_macs_per_s"], expect, delta=expect * 1e-4, msg=sc["id"])
            for i, s in enumerate(sc["sensors"]):    # a sensor reads one frame per step
                self.assertAlmostEqual(r["blocks"]["s%d" % i]["avg_bytes_per_s"], s["rate_hz"] * s["inputs"] * B.B_IN, delta=1e-2)

    def test_operator_block_equals_run_clip(self):
        sc = E.load_scenario("grip-and-release")
        s = sc["sensors"][0]
        X, _ = E.make_stream(s, sc["seed"], sc["duration_s"], 0)
        for mode, (thr, refresh) in (("exact_delta", (1, False)), ("thr2_delta", (2, True))):
            _, macs, byt = E.A.run_clip(X, B.int4(B.weights(s["inputs"])), thr, None, refresh)
            r = design(sc, mode, resident=False)["blocks"]["o0"]
            self.assertAlmostEqual(r["avg_macs_per_s"], macs.sum() / sc["duration_s"], delta=1e-2, msg=mode)
            self.assertAlmostEqual(r["avg_bytes_per_s"], byt.sum() / sc["duration_s"], delta=1e-2, msg=mode)

    def test_resident_weights_remove_exactly_the_weight_bytes(self):
        sc = E.load_scenario("wide-and-sparse")
        for bits in (2, 4, 8):
            res, stream = design(sc, "exact_delta", True, bits)["blocks"]["o0"], design(sc, "exact_delta", False, bits)["blocks"]["o0"]
            self.assertAlmostEqual(stream["avg_bytes_per_s"] - res["avg_bytes_per_s"], res["avg_macs_per_s"] * bits / 8.0, delta=0.5)

    def test_what_the_scenarios_are_for(self):
        """C-0050 and C-0052 in the simulator: delta saves MACs where inputs are sparse and not on noisy audio, and with the weights
        resident it never moves fewer bytes than dense."""
        tot = {(s["id"], m): design(s, m)["totals"] for s in E.list_scenarios() for m in E.OPERATORS}
        self.assertLess(tot[("wide-and-sparse", "exact_delta")]["avg_macs_per_s"], 0.05 * tot[("wide-and-sparse", "dense")]["avg_macs_per_s"])
        self.assertLess(tot[("idle", "exact_delta")]["avg_macs_per_s"], 0.05 * tot[("idle", "dense")]["avg_macs_per_s"])
        self.assertGreater(tot[("voice-in-noise", "exact_delta")]["avg_macs_per_s"], 0.8 * tot[("voice-in-noise", "dense")]["avg_macs_per_s"])
        for s in ("wide-and-sparse", "idle", "grip-and-release", "voice-in-noise"):
            for m in ("exact_delta", "thr2_delta"):
                self.assertGreater(tot[(s, m)]["avg_bytes_per_s"], tot[(s, "dense")]["avg_bytes_per_s"], (s, m))

    def test_bursts_show_in_time_and_no_power_is_claimed(self):
        r = design(E.load_scenario("grip-and-release"), "thr2_delta")
        macs = r["blocks"]["o0"]["macs_per_s"]
        self.assertEqual(len(macs), E.NBINS)
        quiet, burst = sum(macs[0:20]) / 20, sum(macs[27:33]) / 6
        self.assertGreater(burst, 5 * quiet)
        self.assertEqual(r["power"]["label"], "assumed model")
        self.assertIn("not measured", r["level"])
        self.assertTrue(all(n["fidelity"] in ("counted", "assumed", "synthetic") for n in r["graph"]["nodes"]))


if __name__ == "__main__":
    unittest.main()
