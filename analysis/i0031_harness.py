#!/usr/bin/env python3
"""I-0031 / T-0002: deterministic synthetic streams with a SHA-256 manifest and a single-thread CPU baseline (numpy) of dense against
exact delta. Measured wall time of one CPU and one library; no claim about the programme's hardware.

    OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python analysis/i0031_harness.py [--selftest]

Every parameter was fixed by the prediction written in iterations/I-0031.md before this file existed.
"""
import csv
import hashlib
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0007_speech_commands as A  # noqa: E402

B = A.B
OUT = os.path.join(HERE, "results", "i0031_summary.csv")
MANIFEST = os.path.join(HERE, "results", "i0031_manifest.csv")
NS, ACTS, STEPS, M, REPEATS = (6, 64, 256, 1024), (0.01, 0.1, 0.5, 1.0), 2000, 32, 5


def stream(n, a, seed, steps=STEPS):
    rng = np.random.default_rng([seed, n, int(round(a * 1000))])
    x = np.zeros((steps, n), dtype=np.int64)
    cur = np.zeros(n, dtype=np.int64)
    k = max(1, int(round(a * n)))
    for t in range(steps):
        idx = rng.choice(n, size=k, replace=False)
        cur = cur.copy()
        cur[idx] += rng.integers(-8, 9, size=k)
        x[t] = cur
    return x


def sha(x):
    return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()


def run_dense(W, x):
    out = np.empty((len(x), W.shape[0]), dtype=np.int64)
    for t in range(len(x)):
        out[t] = W @ x[t]
    return out


def run_delta(W, x):
    out = np.empty((len(x), W.shape[0]), dtype=np.int64)
    prev = np.zeros(W.shape[1], dtype=np.int64)
    y = np.zeros(W.shape[0], dtype=np.int64)
    for t in range(len(x)):
        idx = np.flatnonzero(x[t] != prev)
        if len(idx):
            y = y + W[:, idx] @ (x[t][idx] - prev[idx])
        prev = x[t]
        out[t] = y
    return out


def timeit(fn, W, x):
    fn(W, x)
    ts = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        fn(W, x)
        ts.append((time.perf_counter() - t0) / len(x) * 1e6)
    return float(np.median(ts)), float(min(ts)), float(max(ts))


def main():
    rows, man = [], []
    for n in NS:
        W = B.int4(B.weights(n)).astype(np.int64)
        for a in ACTS:
            x = stream(n, a, 0)
            man.append(dict(n=n, activity=a, steps=STEPS, seed=0, sha256=sha(x), sha256_again=sha(stream(n, a, 0)), sha256_seed1=sha(stream(n, a, 1))))
            yd, ye = run_dense(W, x), run_delta(W, x)
            md, lo_d, hi_d = timeit(run_dense, W, x)
            me, lo_e, hi_e = timeit(run_delta, W, x)
            changed = float(np.mean(np.count_nonzero(np.diff(x, axis=0, prepend=0), axis=1)))
            rows.append(dict(n=n, activity=a, bit_exact=int(np.array_equal(yd, ye)), delta_mac_frac=changed / n,
                             dense_us=md, dense_lo=lo_d, dense_hi=hi_d, delta_us=me, delta_lo=lo_e, delta_hi=hi_e, delta_over_dense=me / md))
            print(rows[-1], flush=True)
    for path, rs in ((OUT, rows), (MANIFEST, man)):
        with open(path, "w", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rs[0]), lineterminator="\n")
            wr.writeheader()
            for r in rs:
                wr.writerow({k: (("%.6g" % v) if isinstance(v, float) else v) for k, v in r.items()})


def selftest():
    x = stream(6, 0.5, 0, 50)
    assert sha(x) == sha(stream(6, 0.5, 0, 50)) and sha(x) != sha(stream(6, 0.5, 1, 50))
    W = B.int4(B.weights(6)).astype(np.int64)
    assert np.array_equal(run_dense(W, x), run_delta(W, x))
    print("selftest ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
