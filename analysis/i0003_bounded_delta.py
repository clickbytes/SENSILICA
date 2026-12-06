#!/usr/bin/env python3
"""I-0003 / Q-0012: int4 weights with thresholded delta, with and without a bounded worst-case step, against dense int4.

    python analysis/i0003_bounded_delta.py            write analysis/results/i0003_summary.csv
    python analysis/i0003_bounded_delta.py --check    regenerate and compare with the saved file

Level L1 (D-0004): counted MACs and bytes on synthetic streams; no energy, no speed. Every parameter is fixed by the
prediction written in iterations/I-0003.md before this file existed. Reuses the streams, weights, detector and byte model
of analysis/i0002_delta_bench.py. Dependencies: numpy.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0002_delta_bench as B  # noqa: E402

OUT = os.path.join(HERE, "results", "i0003_summary.csv")
T, M = B.T, B.M
STREAMS = ["audio", "vision", "touch", "burst"]
N_IN = dict(B.N_IN, burst=64)
THR = 2
REFRESH = 64
BW4 = 0.5                      # bytes per int4 weight
K_PRIMARY = {"audio": 8, "vision": 32, "touch": 4, "burst": 8}          # n/8
K_SENS = {"n16": {"audio": 4, "vision": 16, "touch": 2, "burst": 4},
          "n4": {"audio": 16, "vision": 64, "touch": 8, "burst": 16}}
BOUND_MACS = 0.25              # worst step, fraction of the dense MACs of one step
RECALL_TOL, FA_TOL, GAIN = 2.0, 1.0, 0.9


def make_stream(kind, seed, sigma=B.SIGMA):
    if kind != "burst":
        return B.make_stream(kind, seed, sigma)
    rng = np.random.default_rng(seed)
    n = N_IN["burst"]
    t = np.arange(T)
    base = rng.integers(200, 800, size=n)
    period = rng.integers(8, 25, size=n)
    phase = rng.uniform(0.0, 2 * np.pi, size=n)
    clean = base + 8 * np.sin(2 * np.pi * t[:, None] / period + phase)
    starts = [100 + k * (T - 200) // B.N_EVENTS + int(rng.integers(-20, 20)) for k in range(B.N_EVENTS)]
    events = []
    for k, s in enumerate(starts):
        bands = rng.choice(n, 4, replace=False)
        clean[s:s + 2, bands] += B.AMPLITUDES[k % len(B.AMPLITUDES)]
        events.append((s, s + 2))
    X = np.rint(clean + rng.normal(0.0, sigma, clean.shape)).astype(np.int64)
    return X, events


def weights(kind):
    return B.weights(N_IN[kind])


def calibrate(kind):
    X, ev = make_stream(kind, B.DEV_SEED)
    r = B.residual(X @ weights(kind).T)
    return B.D_MARGIN * float(r[~B.in_event(ev, T)][20:].max())


def run_dense4(X, W4):
    n = X.shape[1]
    return (X @ W4.T, np.full(T, float(M * n)), np.full(T, n * B.B_IN + M * n * BW4 + M * B.B_OUT), np.zeros(T), np.zeros(T))


def init_cost(n):
    return M * n, n * B.B_IN + M * n * BW4 + M * B.B_OUT


def run_r1(X, W4):
    """int4 weights, threshold delta, full recompute every REFRESH steps (uncapped)."""
    n = X.shape[1]
    Y = np.zeros((T, M), dtype=np.int64)
    macs, byt, cmps, pend = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(T)
    xref = X[0].copy()
    y = W4 @ xref
    Y[0] = y
    macs[0], byt[0] = init_cost(n)
    for t in range(1, T):
        if t % REFRESH == 0:
            y = W4 @ X[t]
            xref = X[t].copy()
            macs[t], byt[t] = init_cost(n)
        else:
            d = X[t] - xref
            mask = np.abs(d) >= THR
            k = int(mask.sum())
            cmps[t] = n
            byt[t] = n * B.B_IN + n * B.B_STATE + M * B.B_OUT
            if k:
                y = y + W4[:, mask] @ d[mask]
                xref[mask] = X[t][mask]
                macs[t] = M * k
                byt[t] += k * M * BW4 + M * B.B_OUT + k * B.B_STATE
        Y[t] = y
    return Y, macs, byt, cmps, pend


def run_r2(X, W4, K):
    """int4 weights, threshold delta capped at K updates per step, no full recompute: a rotating block of
    ceil(n/REFRESH) columns is forced each step, then the largest pending changes fill the cap."""
    n = X.shape[1]
    blk = math.ceil(n / REFRESH)
    Y = np.zeros((T, M), dtype=np.int64)
    macs, byt, cmps, pend = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(T)
    xref = X[0].copy()
    y = W4 @ xref
    Y[0] = y
    macs[0], byt[0] = init_cost(n)
    for t in range(1, T):
        d = X[t] - xref
        r = t % REFRESH
        forced = [j for j in range(r * blk, min(n, (r + 1) * blk)) if d[j] != 0]
        over = np.flatnonzero(np.abs(d) >= THR)
        fset = set(forced)
        cand = [j for j in over[np.argsort(-np.abs(d[over]), kind="stable")] if j not in fset]
        chosen = forced + cand[:max(0, K - len(forced))]
        pend[t] = len(cand) - max(0, K - len(forced)) if len(cand) > max(0, K - len(forced)) else 0
        cmps[t] = n
        byt[t] = n * B.B_IN + n * B.B_STATE + M * B.B_OUT
        if chosen:
            idx = np.array(chosen)
            y = y + W4[:, idx] @ d[idx]
            xref[idx] = X[t][idx]
            macs[t] = M * len(chosen)
            byt[t] += len(chosen) * M * BW4 + M * B.B_OUT + len(chosen) * B.B_STATE
        Y[t] = y
    return Y, macs, byt, cmps, pend


def evaluate(kind, seed, D):
    X, ev = make_stream(kind, seed)
    n = X.shape[1]
    W = weights(kind)
    W4 = B.int4(W)
    dense8_macs, dense8_bytes = M * n, n * B.B_IN + M * n * B.B_W + M * B.B_OUT
    Y0, m0, b0, c0, _ = run_dense4(X, W4)
    det0, fa0 = B.score(B.residual(Y0), ev, D)
    rows = {}

    def record(name, Y, macs, byt, cmps, pend):
        det, fa = B.score(B.residual(Y), ev, D)
        miss = [a and not b for a, b in zip(det0, det)]
        deferred = sum(1 for (a, b), m_ in zip(ev, miss) if m_ and pend[a:b + 2].any())
        rows[name] = dict(
            macs_rel0=macs.sum() / m0.sum(), bytes_rel0=byt.sum() / b0.sum(),
            macs_rel8=macs.sum() / (dense8_macs * T), bytes_rel8=byt.sum() / (dense8_bytes * T),
            worst_macs_frac=macs[1:].max() / dense8_macs, worst_bytes_rel0=byt[1:].max() / b0.max(),
            accepted_frac=float(np.mean(macs[1:] / (M * n))),
            recall=100.0 * np.mean(det), recall_drop=100.0 * (np.mean(det0) - np.mean(det)),
            false_alarm_per_1000=1000.0 * fa / T, missed_vs_r0=sum(miss), missed_deferred=deferred,
            max_err=float(np.max(np.abs(Y - Y0))), cmp_per_step=cmps.sum() / T)

    record("R0_dense_int4", Y0, m0, b0, c0, np.zeros(T))
    record("R1_int4_delta", *run_r1(X, W4))
    record("R2_int4_delta_capped", *run_r2(X, W4, K_PRIMARY[kind]))
    for tag, ks in K_SENS.items():
        record("R2_cap_" + tag, *run_r2(X, W4, ks[kind]))
    return rows


def summarise(kind):
    D = calibrate(kind)
    per_seed = [evaluate(kind, s, D) for s in B.TEST_SEEDS]
    out = []
    ref_fa = np.mean([p["R0_dense_int4"]["false_alarm_per_1000"] for p in per_seed])
    for name in per_seed[0]:
        row = {"stream": kind, "operator": name, "detector_threshold": round(D, 1)}
        for key in per_seed[0][name]:
            v = np.array([p[name][key] for p in per_seed], dtype=float)
            row[key] = round(float(v.mean()), 4)
            row[key + "_min"] = round(float(v.min()), 4)
            row[key + "_max"] = round(float(v.max()), 4)
        eligible = row["recall_drop"] <= RECALL_TOL and row["false_alarm_per_1000"] <= ref_fa + FA_TOL
        capped = name.startswith("R2")
        bound = (row["worst_macs_frac_max"] <= BOUND_MACS and row["worst_bytes_rel0_max"] <= 1.0) if capped else None
        beats = (name != "R0_dense_int4" and eligible and row["macs_rel0"] <= GAIN and row["bytes_rel0"] <= GAIN
                 and (bound if capped else True))
        row.update(eligible="yes" if eligible else "no", under_bound="" if bound is None else ("yes" if bound else "no"),
                   beats_r0="yes" if beats else "no")
        out.append(row)
    return out


def build_rows():
    rows = []
    for kind in STREAMS:
        rows += summarise(kind)
    return rows


def main(argv):
    rows = build_rows()
    if argv == ["--check"]:
        tmp = OUT + ".new"
        B.write(rows, tmp)
        same = open(tmp, "rb").read() == open(OUT, "rb").read()
        os.remove(tmp)
        print("i0003: saved table %s the regenerated one" % ("matches" if same else "DIFFERS from"))
        return 0 if same else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    B.write(rows, OUT)
    print("wrote", OUT, "(%d rows)" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
