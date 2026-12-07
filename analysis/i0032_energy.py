#!/usr/bin/env python3
"""I-0032 / Q-0004: modelled energy of dense and delta designs on the five scenarios of the simulator, under the assumed 45 nm model of
D-0013 (sim/energy.py), and the sensitivity of the ranking to the coefficients. Modelled, not measured; dynamic energy only.

    python analysis/i0032_energy.py          write analysis/results/i0032_summary.csv
    python analysis/i0032_energy.py --selftest

Every parameter was fixed by the prediction written in iterations/I-0032.md before this file existed. Needs numpy only."""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from sim import engine as E  # noqa: E402

OUT = os.path.join(HERE, "results", "i0032_summary.csv")
SETS = {"default": {}, "mac0.6": {"e_mac_pj": 0.6}, "mac1.0": {"e_mac_pj": 1.0}, "mac3.0": {"e_mac_pj": 3.0}, "res1.25": {"e_resident_pj_per_byte": 1.25},
        "mem_x0.1": {"e_mem_scale": 0.1}, "mem_x10": {"e_mem_scale": 10.0}}


def power(sc, mode, co, resident=True):
    r = E.simulate(sc, {"mode": mode, "resident": resident}, co)
    t = r["power"]["avg_terms_pw"]
    return r["totals"]["avg_power_pw"], t


def crossing(sc, mode="thr2_delta"):
    """The MAC energy (pJ) at which the energy of `mode` equals that of dense, by bisection; None if there is no sign change in [0.01, 100]."""
    f = lambda e: power(sc, mode, {"e_mac_pj": e})[0] - power(sc, "dense", {"e_mac_pj": e})[0]   # noqa: E731
    lo, hi = 0.01, 100.0
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(40):
        mid = (lo * hi) ** 0.5
        lo, hi = (mid, hi) if f(lo) * f(mid) > 0 else (lo, mid)
    return (lo * hi) ** 0.5


def main():
    rows = []
    for sc in E.list_scenarios():
        for name, co in SETS.items():
            dense, _ = power(sc, "dense", co)
            for mode in E.OPERATORS:
                p, t = power(sc, mode, co)
                rows.append(dict(kind="power", scenario=sc["id"], operator=mode, coeff_set=name, avg_power_pw=p, mac_pw=t["mac"], state_pw=t["state"],
                                 weight_pw=t["weight"], ratio_vs_dense=p / dense))
        for mode in E.OPERATORS:
            p, t = power(sc, mode, {}, resident=False)
            dense, _ = power(sc, "dense", {}, resident=False)
            rows.append(dict(kind="power", scenario=sc["id"], operator=mode, coeff_set="streamed", avg_power_pw=p, mac_pw=t["mac"], state_pw=t["state"],
                             weight_pw=t["weight"], ratio_vs_dense=p / dense))
        rows.append(dict(kind="crossing", scenario=sc["id"], operator="thr2_delta", coeff_set="e_mac_pj", ratio_vs_dense=crossing(sc)))
    cols = ["kind", "scenario", "operator", "coeff_set", "avg_power_pw", "mac_pw", "state_pw", "weight_pw", "ratio_vs_dense"]
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, float) else ("" if v is None else v)) for k, v in r.items()})
    print("wrote", OUT, len(rows), "rows")


def selftest():
    sc = E.load_scenario("idle")
    assert power(sc, "dense", {})[0] > 0
    c = crossing(E.load_scenario("voice-in-noise"))
    assert c is not None and 0.5 < c < 5, c
    print("selftest ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
