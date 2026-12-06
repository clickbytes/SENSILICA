#!/usr/bin/env python3
"""I-0004 / Q-0013: does the capped int4 delta operator still win when eligibility bounds its output error?

    python analysis/i0004_error_bound.py            write analysis/results/i0004_summary.csv
    python analysis/i0004_error_bound.py --check    regenerate and compare with the saved file

Level L1 (D-0004). Every parameter is fixed by the prediction written in iterations/I-0004.md before this file existed.
Reuses the streams, operators, detector and byte model of analysis/i0003_bounded_delta.py. Dependencies: numpy.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0003_bounded_delta as C  # noqa: E402

B = C.B
OUT = os.path.join(HERE, "results", "i0004_summary.csv")
MEAN_BOUND, P99_BOUND = 0.05, 0.25
OPERATORS = [("R1_int4_delta", None, 2), ("R2_cap_n16", "n16", 2), ("R2_cap_n8", "primary", 2),
             ("R2_cap_n4", "n4", 2), ("R2_cap_n8_thr1", "primary", 1)]


def cap(kind, which):
    return C.K_PRIMARY[kind] if which == "primary" else C.K_SENS[which][kind]


def scale(kind):
    """Median over the labelled events of the development seed of the largest R0 residual inside the event window."""
    X, ev = C.make_stream(kind, B.DEV_SEED)
    r = B.residual(X @ B.int4(C.weights(kind)).T)
    return float(np.median([r[a:b + 2].max() for a, b in ev]))


def evaluate(kind, seed, D, S):
    X, ev = C.make_stream(kind, seed)
    n = X.shape[1]
    W4 = B.int4(C.weights(kind))
    dense8 = B.M * n
    Y0, m0, b0, _, _ = C.run_dense4(X, W4)
    det0, fa0 = B.score(B.residual(Y0), ev, D)
    rows = {}
    for name, which, thr in OPERATORS:
        C.THR = thr
        try:
            Y, macs, byt, cmps, pend = C.run_r1(X, W4) if which is None else C.run_r2(X, W4, cap(kind, which))
        finally:
            C.THR = 2
        err = np.max(np.abs(Y - Y0), axis=1) / S
        det, fa = B.score(B.residual(Y), ev, D)
        k = None if which is None else cap(kind, which)
        rows[name] = dict(
            err_mean=float(err.mean()), err_p99=float(np.percentile(err, 99)), err_max=float(err.max()),
            macs_rel0=macs.sum() / m0.sum(), bytes_rel0=byt.sum() / b0.sum(),
            worst_macs_frac=macs[1:].max() / dense8, worst_bytes_rel0=byt[1:].max() / b0.max(),
            recall_drop=100.0 * (np.mean(det0) - np.mean(det)), false_alarm_per_1000=1000.0 * fa / C.T,
            select_cmp_per_step=0.0 if k is None else n * math.ceil(math.log2(k + 1)),
            fa_ref=1000.0 * fa0 / C.T)
    return rows


def summarise(kind):
    D, S = C.calibrate(kind), scale(kind)
    assert S > 0, "P1: the scale of %s is not positive" % kind
    per_seed = [evaluate(kind, s, D, S) for s in B.TEST_SEEDS]
    out = []
    for name, _which, _thr in OPERATORS:
        row = {"stream": kind, "operator": name, "scale_S": round(S, 1), "detector_threshold": round(D, 1)}
        for key in per_seed[0][name]:
            v = np.array([p[name][key] for p in per_seed], dtype=float)
            row[key] = round(float(v.mean()), 4)
            row[key + "_max"] = round(float(v.max()), 4)
        capped = name != "R1_int4_delta"
        err_ok = row["err_mean"] <= MEAN_BOUND and row["err_p99"] <= P99_BOUND
        recall_ok = row["recall_drop"] <= C.RECALL_TOL and row["false_alarm_per_1000"] <= row["fa_ref"] + C.FA_TOL
        gain_ok = row["macs_rel0"] <= C.GAIN and row["bytes_rel0"] <= C.GAIN
        bound_ok = row["worst_macs_frac_max"] <= C.BOUND_MACS and row["worst_bytes_rel0_max"] <= 1.0
        row.update(meets_error_bound="yes" if err_ok else "no", recall_rule="yes" if recall_ok else "no",
                   gain_rule="yes" if gain_ok else "no", worst_step_bound=("yes" if bound_ok else "no") if capped else "",
                   wins="yes" if (err_ok and recall_ok and gain_ok and (bound_ok or not capped)) else "no")
        out.append(row)
    return out


def build_rows():
    rows = []
    for kind in C.STREAMS:
        rows += summarise(kind)
    return rows


def main(argv):
    rows = build_rows()
    if argv == ["--check"]:
        tmp = OUT + ".new"
        B.write(rows, tmp)
        same = open(tmp, "rb").read() == open(OUT, "rb").read()
        os.remove(tmp)
        print("i0004: saved table %s the regenerated one" % ("matches" if same else "DIFFERS from"))
        return 0 if same else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    B.write(rows, OUT)
    print("wrote", OUT, "(%d rows)" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
