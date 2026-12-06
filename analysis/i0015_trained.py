#!/usr/bin/env python3
"""I-0015 / Q-0019: a trained, then int4-quantised, linear operator on left DIGIT frames (32 x 32 grayscale, 1024 inputs),
open versus close, evaluated with the delta operators of I-0013 in leave-locations-out cross-validation.

    python analysis/i0015_trained.py --data DIR       compute and write analysis/results/i0015_summary.csv
    python analysis/i0015_trained.py --selftest       checks that need no data

Level L1 for costs (D-0004); accuracy measured on real data. Every parameter was fixed by the prediction written in
iterations/I-0015.md before this file existed. Dependencies: numpy, pandas, Pillow, torch.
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
import i0013_cv as CV  # noqa: E402
import i0014_digit_frontends as F  # noqa: E402

B, C, M = A.B, A.C, A.M
OUT = os.path.join(HERE, "results", "i0015_summary.csv")
N_IN = 1024
EPOCHS, LR, WD = 150, 0.01, 1e-3


def train_operator(train, n=N_IN, epochs=EPOCHS):
    """Returns a 32 x n int4 matrix trained on the windows `train` (dicts with q uint8 (steps, n) and label)."""
    import torch
    torch.manual_seed(0)
    X = torch.tensor(np.concatenate([w["q"] for w in train]).astype(np.float32) / 255.0)
    ends = np.cumsum([len(w["q"]) for w in train])
    starts = np.concatenate([[0], ends[:-1]])
    y = torch.tensor([w["label"] for w in train])
    Wf = (torch.randn(M, n) / math.sqrt(M)).requires_grad_()
    head = torch.nn.Linear(3 * M, 2)
    opt = torch.optim.Adam([Wf] + list(head.parameters()), lr=LR)
    for _ in range(epochs):
        opt.zero_grad()
        Y = X @ Wf.T
        feats = []
        for s, e in zip(starts, ends):
            d = Y[s:e] - Y[s]
            feats.append(torch.cat([d.mean(0), d.max(0).values, d.min(0).values]))
        loss = torch.nn.functional.cross_entropy(head(torch.stack(feats)), y) + WD * ((Wf ** 2).sum() + (head.weight ** 2).sum())
        loss.backward()
        opt.step()
    scale = float(Wf.detach().abs().max()) / 7.0
    return np.clip(np.rint(Wf.detach().numpy() / scale), -8, 7).astype(np.int64)


def cv_trained(wins, n, operators, train_fn=train_operator):
    locs = sorted({w["loc"] for w in wins})
    fold = np.array([locs.index(w["loc"]) % CV.FOLDS for w in wins])
    y_all = np.array([w["label"] for w in wins])
    ok0 = np.zeros(len(wins), bool)
    ok = {name: np.zeros(len(wins), bool) for name, *_ in operators}
    stat = {name: dict(err=[], macs=0.0, byt=0.0, wm=0.0, wb=0.0, exact=True) for name, *_ in operators}
    steps_total = sum(len(w["q"]) for w in wins)
    dense_macs, dense_bytes = float(M * n), float(n * B.B_IN + M * n * C.BW4 + M * B.B_OUT)
    for f in range(CV.FOLDS):
        tr = [w for w, fo in zip(wins, fold) if fo != f]
        te_idx = [i for i, fo in enumerate(fold) if fo == f]
        if not te_idx:
            continue
        W4 = train_fn(tr)
        W4i = W4.T.astype(np.int64)
        dense = lambda w: w["q"] @ W4i  # noqa: E731
        predict = A.train_classifier(np.stack([T.feats(dense(w)) for w in tr]), np.array([w["label"] for w in tr]), 2)
        S = float(np.median([np.max(dense(w).max(0) - dense(w).min(0)) for w in tr]))
        Y0 = {i: dense(wins[i]) for i in te_idx}
        ok0[te_idx] = predict(np.stack([T.feats(Y0[i]) for i in te_idx])) == y_all[te_idx]
        print("fold", f, "dense so far", round(float(ok0[[i for i, fo in enumerate(fold) if fo <= f]].mean()), 4), flush=True)
        for name, thr, cap, refresh in operators:
            Fo, st = [], stat[name]
            for i in te_idx:
                Y, macs, byt = A.run_clip(wins[i]["q"], W4, thr, cap, refresh)
                st["err"].append(np.max(np.abs(Y - Y0[i]), axis=1) / S)
                st["exact"] &= bool(np.array_equal(Y, Y0[i]))
                st["macs"] += macs.sum()
                st["byt"] += byt.sum()
                st["wm"], st["wb"] = max(st["wm"], macs[1:].max()), max(st["wb"], byt[1:].max())
                Fo.append(T.feats(Y))
            ok[name][te_idx] = predict(np.stack(Fo)) == y_all[te_idx]
    rows = [dict(task="trained", operator="R0_dense_int4", n_windows=len(wins), n_inputs=n, n_locations=len(locs), acc=float(ok0.mean()))]
    for name, thr, cap, refresh in operators:
        st = stat[name]
        err = np.concatenate(st["err"])
        diff = ok0.astype(float) - ok[name].astype(float)
        se = diff.std(ddof=1) / math.sqrt(len(wins))
        drop, hi = 100.0 * diff.mean(), 100.0 * (diff.mean() + 1.96 * se)
        tol = hi <= CV.TOL_PP
        fm, fb = st["macs"] / (dense_macs * steps_total), st["byt"] / (dense_bytes * steps_total)
        wm_, wb_ = st["wm"] / dense_macs, st["wb"] / dense_bytes
        win = tol and fm <= T.WIN_FRAC and fb <= T.WIN_FRAC and (cap is None or (wm_ <= T.WIN_WORST and wb_ <= 1.0))
        rows.append(dict(task="trained", operator=name, n_windows=len(wins), n_inputs=n, n_locations=len(locs), acc=float(ok[name].mean()),
                         err_mean=float(err.mean()), err_p99=float(np.percentile(err, 99)), macs_rel0=fm, bytes_rel0=fb,
                         worst_macs_frac=wm_, worst_bytes_rel0=wb_, drop_pp=drop, drop_hi_pp=hi, within_tol=int(tol), wins=int(win),
                         bit_exact=int(st["exact"])))
        print({k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in rows[-1].items()}, flush=True)
    rho = A.spearman([r["err_mean"] for r in rows[1:]], [r["drop_pp"] for r in rows[1:]])
    for r in rows:
        r["spearman_err_vs_drop"] = rho
    return rows


def main(data):
    wins = F.windows(data)["F1_left_32"]
    print("windows", len(wins), flush=True)
    rows = cv_trained(wins, N_IN, F.operators(N_IN))
    cols = ["task", "operator", "n_windows", "n_inputs", "n_locations", "acc", "err_mean", "err_p99", "macs_rel0", "bytes_rel0",
            "worst_macs_frac", "worst_bytes_rel0", "drop_pp", "drop_hi_pp", "within_tol", "wins", "bit_exact", "spearman_err_vs_drop"]
    with open(OUT, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items() if k in cols})
    print("DONE")


def selftest():
    rng = np.random.default_rng(0)
    n = 64
    wins = []
    for i in range(30):
        q = rng.integers(0, 255, size=(30, n), dtype=np.uint8)
        wins.append(dict(loc="l%d" % (i % 7), label=i % 2, q=q))
    W4 = train_operator(wins[:10], n=n, epochs=3)
    assert W4.shape == (M, n) and W4.min() >= -8 and W4.max() <= 7
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
