#!/usr/bin/env python3
"""I-0016 / Q-0020: a small trained network on left DIGIT frames (32 x 32 grayscale, 1024 inputs): layer 1 an int4 linear
operator of 64 outputs updated by the delta operators, ReLU, layer 2 an int8 matrix of 32 outputs computed densely.

    python analysis/i0016_network.py --data DIR       compute and write analysis/results/i0016_summary.csv
    python analysis/i0016_network.py --selftest       checks that need no data

Level L1 for costs (D-0004); accuracy measured on real data. Every parameter was fixed by the prediction written in
iterations/I-0016.md before this file existed. Operators are evaluated only if the dense accuracy reaches 0.65.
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
import i0013_cv as CV  # noqa: E402
import i0014_digit_frontends as F  # noqa: E402

B, C = A.B, A.C
OUT = os.path.join(HERE, "results", "i0016_summary.csv")
N_IN, M1, M2 = 1024, 64, 32
EPOCHS, LR, WD = 200, 0.01, 1e-3
BAR = 0.65
L2_MACS = M2 * M1
L2_BYTES = M2 * M1 * 1.0 + M1 * 4 + M2 * 4          # int8 weights, hidden vector read, output written


def operators(n=N_IN):
    return [("X_exact", 1, None, False), ("R1_thr2_refresh64", 2, None, True),
            ("R2_thr2_cap_n16", 2, n // 16, False), ("R2_thr2_cap_n8", 2, n // 8, False), ("R2_thr2_cap_n4", 2, n // 4, False),
            ("R2_thr1_cap_n8", 1, n // 8, False), ("R2_thr1_cap_n4", 1, n // 4, False)]


def pooled(e):
    d = e - e[0]
    return np.concatenate([d.mean(0), d.max(0), d.min(0)])


def train_network(train, n=N_IN, epochs=EPOCHS, m1=M1, m2=M2):
    import torch
    torch.manual_seed(0)
    X = torch.tensor(np.concatenate([w["q"] for w in train]).astype(np.float32) / 255.0)
    ends = np.cumsum([len(w["q"]) for w in train])
    starts = np.concatenate([[0], ends[:-1]])
    y = torch.tensor([w["label"] for w in train])
    W1 = (torch.randn(m1, n) / math.sqrt(m1)).requires_grad_()
    W2 = (torch.randn(m2, m1) / math.sqrt(m2)).requires_grad_()
    head = torch.nn.Linear(3 * m2, 2)
    with torch.no_grad():
        y1 = X @ W1.T
        s1 = float(y1[y1 > 0].median())
    opt = torch.optim.Adam([W1, W2] + list(head.parameters()), lr=LR)
    for _ in range(epochs):
        opt.zero_grad()
        E = torch.relu(X @ W1.T / s1) @ W2.T
        feats = []
        for s, e in zip(starts, ends):
            d = E[s:e] - E[s]
            feats.append(torch.cat([d.mean(0), d.max(0).values, d.min(0).values]))
        loss = torch.nn.functional.cross_entropy(head(torch.stack(feats)), y) + WD * ((W1 ** 2).sum() + (W2 ** 2).sum() + (head.weight ** 2).sum())
        loss.backward()
        opt.step()
    w1 = np.clip(np.rint(W1.detach().numpy() / (float(W1.detach().abs().max()) / 7.0)), -8, 7).astype(np.int64)
    w2 = np.clip(np.rint(W2.detach().numpy() / (float(W2.detach().abs().max()) / 127.0)), -127, 127).astype(np.int64)
    y1q = np.concatenate([w["q"] for w in train]).astype(np.int64) @ w1.T
    s1q = float(np.median(y1q[y1q > 0]))
    return w1, w2, s1q


def forward(y1, w2, s1q):
    return (np.maximum(y1, 0) / s1q) @ w2.T.astype(float)


def run_clip_m(Q, W4, thr, cap, refresh):
    """As analysis/i0007_speech_commands.run_clip, for any number of outputs m = W4.shape[0]."""
    m, n = W4.shape
    blk = math.ceil(n / C.REFRESH)
    Y = np.zeros((len(Q), m), dtype=np.int64)
    macs, byt = np.zeros(len(Q)), np.zeros(len(Q))
    init = (m * n, n * B.B_IN + m * n * C.BW4 + m * B.B_OUT)
    xref = Q[0].astype(np.int64).copy()
    y = W4 @ xref
    Y[0] = y
    macs[0], byt[0] = init
    for t in range(1, len(Q)):
        x = Q[t].astype(np.int64)
        if refresh and t % C.REFRESH == 0:
            y, xref = W4 @ x, x.copy()
            macs[t], byt[t] = init
        else:
            d = x - xref
            if cap is None:
                chosen = np.flatnonzero(np.abs(d) >= thr)
            else:
                r = t % C.REFRESH
                forced = [j for j in range(r * blk, min(n, (r + 1) * blk)) if d[j] != 0]
                over = np.flatnonzero(np.abs(d) >= thr)
                fset = set(forced)
                cand = [j for j in over[np.argsort(-np.abs(d[over]), kind="stable")] if j not in fset]
                chosen = np.array(forced + cand[:max(0, cap - len(forced))], dtype=np.int64)
            byt[t] = n * B.B_IN + n * B.B_STATE + m * B.B_OUT
            if len(chosen):
                y = y + W4[:, chosen] @ d[chosen]
                xref[chosen] = x[chosen]
                macs[t] = m * len(chosen)
                byt[t] += len(chosen) * m * C.BW4 + m * B.B_OUT + len(chosen) * B.B_STATE
        Y[t] = y
    return Y, macs, byt


def main(data):
    wins = F.windows(data)["F1_left_32"]
    locs = sorted({w["loc"] for w in wins})
    fold = np.array([locs.index(w["loc"]) % CV.FOLDS for w in wins])
    y_all = np.array([w["label"] for w in wins])
    nets, ok0 = {}, np.zeros(len(wins), bool)
    for f in range(CV.FOLDS):
        tr = [w for w, fo in zip(wins, fold) if fo != f]
        te = [i for i, fo in enumerate(fold) if fo == f]
        w1, w2, s1q = train_network(tr)
        E = lambda w: forward(w["q"].astype(np.int64) @ w1.T, w2, s1q)  # noqa: E731
        predict = A.train_classifier(np.stack([pooled(E(w)) for w in tr]), np.array([w["label"] for w in tr]), 2)
        S = float(np.median([np.max(E(w).max(0) - E(w).min(0)) for w in tr]))
        ok0[te] = predict(np.stack([pooled(E(wins[i])) for i in te])) == y_all[te]
        nets[f] = (w1, w2, s1q, predict, S, te)
        print("fold", f, "dense so far", round(float(ok0[[i for i, fo in enumerate(fold) if fo <= f]].mean()), 4), flush=True)
    acc = float(ok0.mean())
    rows = [dict(task="network", operator="R0_dense_network", n_windows=len(wins), n_inputs=N_IN, n_locations=len(locs), acc=acc)]
    print("dense accuracy", acc, flush=True)
    if acc >= BAR:
        dm, db = float(M1 * N_IN + L2_MACS), float(N_IN * B.B_IN + M1 * N_IN * C.BW4 + M1 * B.B_OUT + L2_BYTES)
        steps_total = sum(len(w["q"]) for w in wins)
        for name, thr, cap, refresh in operators():
            okp, errs, mt, bt, wm, wb, exact = np.zeros(len(wins), bool), [], 0.0, 0.0, 0.0, 0.0, True
            for f, (w1, w2, s1q, predict, S, te) in nets.items():
                Fo = []
                for i in te:
                    Y, macs, byt = run_clip_m(wins[i]["q"], w1, thr, cap, refresh)
                    e0 = forward(wins[i]["q"].astype(np.int64) @ w1.T, w2, s1q)
                    e = forward(Y, w2, s1q)
                    errs.append(np.max(np.abs(e - e0), axis=1) / S)
                    exact &= bool(np.array_equal(Y, wins[i]["q"].astype(np.int64) @ w1.T))
                    macs = macs + L2_MACS
                    byt = byt + L2_BYTES
                    mt += macs.sum()
                    bt += byt.sum()
                    wm, wb = max(wm, macs[1:].max()), max(wb, byt[1:].max())
                    Fo.append(pooled(e))
                okp[te] = predict(np.stack(Fo)) == y_all[te]
            err = np.concatenate(errs)
            diff = ok0.astype(float) - okp.astype(float)
            se = diff.std(ddof=1) / math.sqrt(len(wins))
            drop, hi = 100.0 * diff.mean(), 100.0 * (diff.mean() + 1.96 * se)
            tol = hi <= CV.TOL_PP
            fm, fb = mt / (dm * steps_total), bt / (db * steps_total)
            wm_, wb_ = wm / dm, wb / db
            win = tol and fm <= T.WIN_FRAC and fb <= T.WIN_FRAC and (cap is None or (wm_ <= T.WIN_WORST and wb_ <= 1.0))
            rows.append(dict(task="network", operator=name, n_windows=len(wins), n_inputs=N_IN, n_locations=len(locs), acc=float(okp.mean()),
                             err_mean=float(err.mean()), err_p99=float(np.percentile(err, 99)), macs_rel0=fm, bytes_rel0=fb,
                             worst_macs_frac=wm_, worst_bytes_rel0=wb_, drop_pp=drop, drop_hi_pp=hi, within_tol=int(tol), wins=int(win),
                             bit_exact=int(exact)))
            print({k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in rows[-1].items()}, flush=True)
        rho = A.spearman([r["err_mean"] for r in rows[1:]], [r["drop_pp"] for r in rows[1:]])
        for r in rows:
            r["spearman_err_vs_drop"] = rho
    cols = ["task", "operator", "n_windows", "n_inputs", "n_locations", "acc", "err_mean", "err_p99", "macs_rel0", "bytes_rel0",
            "worst_macs_frac", "worst_bytes_rel0", "drop_pp", "drop_hi_pp", "within_tol", "wins", "bit_exact", "spearman_err_vs_drop"]
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items() if k in cols})
    print("DONE")


def selftest():
    rng = np.random.default_rng(0)
    n = 64
    wins = [dict(loc="l%d" % (i % 7), label=i % 2, q=rng.integers(0, 255, size=(20, n), dtype=np.uint8)) for i in range(16)]
    w1, w2, s1q = train_network(wins, n=n, epochs=3, m1=8, m2=4)
    assert w1.shape == (8, n) and w2.shape == (4, 8) and s1q > 0
    Y, macs, _ = run_clip_m(wins[0]["q"], w1, 1, None, False)
    assert np.array_equal(Y, wins[0]["q"].astype(np.int64) @ w1.T)
    assert pooled(forward(Y, w2, s1q)).shape == (12,)
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
