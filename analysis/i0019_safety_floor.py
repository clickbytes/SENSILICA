#!/usr/bin/env python3
"""I-0019 / Q-0022 (L1): the safety floor of the appraisal core of D-0008 on real DIGIT streams with injected faults.

    python analysis/i0019_safety_floor.py --data DIR     write analysis/results/i0019_summary.csv
    python analysis/i0019_safety_floor.py --selftest

Every parameter was fixed by the prediction written in iterations/I-0019.md before this file existed.
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import appraisal_core_ref as R  # noqa: E402

OUT = os.path.join(HERE, "results", "i0019_summary.csv")
P_FAULT, SEED, N_OUT = 0.05, 0, 32


def check(streams, W, p=P_FAULT, seed=SEED):
    """streams: list of (steps, n) integer arrays. Returns a dict of counts."""
    rng = np.random.default_rng(seed)
    core = R.AppraisalCore([R.Group("sensor", safety=True), R.Group("frame", floor=0)])
    c = dict(steps=0, fault_steps=0, p1_viol=0, p2_viol=0, nofault_steps=0, lowered=0, p4_viol=0)
    for Q in streams:
        Q = Q.astype(np.int64)
        yprev = Q[0] @ W.T
        for t in range(1, len(Q)):
            y = Q[t] @ W.T
            changed = R.Q * int((np.abs(Q[t] - Q[t - 1]) >= 1).sum()) / Q.shape[1]
            dout = R.Q * min(1.0, float(np.abs(y - yprev).sum()) / (float(np.abs(yprev).sum()) + 1))
            fault = int(rng.random() < p)
            o = core.step(changed, dout, 128, fault)
            s, f = o["sensor"], o["frame"]
            c["steps"] += 1
            c["p1_viol"] += int((s.cap_index, s.threshold, s.refresh) != (3, 1, 32))
            if fault:
                c["fault_steps"] += 1
                c["p2_viol"] += int(f.cap_index != 3)
            else:
                c["nofault_steps"] += 1
                c["lowered"] += int(f.cap_index < 3)
            for x in (s, f):
                c["p4_viol"] += int(x.cap_index not in range(4) or x.threshold not in R.THRESHOLDS or x.refresh not in R.REFRESHES)
            yprev = y
    return c


def main(data):
    import i0014_digit_frontends as F
    from i0010_hoi_touch import B
    wins = F.windows(data)["F1_left_32"]
    W = B.int4(B.weights(wins[0]["q"].shape[1]))
    c = check([w["q"] for w in wins], np.asarray(W).astype(np.int64))
    c["windows"] = len(wins)
    c["lowered_frac_nofault"] = c["lowered"] / c["nofault_steps"]
    print(c)
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(c), lineterminator="\n")
        wr.writeheader()
        wr.writerow({k: (("%.6g" % v) if isinstance(v, float) else v) for k, v in c.items()})


def selftest():
    rng = np.random.default_rng(1)
    W = rng.integers(-8, 8, size=(4, 16))
    c = check([rng.integers(0, 255, size=(50, 16)) for _ in range(5)], W)
    assert c["steps"] == 245 and c["p1_viol"] == 0 and c["p4_viol"] == 0
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
