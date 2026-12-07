#!/usr/bin/env python3
"""I-0029 / Q-0004 (L1, the part answerable by counting): MAC slots and bytes per second of recording for seven execution models on
the real touch, DIGIT and audio streams, with bootstrap intervals over windows and the non-dominated set per stream.

    python analysis/i0029_families.py --speech DIR --hoi DIR --cache DIR   write analysis/results/i0029_summary.csv
    python analysis/i0029_families.py --selftest

Every parameter was fixed by the prediction written in iterations/I-0029.md before this file existed. Counted work only: no energy,
no speed, no calibration.
"""
import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0007_speech_commands as A  # noqa: E402
import i0010_hoi_touch as T  # noqa: E402
import i0011_hoi_digit as V  # noqa: E402
import i0025_widths as W  # noqa: E402

B, C, M = A.B, A.C, A.M
OUT = os.path.join(HERE, "results", "i0029_summary.csv")
RATE = {"touch": 100.0, "digit": 20.0, "audio": 98.0}
LANES, BOOT, SEED, N_AUDIO = 16, 1000, 0, 300
MODELS = ["D1_scalar_dense", "D2_simd16_dense", "D3_stationary_dense", "X1_scalar_exact_delta", "R1_scalar_thr2_delta",
          "X3_stationary_exact_delta", "R3_stationary_thr2_delta"]


def per_window(q, n):
    """Returns {model: (mac_slots_total, bytes_total)} for one window of steps q (steps, n), and the number of steps."""
    W4 = B.int4(B.weights(n))
    steps = len(q)
    dense_macs = float(M * n)
    dense_bytes = float(n * B.B_IN + M * n * C.BW4 + M * B.B_OUT)
    res = {"D1_scalar_dense": (steps * dense_macs, steps * dense_bytes),
           "D2_simd16_dense": (steps * M * math.ceil(n / LANES) * LANES, steps * dense_bytes),
           "D3_stationary_dense": (steps * dense_macs, steps * (n * B.B_IN + M * B.B_OUT))}
    for tag, (thr, cap, refresh) in (("X", (1, None, False)), ("R", (2, None, True))):
        _, macs, byt = A.run_clip(q, W4, thr, cap, refresh)
        res["%s1_scalar_%s" % (tag, "exact_delta" if tag == "X" else "thr2_delta")] = (float(macs.sum()), float(byt.sum()))
        res["%s3_stationary_%s" % (tag, "exact_delta" if tag == "X" else "thr2_delta")] = (float(macs.sum()), float(byt.sum() - macs.sum() * C.BW4))
    return res, steps


def boot(vals, secs, rng):
    """vals: (windows, 2) totals; secs: (windows,) seconds. Returns mean per second and the interval of the ratio-of-sums."""
    idx = rng.integers(0, len(vals), size=(BOOT, len(vals)))
    r = vals[idx].sum(1) / secs[idx].sum(1)[:, None]
    pt = vals.sum(0) / secs.sum()
    return pt, np.percentile(r, 2.5, axis=0), np.percentile(r, 97.5, axis=0)


def frontier(points):
    """points: {name: (macs, bytes)}; returns the set of non-dominated names."""
    return {a for a, (ma, ba) in points.items()
            if not any((mb <= ma and bb <= ba) and (mb < ma or bb < ba) for b, (mb, bb) in points.items() if b != a)}


def streams(speech, hoi, cache):
    _, touch, _ = T.windows(hoi)
    _, digit, _ = V.windows(hoi)
    _, _, _, Qte, _ = W.audio_feats(speech, cache)
    return {"touch": ([w["q"] for w in touch], 6), "digit": ([w["q"] for w in digit], V.N), "audio": ([q for q in Qte[:N_AUDIO]], 64)}


def compute(task, windows, n):
    rng = np.random.default_rng(SEED)
    cols = {m: [] for m in MODELS}
    secs = []
    for q in windows:
        res, steps = per_window(np.asarray(q).astype(np.int64), n)
        secs.append(steps / RATE[task])
        for m in MODELS:
            cols[m].append(res[m])
    secs = np.array(secs)
    rows, pts = [], {}
    for m in MODELS:
        pt, lo, hi = boot(np.array(cols[m]), secs, rng)
        pts[m] = (pt[0], pt[1])
        rows.append(dict(task=task, model=m, n_windows=len(windows), mac_slots_per_s=pt[0], mac_lo=lo[0], mac_hi=hi[0],
                         bytes_per_s=pt[1], bytes_lo=lo[1], bytes_hi=hi[1]))
    front = frontier(pts)
    for r in rows:
        r["on_frontier"] = int(r["model"] in front)
    return rows


def main(speech, hoi, cache):
    rows = []
    for task, (wins, n) in streams(speech, hoi, cache).items():
        rows += compute(task, wins, n)
        print(task, [(r["model"], round(r["mac_slots_per_s"]), round(r["bytes_per_s"]), r["on_frontier"]) for r in rows[-len(MODELS):]], flush=True)
    cols = ["task", "model", "n_windows", "mac_slots_per_s", "mac_lo", "mac_hi", "bytes_per_s", "bytes_lo", "bytes_hi", "on_frontier"]
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()})
    print("DONE")


def selftest():
    rng = np.random.default_rng(0)
    q = rng.integers(0, 255, size=(30, 6)).astype(np.int64)
    res, steps = per_window(q, 6)
    assert steps == 30 and res["D2_simd16_dense"][0] == 30 * M * 16 and res["D1_scalar_dense"][0] == 30 * M * 6
    assert res["D3_stationary_dense"][1] < res["D1_scalar_dense"][1]
    assert frontier({"a": (1, 5), "b": (2, 4), "c": (3, 6)}) == {"a", "b"}
    print("selftest ok")


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif arg("--speech") and arg("--hoi"):
        main(arg("--speech"), arg("--hoi"), arg("--cache"))
    else:
        print(__doc__)
