#!/usr/bin/env python3
"""I-0028 / Q-0003 (L1): the smallest useful sensory interface for Hoi! touch (channel subsets, sampling rate) and Speech Commands
audio (mel bands, frame rate), for the integer operator y = W x of the earlier iterations.

    python analysis/i0028_interface.py --speech DIR --hoi DIR [--cache DIR]   write analysis/results/i0028_summary.csv
    python analysis/i0028_interface.py --selftest

Every parameter was fixed by the prediction written in iterations/I-0028.md before this file existed.
"""
import csv
import itertools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0007_speech_commands as A  # noqa: E402
import i0010_hoi_touch as T  # noqa: E402
import i0013_cv as CV  # noqa: E402
import i0025_widths as W  # noqa: E402

B = A.B
OUT = os.path.join(HERE, "results", "i0028_summary.csv")
TOUCH_RATE = 100.0
RATES = (1, 2, 4, 8, 16, 32)
SETS = {"all6": (0, 1, 2, 3, 4, 5), "force": (0, 1, 2), "torque": (3, 4, 5)}
AUDIO = [(1, 1), (2, 1), (4, 1), (8, 1), (1, 2), (1, 4), (1, 8), (2, 2), (4, 4)]


def cv_touch(wins, chans, k, folds=CV.FOLDS):
    Wm = B.int4(B.weights(6))[:, list(chans)].T.astype(np.int64)
    locs = sorted({w["loc"] for w in wins})
    fold = np.array([locs.index(w["loc"]) % folds for w in wins])
    y = np.array([w["label"] for w in wins])
    F = [T.feats(np.asarray(w["q"])[::k][:, list(chans)] @ Wm) for w in wins]
    ok = np.zeros(len(wins), bool)
    for f in range(folds):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        if len(te):
            predict = A.train_classifier(np.stack([F[i] for i in tr]), y[tr], 2)
            ok[te] = predict(np.stack([F[i] for i in te])) == y[te]
    return ok


def audio_cfg(ncls, Qtr, ytr, Qte, yte, kb, kf):
    Qtr, Qte = Qtr[:, ::kf, ::kb], Qte[:, ::kf, ::kb]
    Wm = B.int4(B.weights(Qtr.shape[2]))
    pool = lambda Q: A.dense_pooled(Q, Wm)  # noqa: E731
    predict = A.train_classifier(pool(Qtr), ytr, ncls)
    return predict(pool(Qte)) == yte


def row(task, config, size, ok, ok0, tol, **extra):
    drop, hi = W.paired(ok0, ok)
    return dict(task=task, config=config, interface_size=size, acc=float(ok.mean()), drop_pp=drop, drop_hi_pp=hi, within_tol=int(hi <= tol), **extra)


def main(speech, hoi, cache):
    rows = []
    _, touch, _ = T.windows(hoi)
    base = cv_touch(touch, SETS["all6"], 1)
    for r in range(1, 7):
        for S in itertools.combinations(range(6), r):
            ok = cv_touch(touch, S, 1)
            rows.append(row("touch", "subset:" + "".join(map(str, S)), len(S) * TOUCH_RATE, ok, base, 3.0, channels=len(S), decimation=1))
            print(rows[-1], flush=True)
    for name, S in SETS.items():
        for k in RATES:
            ok = base if (name == "all6" and k == 1) else cv_touch(touch, S, k)
            rows.append(row("touch", "%s:k%d" % (name, k), len(S) * TOUCH_RATE / k, ok, base, 3.0, channels=len(S), decimation=k))
            print(rows[-1], flush=True)
    ncls, Qtr, ytr, Qte, yte = W.audio_feats(speech, cache)
    okb = audio_cfg(ncls, Qtr, ytr, Qte, yte, 1, 1)
    for kb, kf in AUDIO:
        ok = okb if (kb, kf) == (1, 1) else audio_cfg(ncls, Qtr, ytr, Qte, yte, kb, kf)
        rows.append(row("audio", "bands/%d,frames/%d" % (kb, kf), (64 // kb) * math.ceil(98 / kf), ok, okb, 1.0, channels=64 // kb, decimation=kf))
        print(rows[-1], flush=True)
    cols = ["task", "config", "interface_size", "channels", "decimation", "acc", "drop_pp", "drop_hi_pp", "within_tol"]
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items() if k in cols})
    print("DONE")


def selftest():
    rng = np.random.default_rng(0)
    wins = [dict(loc="l%d" % (i % 7), label=i % 2, q=rng.integers(-50, 50, size=(60, 6)).astype(np.int64)) for i in range(40)]
    ok = cv_touch(wins, (0, 2, 4), 4)
    assert ok.shape == (40,)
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
