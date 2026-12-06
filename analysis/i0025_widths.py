#!/usr/bin/env python3
"""I-0025 / Q-0008 (arithmetic part, L1): how narrow can the weights and the input be, on real audio (Speech Commands), touch and
DIGIT (Hoi!), for the dense integer operator y = W x of the earlier iterations; and how wide must the accumulator be.

    python analysis/i0025_widths.py --speech DIR --hoi DIR [--cache DIR]   write analysis/results/i0025_summary.csv
    python analysis/i0025_widths.py --selftest

Every parameter was fixed by the prediction written in iterations/I-0025.md before this file existed.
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

B = A.B
OUT = os.path.join(HERE, "results", "i0025_summary.csv")
CONFIGS = [("weights", b, 0) for b in (2, 3, 4, 5, 6, 7)] + [("input", 4, s) for s in (1, 2, 3, 4, 5)] + [("joint", 3, 2)]
TOL = {"audio": 1.0, "touch": 3.0, "digit": 3.0}


def wq(n, b):
    W = B.weights(n)
    s = 64 // (1 << (b - 1)) if b <= 7 else 1
    return (np.clip(np.rint(W / s), -(1 << (b - 1)), (1 << (b - 1)) - 1) * s).astype(np.int64)


def xdrop(Q, s):
    Q = np.asarray(Q)
    return ((Q.astype(np.int64) >> s) << s) if s else Q.astype(np.int64)


def acc_bits(m):
    return int(math.ceil(math.log2(m + 1))) + 1


def paired(ok0, ok):
    diff = ok0.astype(float) - ok.astype(float)
    se = diff.std(ddof=1) / math.sqrt(len(diff))
    return 100.0 * diff.mean(), 100.0 * (diff.mean() + 1.96 * se)


def cv_dense(wins, n, b, s, folds=CV.FOLDS):
    W = wq(n, b).T
    locs = sorted({w["loc"] for w in wins})
    fold = np.array([locs.index(w["loc"]) % folds for w in wins])
    y = np.array([w["label"] for w in wins])
    Y = [xdrop(w["q"], s) @ W for w in wins]
    F = [T.feats(v) for v in Y]
    ok = np.zeros(len(wins), bool)
    for f in range(folds):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        if not len(te):
            continue
        predict = A.train_classifier(np.stack([F[i] for i in tr]), y[tr], 2)
        ok[te] = predict(np.stack([F[i] for i in te])) == y[te]
    return ok, max(int(np.abs(v).max()) for v in Y)


def audio_feats(speech, cache):
    words, train, val, test = A.load(speech)
    lab = {w: i for i, w in enumerate(words)}
    lab_of = lambda fs: np.array([lab[f.split("/")[0]] for f in fs])  # noqa: E731
    out = {}
    for name, files in (("train", train), ("test", test)):
        p = os.path.join(cache, "audio_%s.npy" % name) if cache else None
        if p and os.path.exists(p):
            out[name] = np.load(p)
        else:
            out[name] = A.feats_of(speech, files)
            if p:
                os.makedirs(cache, exist_ok=True)
                np.save(p, out[name])
    return len(words), out["train"], lab_of(train), out["test"], lab_of(test)


def audio_cfg(ncls, Qtr, ytr, Qte, yte, b, s):
    W = wq(Qtr.shape[2], b)
    mx = 0
    def pool(Q):
        nonlocal mx
        res = []
        for i in range(0, len(Q), 1024):
            Y = xdrop(Q[i:i + 1024], s) @ W.T
            mx = max(mx, int(np.abs(Y).max()))
            res.append(A.pooled(Y))
        return np.concatenate(res)
    predict = A.train_classifier(pool(Qtr), ytr, ncls)
    return predict(pool(Qte)) == yte, mx


def row(task, sweep, b, s, ok, ok0, mx, n):
    drop, hi = paired(ok0, ok)
    return dict(task=task, sweep=sweep, weight_bits=b, input_bits_dropped=s, n=n, acc=float(ok.mean()), drop_pp=drop, drop_hi_pp=hi,
                within_tol=int(hi <= TOL[task]), max_abs_y=mx, acc_bits=acc_bits(mx))


def main(speech, hoi, cache):
    rows = []
    _, touch, _ = T.windows(hoi)
    _, tact, _ = V.windows(hoi)
    for task, wins, n in (("touch", touch, 6), ("digit", tact, V.N)):
        res = {(sw, b, s): cv_dense(wins, n, b, s) for sw, b, s in CONFIGS}
        ok0 = res[("weights", 4, 0)][0]
        for (sw, b, s), (ok, mx) in res.items():
            rows.append(row(task, sw, b, s, ok, ok0, mx, len(wins)))
            print(rows[-1], flush=True)
    ncls, Qtr, ytr, Qte, yte = audio_feats(speech, cache)
    res = {(sw, b, s): audio_cfg(ncls, Qtr, ytr, Qte, yte, b, s) for sw, b, s in CONFIGS}
    ok0 = res[("weights", 4, 0)][0]
    for (sw, b, s), (ok, mx) in res.items():
        rows.append(row("audio", sw, b, s, ok, ok0, mx, len(yte)))
        print(rows[-1], flush=True)
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, float) else v) for k, v in r.items()})
    print("DONE")


def selftest():
    assert np.array_equal(wq(8, 4), B.int4(B.weights(8)))
    assert np.array_equal(wq(8, 7), B.weights(8))
    assert np.array_equal(xdrop(np.array([5, -5, 255]), 2), np.array([4, -8, 252]))
    assert acc_bits(0) == 1 and acc_bits(127) == 8
    rng = np.random.default_rng(0)
    wins = [dict(loc="l%d" % (i % 7), label=i % 2, q=rng.integers(0, 255, size=(30, 6)).astype(np.int64)) for i in range(30)]
    ok, mx = cv_dense(wins, 6, 4, 2)
    assert ok.shape == (30,) and mx > 0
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
