#!/usr/bin/env python3
"""I-0005 / Q-0014: threshold 1, three caps and two selection rules for the capped int4 delta operator.

    python analysis/i0005_age_and_cap.py            write analysis/results/i0005_summary.csv
    python analysis/i0005_age_and_cap.py --check    regenerate and compare with the saved file

Level L1 (D-0004). Every parameter is fixed by the prediction written in iterations/I-0005.md before this file existed.
Reuses the streams, detector, byte model and error scale of analysis/i0003_bounded_delta.py and i0004_error_bound.py.
Dependencies: numpy.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0004_error_bound as E  # noqa: E402

C, B = E.C, E.B
OUT = os.path.join(HERE, "results", "i0005_summary.csv")
CAPS = {"n8": lambda n: max(1, n // 8), "n4": lambda n: max(1, n // 4), "n2": lambda n: max(1, n // 2)}
AGE_DIV = 16.0


def run_capped(X, W4, K, rule):
    """Threshold 1, forced rotating block, no full recompute; `rule` is "M" (magnitude) or "A" (magnitude x (1 + age/16))."""
    n = X.shape[1]
    blk = math.ceil(n / C.REFRESH)
    Y = np.zeros((C.T, B.M), dtype=np.int64)
    macs, byt, cmps = np.zeros(C.T), np.zeros(C.T), np.zeros(C.T)
    xref = X[0].copy()
    age = np.zeros(n)
    y = W4 @ xref
    Y[0] = y
    macs[0], byt[0] = C.init_cost(n)
    for t in range(1, C.T):
        d = X[t] - xref
        age += 1
        r = t % C.REFRESH
        forced = [j for j in range(r * blk, min(n, (r + 1) * blk)) if d[j] != 0]
        over = np.flatnonzero(np.abs(d) >= 1)
        prio = np.abs(d[over]) * ((1.0 + age[over] / AGE_DIV) if rule == "A" else 1.0)
        fset = set(forced)
        cand = [j for j in over[np.argsort(-prio, kind="stable")] if j not in fset]
        chosen = forced + cand[:max(0, K - len(forced))]
        cmps[t] = n
        byt[t] = n * B.B_IN + n * B.B_STATE + B.M * B.B_OUT
        if chosen:
            idx = np.array(chosen)
            y = y + W4[:, idx] @ d[idx]
            xref[idx] = X[t][idx]
            age[idx] = 0
            macs[t] = B.M * len(chosen)
            byt[t] += len(chosen) * B.M * C.BW4 + B.M * B.B_OUT + len(chosen) * B.B_STATE
        Y[t] = y
    return Y, macs, byt, cmps


def run_exact(X, W4):
    """Exact delta on int4 weights: every change applied, no cap, no refresh. Error is 0 by construction."""
    n = X.shape[1]
    Y = np.zeros((C.T, B.M), dtype=np.int64)
    macs, byt, cmps = np.zeros(C.T), np.zeros(C.T), np.zeros(C.T)
    xref = X[0].copy()
    y = W4 @ xref
    Y[0] = y
    macs[0], byt[0] = C.init_cost(n)
    for t in range(1, C.T):
        d = X[t] - xref
        idx = np.flatnonzero(d != 0)
        cmps[t] = n
        byt[t] = n * B.B_IN + n * B.B_STATE + B.M * B.B_OUT
        if len(idx):
            y = y + W4[:, idx] @ d[idx]
            xref[idx] = X[t][idx]
            macs[t] = B.M * len(idx)
            byt[t] += len(idx) * B.M * C.BW4 + B.M * B.B_OUT + len(idx) * B.B_STATE
        Y[t] = y
    return Y, macs, byt, cmps


OPERATORS = [("X_exact_uncapped", None, None)] + [("%s_cap_%s" % (rule, cap), cap, rule) for cap in CAPS for rule in ("M", "A")]


def evaluate(kind, seed, D, S):
    X, ev = C.make_stream(kind, seed)
    n = X.shape[1]
    W4 = B.int4(C.weights(kind))
    Y0, m0, b0, _, _ = C.run_dense4(X, W4)
    det0, fa0 = B.score(B.residual(Y0), ev, D)
    rows = {}
    for name, cap, rule in OPERATORS:
        Y, macs, byt, cmps = run_exact(X, W4) if cap is None else run_capped(X, W4, CAPS[cap](n), rule)
        err = np.max(np.abs(Y - Y0), axis=1) / S
        det, fa = B.score(B.residual(Y), ev, D)
        rows[name] = dict(
            err_mean=float(err.mean()), err_p99=float(np.percentile(err, 99)),
            macs_rel0=macs.sum() / m0.sum(), bytes_rel0=byt.sum() / b0.sum(),
            worst_macs_frac=macs[1:].max() / (B.M * n), worst_bytes_rel0=byt[1:].max() / b0.max(),
            recall_drop=100.0 * (np.mean(det0) - np.mean(det)), false_alarm_per_1000=1000.0 * fa / C.T, fa_ref=1000.0 * fa0 / C.T,
            select_cmp_per_step=0.0 if cap is None else n * math.ceil(math.log2(CAPS[cap](n) + 1)))
    return rows


def summarise(kind):
    D, S = C.calibrate(kind), E.scale(kind)
    per_seed = [evaluate(kind, s, D, S) for s in B.TEST_SEEDS]
    out = []
    for name, cap, _rule in OPERATORS:
        row = {"stream": kind, "operator": name, "scale_S": round(S, 1), "detector_threshold": round(D, 1)}
        for key in per_seed[0][name]:
            v = np.array([p[name][key] for p in per_seed], dtype=float)
            row[key] = round(float(v.mean()), 4)
            row[key + "_max"] = round(float(v.max()), 4)
        err_ok = row["err_mean"] <= E.MEAN_BOUND and row["err_p99"] <= E.P99_BOUND
        recall_ok = row["recall_drop"] <= C.RECALL_TOL and row["false_alarm_per_1000"] <= row["fa_ref"] + C.FA_TOL
        gain_ok = row["macs_rel0"] <= C.GAIN and row["bytes_rel0"] <= C.GAIN
        bound_ok = row["worst_macs_frac_max"] <= C.BOUND_MACS and row["worst_bytes_rel0_max"] <= 1.0
        row.update(meets_error_bound="yes" if err_ok else "no", recall_rule="yes" if recall_ok else "no",
                   gain_rule="yes" if gain_ok else "no", worst_step_bound="yes" if bound_ok else "no",
                   wins="yes" if (err_ok and recall_ok and gain_ok and bound_ok) else "no")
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
        print("i0005: saved table %s the regenerated one" % ("matches" if same else "DIFFERS from"))
        return 0 if same else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    B.write(rows, OUT)
    print("wrote", OUT, "(%d rows)" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
