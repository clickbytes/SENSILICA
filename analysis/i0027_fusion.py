#!/usr/bin/env python3
"""I-0027 / Q-0005 (L1): fusing the Hoi! gripper force and torque (100 Hz) with the left DIGIT image (20 Hz) for open versus close.

    python analysis/i0027_fusion.py --data DIR       compute and write analysis/results/i0027_summary.csv
    python analysis/i0027_fusion.py --selftest       checks that need no data

Every parameter was fixed by the prediction written in iterations/I-0027.md before this file existed.
Dependencies: numpy, pandas, Pillow, torch.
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
import i0013_cv as CV  # noqa: E402

B, C, M = A.B, A.C, A.M
OUT = os.path.join(HERE, "results", "i0027_summary.csv")
RATE = {"touch": 100.0, "digit": 20.0}
OPS = {"exact_delta": (1, None, False), "thr2_refresh64": (2, None, True)}


def train_logits(F, y):
    """The logistic regression of A.train_classifier, returning class logits."""
    import torch
    torch.manual_seed(0)
    mu, sd = F.mean(0), F.std(0) + 1e-9
    Xt = torch.tensor((F - mu) / sd, dtype=torch.float32)
    yt = torch.tensor(y)
    lin = torch.nn.Linear(F.shape[1], 2)
    opt = torch.optim.Adam(lin.parameters(), lr=0.01)
    for _ in range(300):
        opt.zero_grad()
        loss = torch.nn.functional.cross_entropy(lin(Xt), yt) + 1e-3 * (lin.weight ** 2).sum()
        loss.backward()
        opt.step()

    def logits(G):
        with torch.no_grad():
            return lin(torch.tensor((G - mu) / sd, dtype=torch.float32)).numpy()
    return logits


def softmax(z):
    e = np.exp(z - z.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)


def common(touch, digit):
    kd = {w["key"]: w for w in digit}
    pairs = [(w, kd[w["key"]]) for w in touch if w["key"] in kd]
    return [p[0] for p in pairs], [p[1] for p in pairs]


def cv_fusion(wt, wd, Wt, Wd, folds=CV.FOLDS):
    locs = sorted({w["loc"] for w in wt})
    fold = np.array([locs.index(w["loc"]) % folds for w in wt])
    y = np.array([w["label"] for w in wt])
    Ft = np.stack([T.feats(w["q"] @ Wt) for w in wt])
    Fd = np.stack([T.feats(w["q"] @ Wd) for w in wd])
    ok = {k: np.zeros(len(wt), bool) for k in ("touch", "digit", "early", "late")}
    for f in range(folds):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        if not len(te):
            continue
        lt, ld = train_logits(Ft[tr], y[tr]), train_logits(Fd[tr], y[tr])
        le = train_logits(np.hstack([Ft[tr], Fd[tr]]), y[tr])
        zt, zd = lt(Ft[te]), ld(Fd[te])
        ok["touch"][te] = zt.argmax(1) == y[te]
        ok["digit"][te] = zd.argmax(1) == y[te]
        ok["early"][te] = le(np.hstack([Ft[te], Fd[te]])).argmax(1) == y[te]
        ok["late"][te] = (softmax(zt) + softmax(zd)).argmax(1) == y[te]
    return ok


def paired(a, b):
    """mean and 95 per cent interval of (a - b) in percentage points."""
    d = a.astype(float) - b.astype(float)
    se = d.std(ddof=1) / math.sqrt(len(d))
    return 100 * d.mean(), 100 * (d.mean() - 1.96 * se), 100 * (d.mean() + 1.96 * se)


def macs_per_second(wins, W4, rate, n):
    out = {"dense": float(M * n * rate)}
    for name, (thr, cap, refresh) in OPS.items():
        tot_m, tot_s = 0.0, 0.0
        for w in wins:
            _, macs, _ = A.run_clip(w["q"], W4, thr, cap, refresh)
            tot_m += macs.sum()
            tot_s += len(w["q"]) / rate
        out[name] = tot_m / tot_s
    return out


def main(data):
    _, touch, _ = T.windows(data)
    _, digit, _ = V.windows(data)
    wt, wd = common(touch, digit)
    print("touch", len(touch), "digit", len(digit), "common", len(wt), flush=True)
    W4t, W4d = B.int4(B.weights(6)), B.int4(B.weights(V.N))
    ok = cv_fusion(wt, wd, W4t.T.astype(np.int64), W4d.T.astype(np.int64))
    rows = []
    for name in ("touch", "digit", "early", "late"):
        m, lo, hi = paired(ok[name], ok["touch"])
        rows.append(dict(kind="accuracy", pipeline=name, n_windows=len(wt), acc=float(ok[name].mean()), diff_vs_touch_pp=m, diff_lo_pp=lo, diff_hi_pp=hi))
        print(rows[-1], flush=True)
    ct, cd = macs_per_second(wt, W4t, RATE["touch"], 6), macs_per_second(wd, W4d, RATE["digit"], V.N)
    for k in ct:
        rows.append(dict(kind="macs_per_second", pipeline="touch", operator=k, value=ct[k]))
        rows.append(dict(kind="macs_per_second", pipeline="digit", operator=k, value=cd[k]))
        rows.append(dict(kind="macs_per_second", pipeline="fused", operator=k, value=ct[k] + cd[k], ratio_vs_touch=(ct[k] + cd[k]) / ct[k]))
    cols = ["kind", "pipeline", "operator", "n_windows", "acc", "diff_vs_touch_pp", "diff_lo_pp", "diff_hi_pp", "value", "ratio_vs_touch"]
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, float) else v) for k, v in r.items()})
    print("DONE")


def selftest():
    rng = np.random.default_rng(0)
    t = [dict(loc="l%d" % (i % 7), label=i % 2, key=("l%d" % (i % 7), "x", i), q=rng.integers(-50, 50, size=(30, 6)).astype(np.int64)) for i in range(40)]
    d = [dict(loc=w["loc"], label=w["label"], key=w["key"], q=rng.integers(0, 255, size=(8, V.N)).astype(np.int64)) for w in t[:35]]
    wt, wd = common(t, d)
    assert len(wt) == 35 and [a["key"] for a in wt] == [b["key"] for b in wd]
    ok = cv_fusion(wt, wd, B.int4(B.weights(6)).T.astype(np.int64), B.int4(B.weights(V.N)).T.astype(np.int64))
    assert set(ok) == {"touch", "digit", "early", "late"} and ok["early"].shape == (35,)
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
