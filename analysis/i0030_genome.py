#!/usr/bin/env python3
"""I-0030 / T-0003 (L1): a bounded architecture genome, a resource bound, and a reproducible Pareto search over the counted cost of I-0029.

    python analysis/i0030_genome.py --speech DIR --hoi DIR --cache DIR   write results/i0030_base.csv (per-stream delta totals) and results/i0030_summary.csv
    python analysis/i0030_genome.py --from-base                          rebuild results/i0030_summary.csv from results/i0030_base.csv (no data needed)
    python analysis/i0030_genome.py --selftest

Every parameter was fixed by the prediction written in iterations/I-0030.md before this file existed. Counted work only.
"""
import csv
import itertools
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BASE = os.path.join(HERE, "results", "i0030_base.csv")
OUT = os.path.join(HERE, "results", "i0030_summary.csv")
M, B_IN, B_OUT = 32, 2.0, 4.0     # outputs, input bytes, accumulator bytes: the constants of I-0002 used by I-0029 (B_IN=2 found by the P1 check)
RATE = {"touch": 100.0, "digit": 20.0, "audio": 98.0}
NIN = {"touch": 6, "digit": 256, "audio": 64}
SPACE = {"operator": ("dense", "exact_delta", "thr2_delta"), "lanes": (1, 4, 16), "width": (2, 4, 8), "resident": (False, True)}
BUDGET = 4096
SEED_RANDOM, N_RANDOM = 0, 20


def validate(g):
    for k, vals in SPACE.items():
        if k not in g or g[k] not in vals:
            raise ValueError("genome field %s=%r not in %r" % (k, g.get(k), vals))
    if set(g) != set(SPACE):
        raise ValueError("unknown genome fields: %s" % sorted(set(g) - set(SPACE)))
    return g


def designs():
    return [dict(zip(SPACE, v)) for v in itertools.product(*SPACE.values())]


def resident_bytes(task, g):
    return NIN[task] * M * g["width"] / 8.0


def feasible(task, g):
    return (not g["resident"]) or resident_bytes(task, g) <= BUDGET


def cost(task, g, base):
    """(MAC slots per second, bytes per second). base[task][operator] = (macs_total, nonweight_bytes_total, seconds)."""
    validate(g)
    n, w = NIN[task], g["width"] / 8.0
    if g["operator"] == "dense":
        steps_per_s = RATE[task]
        slots = steps_per_s * M * math.ceil(n / g["lanes"]) * g["lanes"]
        byt = steps_per_s * (n * B_IN + M * B_OUT + (0 if g["resident"] else M * n * w))
        return slots, byt
    macs, nonw, secs = base[task][g["operator"]]
    return macs / secs, (nonw + (0 if g["resident"] else macs * w)) / secs


def pareto(points):
    """points: list of (key, (a, b)); non-dominated keys in input order."""
    return [k for k, (ma, ba) in points
            if not any(mb <= ma and bb <= ba and (mb < ma or bb < ba) for k2, (mb, bb) in points if k2 != k)]


def key(g):
    return "%s/L%d/W%d/%s" % (g["operator"], g["lanes"], g["width"], "res" if g["resident"] else "str")


def exhaustive(task, base):
    pts = [(key(g), cost(task, g, base)) for g in designs() if feasible(task, g)]
    return pts, set(pareto(pts))


def random_search(task, base, seed, n=N_RANDOM):
    pool = [g for g in designs() if feasible(task, g)]
    pick = random.Random(seed).sample(pool, n)
    pts = [(key(g), cost(task, g, base)) for g in pick]
    return pts, set(pareto(pts))


def load_base(path=BASE):
    base = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            base.setdefault(r["task"], {})[r["operator"]] = (float(r["macs_total"]), float(r["nonweight_bytes_total"]), float(r["seconds"]))
    return base


def make_base(speech, hoi, cache):
    import i0029_families as F
    import i0007_speech_commands as A
    C = A.C
    rows = []
    for task, (wins, n) in F.streams(speech, hoi, cache).items():
        W4 = F.B.int4(F.B.weights(n))
        acc = {"exact_delta": [0.0, 0.0], "thr2_delta": [0.0, 0.0]}
        secs = 0.0
        for q in wins:
            q = np.asarray(q).astype(np.int64)
            secs += len(q) / RATE[task]
            for name, (thr, cap, refresh) in (("exact_delta", (1, None, False)), ("thr2_delta", (2, None, True))):
                _, macs, byt = A.run_clip(q, W4, thr, cap, refresh)
                acc[name][0] += float(macs.sum())
                acc[name][1] += float(byt.sum() - macs.sum() * C.BW4)
        for name, (m, nw) in acc.items():
            rows.append(dict(task=task, operator=name, macs_total=m, nonweight_bytes_total=nw, seconds=secs))
    with open(BASE, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["task", "operator", "macs_total", "nonweight_bytes_total", "seconds"], lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (repr(v) if isinstance(v, float) else v) for k, v in r.items()})


def summarise(base):
    rows = []
    for task in RATE:
        pts, front = exhaustive(task, base)
        r0, r1, r1b = random_search(task, base, 0)[1], random_search(task, base, 0)[1], random_search(task, base, 1)[1]
        costs = dict(pts)
        fcost = {costs[k] for k in front}
        rc = {c for k, c in random_search(task, base, 0)[0] if k in r0}
        rows.append(dict(task=task, feasible_designs=len(pts), frontier_size=len(front), frontier_has_width2=int(any("/W2/" in k for k in front)),
                         random0_equals_rerun=int(r0 == r1), random1_differs=int(r0 != r1b),
                         random_points_all_covered=int(all(any(fa <= c[0] and fb <= c[1] for fa, fb in fcost) for c in rc)),
                         random_recovers_frontier=int(fcost <= {c for _, c in random_search(task, base, 0)[0]}),
                         resident_w4_feasible=int(feasible(task, dict(operator="dense", lanes=1, width=4, resident=True))),
                         resident_w8_feasible=int(feasible(task, dict(operator="dense", lanes=1, width=8, resident=True))),
                         frontier=" ".join(sorted(front))))
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
    return rows


def selftest():
    base = {t: {"exact_delta": (50.0, 10.0, 1.0), "thr2_delta": (20.0, 10.0, 1.0)} for t in RATE}
    assert len(designs()) == 54
    try:
        validate(dict(operator="x", lanes=1, width=4, resident=True))
        raise SystemExit("validate accepted a bad genome")
    except ValueError:
        pass
    assert pareto([("a", (1, 5)), ("b", (2, 4)), ("c", (3, 6))]) == ["a", "b"]
    assert random_search("touch", base, 0)[1] == random_search("touch", base, 0)[1]
    assert not feasible("digit", dict(operator="dense", lanes=1, width=8, resident=True))
    print("selftest ok")


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--from-base" in sys.argv:
        summarise(load_base())
    elif arg("--speech") and arg("--hoi"):
        make_base(arg("--speech"), arg("--hoi"), arg("--cache"))
        summarise(load_base())
    else:
        print(__doc__)
