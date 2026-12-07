"""Tests for the simulator's assumed energy model (sim/energy.py, D-0013; C-0053, C-0054, C-0055): the coefficients, the tiers, a closed
form of the dense energy, the sum over blocks, streamed against resident weights, and the label of an edited coefficient.
Modelled dynamic energy at 45 nm; nothing here is measured. Needs numpy only."""
import http.client
import json
import os
import sys
import threading
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from sim import energy as EN  # noqa: E402
from sim import engine as E  # noqa: E402
from sim import server as S  # noqa: E402

B, M = E.B, E.M


class Model(unittest.TestCase):
    def test_tiers_are_the_source_figures_per_byte(self):
        c = EN.coefficients()
        self.assertEqual([EN.tier_pj(s, c) for s in (1, 8192, 8193, 32768, 32769, 1 << 20, (1 << 20) + 1)], [1.25, 1.25, 2.5, 2.5, 12.5, 12.5, 244.0])
        self.assertAlmostEqual(10.0 / 8, 1.25)        # 10 pJ per 64-bit access of an 8 KB cache (S-0027, Fig. 1.1.9)
        self.assertAlmostEqual(1.95e3 / 8, 243.75, delta=0.5)   # the middle of 1.3 to 2.6 nJ
        self.assertEqual((c["e_mac_pj"], c["e_resident_pj_per_byte"]), (0.3, 0.0))   # 0.2 pJ 8-bit multiply + 0.1 pJ 32-bit add

    def test_coefficients_validated_and_labelled(self):
        self.assertEqual(EN.label(EN.coefficients()), "assumed model")
        self.assertEqual(EN.label(EN.coefficients({"e_mac_pj": 0.31})), "own assumption")
        for bad in ({"nope": 1}, {"e_mac_pj": -1}, {"e_mem_scale": 0}):
            with self.assertRaises(ValueError):
                EN.coefficients(bad)

    def test_closed_form_of_dense_energy(self):
        c = EN.coefficients()
        for sc in E.list_scenarios():
            tick, k = sc["decision_hz"], len(sc["sensors"])
            expect = 0.0
            for s in sc["sensors"]:
                n, r = s["inputs"], s["rate_hz"]
                expect += r * M * n * c["e_mac_pj"]                                                      # operator MACs
                expect += r * (n * B.B_IN + M * B.B_OUT) * EN.tier_pj(n * B.B_IN + n * B.B_STATE + M * B.B_OUT, c)   # operator state bytes
                expect += r * 2 * n * B.B_IN * EN.tier_pj(n * B.B_IN, c)                                  # front end
            head_other = M * B.B_OUT * k + E.HEAD_OUT * B.B_OUT
            expect += tick * (E.HEAD_OUT * M * k * c["e_mac_pj"] + head_other * EN.tier_pj(head_other, c))
            expect += tick * (E.APPRAISAL_BYTES + E.SUPERVISOR_BYTES + E.ACTUATOR_BYTES) * EN.tier_pj(8192, c)
            got = E.simulate(sc, {"mode": "dense"})["totals"]["avg_power_pw"]
            self.assertAlmostEqual(got / expect, 1.0, places=4, msg=sc["id"])

    def test_pinned_value(self):
        """The hand-computed dense power of grip-and-release: 6,144 pW of MACs and 24,300 pW of state traffic."""
        r = E.simulate(E.load_scenario("grip-and-release"), {"mode": "dense"})
        self.assertAlmostEqual(r["totals"]["avg_power_pw"], 30444.0, delta=0.5)
        self.assertEqual(r["power"]["avg_terms_pw"], {"mac": 6144.0, "state": 24300.0, "weight": 0.0})

    def test_blocks_sum_to_total_and_terms_to_blocks(self):
        for sc in E.list_scenarios():
            for mode in E.OPERATORS:
                r = E.simulate(sc, {"mode": mode})
                tot = sum(b["avg_power_pw"] for b in r["blocks"].values())
                self.assertAlmostEqual(tot, r["totals"]["avg_power_pw"], delta=0.05 * len(r["blocks"]), msg=(sc["id"], mode))
                self.assertAlmostEqual(sum(r["power"]["avg_terms_pw"].values()), r["totals"]["avg_power_pw"], delta=0.05 * len(r["blocks"]))
                for b in r["blocks"].values():
                    self.assertAlmostEqual(sum(b["power_terms_pw"].values()), b["avg_power_pw"], delta=0.01)

    def test_streamed_uses_more_than_resident(self):
        for sc in E.list_scenarios():
            for mode in E.OPERATORS:
                res = E.simulate(sc, {"mode": mode, "resident": True})["totals"]["avg_power_pw"]
                stream = E.simulate(sc, {"mode": mode, "resident": False})["totals"]["avg_power_pw"]
                self.assertGreater(stream, res, (sc["id"], mode))

    def test_edited_coefficient_is_an_own_assumption_and_changes_power(self):
        sc = E.load_scenario("idle")
        base, edited = E.simulate(sc), E.simulate(sc, None, {"e_mac_pj": 3.0})
        self.assertEqual((base["power"]["label"], edited["power"]["label"]), ("assumed model", "own assumption"))
        self.assertGreater(edited["totals"]["avg_power_pw"], base["totals"]["avg_power_pw"])
        self.assertEqual(edited["totals"]["avg_macs_per_s"], base["totals"]["avg_macs_per_s"])    # counts do not depend on the energy model

    def test_ratio_depends_only_on_the_mac_to_memory_ratio_when_resident_weights_are_free(self):
        sc = E.load_scenario("voice-in-noise")
        r = lambda co: E.simulate(sc, {"mode": "thr2_delta"}, co)["totals"]["avg_power_pw"] / E.simulate(sc, {"mode": "dense"}, co)["totals"]["avg_power_pw"]  # noqa: E731
        self.assertAlmostEqual(r({"e_mac_pj": 3.0}), r({"e_mem_scale": 0.1}), places=3)


class ServerAcceptsCoefficients(unittest.TestCase):
    def test_api(self):
        srv = S.make_server(port=0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            def get(path):
                c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=20)
                c.request("GET", path)
                r = c.getresponse()
                return r.status, json.loads(r.read())
            st, r = get("/api/run?scenario=idle&e_mac_pj=3&e_resident_pj_per_byte=1.25&e_mem_scale=2")
            self.assertEqual((st, r["power"]["label"], r["power"]["coefficients"]["e_mem_scale"]), (200, "own assumption", 2.0))
            self.assertEqual(get("/api/run?scenario=idle&e_mac_pj=-1")[0], 400)
            self.assertEqual(get("/api/run?scenario=idle&e_mac_pj=abc")[0], 400)
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
