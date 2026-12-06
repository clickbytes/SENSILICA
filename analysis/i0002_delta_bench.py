#!/usr/bin/env python3
"""I-0002 / Q-0002: dense versus exact delta versus thresholded delta, counted not timed (level L1, D-0004).

    python analysis/i0002_delta_bench.py            write analysis/results/i0002_summary.csv
    python analysis/i0002_delta_bench.py --check    regenerate and compare with the saved file

All parameters are fixed here, before the first run, and are not tuned after a result. Counted MACs and bytes are not
energy or speed. Dependencies: numpy.
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "i0002_summary.csv")

T = 4000                      # steps per stream
M = 32                        # outputs of the operator y = W x
N_IN = {"audio": 64, "vision": 256, "touch": 32}
SIGMA = 0.4                   # sensor noise, in least-significant bits
DEV_SEED = 1                  # calibrates the detector threshold only
TEST_SEEDS = [101, 102, 103, 104, 105]
WEIGHT_SEED = 7
REFRESH = 64                  # full recompute every REFRESH steps for thresholded delta
THRESHOLDS = [1, 2, 3, 4, 6, 8, 12, 16]   # 1 is exact delta (no refresh): any integer change
NOISE_SWEEP = [0.0, 0.1, 0.2, 0.4, 0.8]
AMPLITUDES = [10, 20, 40, 80]  # event amplitude per touched input, cycled
N_EVENTS = 15
B_IN, B_STATE, B_OUT, B_W = 2, 2, 4, 1.0   # bytes: input, stored reference, accumulator, weight (int8)
EMA_SHIFT = 16.0              # detector baseline: exponential average, alpha = 1/16
D_MARGIN = 1.25               # detector threshold = D_MARGIN * largest non-event residual on the dev seed


def make_stream(kind, seed, sigma):
    """Returns integer frames X (T, n) and the labelled events [(first_step, last_step)]."""
    rng = np.random.default_rng(seed)
    n = N_IN[kind]
    starts = [100 + k * (T - 200) // N_EVENTS + int(rng.integers(-20, 20)) for k in range(N_EVENTS)]
    amps = [AMPLITUDES[k % len(AMPLITUDES)] for k in range(N_EVENTS)]
    clean = np.zeros((T, n))
    t = np.arange(T)
    events = []
    if kind == "audio":
        clean += rng.integers(200, 800, size=n)
        clean[:, :8] += (0.01 * t)[:, None]                       # slow spectral drift
        for s, a in zip(starts, amps):
            bands = rng.choice(n, 4, replace=False)
            clean[s:s + 2, bands] += a
            events.append((s, s + 2))
    elif kind == "vision":
        clean += rng.integers(100, 900, size=n)
        clean += (t // 200)[:, None]                              # global illumination step: every pixel changes
        for step in range(T):                                     # a 3x3 object that moves one pixel every 4 steps
            col = (step // 4) % 14
            for r in (7, 8, 9):
                clean[step, r * 16 + col:r * 16 + col + 3] += 30
        for s, a in zip(starts, amps):
            px = rng.choice(n, 10, replace=False)
            clean[s:s + 1, px] += a
            events.append((s, s + 1))
    else:
        clean += rng.integers(50, 150, size=n)
        clean[:, 3] += 0.02 * t                                   # slow ramp
        clean[:, 10:14] += 3 * np.sin(2 * np.pi * t / 20)[:, None]  # vibration
        for s, a in zip(starts, amps):
            ch = rng.choice(n, 2, replace=False)
            clean[s:s + 3, ch] += a
            events.append((s, s + 3))
    X = np.rint(clean + rng.normal(0.0, sigma, clean.shape)).astype(np.int64)
    return X, events


def weights(n, bits8=True):
    W = np.random.default_rng(WEIGHT_SEED).integers(-64, 64, size=(M, n)).astype(np.int64)
    return W


def int4(W):
    return np.clip(np.rint(W / 8.0), -8, 7).astype(np.int64) * 8


def run_dense(X, W, weight_bytes=B_W):
    n = X.shape[1]
    Y = X @ W.T
    macs = np.full(T, float(M * n))
    byt = np.full(T, n * B_IN + M * n * weight_bytes + M * B_OUT)
    return Y, macs, byt, np.zeros(T)


def run_delta(X, W, thr, refresh):
    """Integer delta update against the last accepted input. thr=1 and refresh=0 is exact."""
    n = X.shape[1]
    Y = np.zeros((T, M), dtype=np.int64)
    macs, byt, cmps = np.zeros(T), np.zeros(T), np.zeros(T)
    xref = X[0].copy()
    y = W @ xref
    Y[0] = y
    macs[0], byt[0] = M * n, n * B_IN + M * n * B_W + M * B_OUT
    for t in range(1, T):
        if refresh and t % refresh == 0:
            y = W @ X[t]
            xref = X[t].copy()
            macs[t], byt[t] = M * n, n * B_IN + M * n * B_W + M * B_OUT
        else:
            d = X[t] - xref
            mask = np.abs(d) >= thr
            k = int(mask.sum())
            cmps[t] = n
            byt[t] = n * B_IN + n * B_STATE + M * B_OUT      # read frame, reference, accumulator
            if k:
                y = y + W[:, mask] @ d[mask]
                xref[mask] = X[t][mask]
                macs[t] = M * k
                byt[t] += k * M * B_W + M * B_OUT + k * B_STATE
        Y[t] = y
    return Y, macs, byt, cmps


def residual(Y):
    """Distance of each output from its slow baseline; the same detector for every operator."""
    base = Y[0].astype(float)
    out = np.zeros(len(Y))
    for t in range(len(Y)):
        out[t] = np.max(np.abs(Y[t] - base))
        base += (Y[t] - base) / EMA_SHIFT
    return out


def in_event(events, length):
    m = np.zeros(length, dtype=bool)
    for a, b in events:
        m[a:b + 2] = True        # the response may lag by one step
    return m


def calibrate(kind):
    X, ev = make_stream(kind, DEV_SEED, SIGMA)
    r = residual(run_dense(X, weights(N_IN[kind]))[0])
    quiet = r[~in_event(ev, T)][20:]
    return D_MARGIN * float(quiet.max())


def score(res, events, D):
    flag = res > D
    detected = [bool(flag[a:b + 2].any()) for a, b in events]
    outside = flag & ~in_event(events, T)
    return detected, int(outside.sum())


def evaluate(kind, seed, sigma, D):
    X, ev = make_stream(kind, seed, sigma)
    W = weights(N_IN[kind])
    Yd, md, bd, _ = run_dense(X, W)
    det_d, fa_d = score(residual(Yd), ev, D)
    rows = {}

    def record(name, Y, macs, byt, cmps):
        det, fa = score(residual(Y), ev, D)
        rows[name] = dict(
            macs=macs.sum() / md.sum(), bytes=byt.sum() / bd.sum(),
            worst_macs=macs.max() / md.max(), worst_bytes=byt.max() / bd.max(),
            cmp_per_step=cmps.sum() / T,
            recall=100.0 * np.mean(det), recall_drop=100.0 * (np.mean(det_d) - np.mean(det)),
            missed_vs_dense=sum(1 for a, b in zip(det_d, det) if a and not b),
            false_alarm_per_1000=1000.0 * fa / T, max_err=float(np.max(np.abs(Y - Yd))),
            bit_exact=bool(np.array_equal(Y, Yd)))

    record("dense", Yd, md, bd, np.zeros(T))
    Y4, m4, b4, c4 = run_dense(X, int4(W), 0.5)
    record("dense_int4", Y4, m4, b4, c4)
    for thr in THRESHOLDS:
        name = "exact_delta" if thr == 1 else "thr_delta_%d" % thr
        record(name, *run_delta(X, W, thr, 0 if thr == 1 else REFRESH))
    return rows


def summarise(kind, sigma, label):
    D = calibrate(kind)
    per_seed = [evaluate(kind, s, sigma, D) for s in TEST_SEEDS]
    out = []
    for name in per_seed[0]:
        row = {"stream": kind, "sigma": label, "operator": name, "detector_threshold": round(D, 1)}
        for key in per_seed[0][name]:
            vals = np.array([p[name][key] for p in per_seed], dtype=float)
            row[key] = round(float(vals.mean()), 4)
            row[key + "_min"] = round(float(vals.min()), 4)
            row[key + "_max"] = round(float(vals.max()), 4)
        out.append(row)
    return out


def build_rows():
    rows = []
    for kind in N_IN:
        rows += summarise(kind, SIGMA, "%.1f" % SIGMA)
    for kind in N_IN:                      # exact delta against noise, the change density sweep
        for sg in NOISE_SWEEP:
            if sg == SIGMA:
                continue
            rows += [r for r in summarise(kind, sg, "%.1f" % sg) if r["operator"] in ("dense", "exact_delta")]
    return rows


def write(rows, path):
    fields = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(argv):
    rows = build_rows()
    if argv == ["--check"]:
        tmp = OUT + ".new"
        write(rows, tmp)
        same = open(tmp, "rb").read() == open(OUT, "rb").read()
        os.remove(tmp)
        print("i0002: saved table %s the regenerated one" % ("matches" if same else "DIFFERS from"))
        return 0 if same else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write(rows, OUT)
    print("wrote", OUT, "(%d rows)" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
