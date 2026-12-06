#!/usr/bin/env python3
"""I-0013 / Q-0017: leave-locations-out cross-validation of the open-versus-close tasks of I-0010 (force and torque) and
I-0011 (left DIGIT) over every usable labelled window of the Hoi! gripper.

    python analysis/i0013_cv.py --data DIR       compute and write analysis/results/i0013_summary.csv
    python analysis/i0013_cv.py --selftest       checks that need no data

Level L1 for costs (D-0004); accuracy measured on real data. Every parameter was fixed by the prediction written in
iterations/I-0013.md before this file existed. Loaders, operators and rules are those of i0010_hoi_touch.py and
i0011_hoi_digit.py. Dependencies: numpy, pandas, Pillow, torch.
"""
import csv
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0007_speech_commands as A  # noqa: E402
import i0010_hoi_touch as T  # noqa: E402
import i0011_hoi_digit as V  # noqa: E402

B, C, M = A.B, A.C, A.M
OUT = os.path.join(HERE, "results", "i0013_summary.csv")
FOLDS = 5
TOL_PP = 3.0


def cv(task, wins, n, operators):
    W4 = B.int4(B.weights(n))
    W4i = W4.T.astype(np.int64)
    dense = lambda w: w["q"] @ W4i  # noqa: E731
    locs = sorted({w["loc"] for w in wins})
    fold_of = {loc: i % FOLDS for i, loc in enumerate(locs)}
    y_all = np.array([w["label"] for w in wins])
    fold = np.array([fold_of[w["loc"]] for w in wins])
    ok0 = np.zeros(len(wins), bool)
    ok = {name: np.zeros(len(wins), bool) for name, *_ in operators}
    stat = {name: dict(err=[], macs=0.0, byt=0.0, wm=0.0, wb=0.0, exact=True) for name, *_ in operators}
    steps_total = sum(len(w["q"]) for w in wins)
    dense_macs, dense_bytes = float(M * n), float(n * B.B_IN + M * n * C.BW4 + M * B.B_OUT)
    for f in range(FOLDS):
        tr = [w for w, fo in zip(wins, fold) if fo != f]
        te_idx = [i for i, fo in enumerate(fold) if fo == f]
        if not te_idx:
            continue
        Ftr = np.stack([T.feats(dense(w)) for w in tr])
        predict = A.train_classifier(Ftr, np.array([w["label"] for w in tr]), 2)
        S = float(np.median([np.max(dense(w).max(0) - dense(w).min(0)) for w in tr]))
        Y0 = {i: dense(wins[i]) for i in te_idx}
        ok0[te_idx] = predict(np.stack([T.feats(Y0[i]) for i in te_idx])) == y_all[te_idx]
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
        print(task, "fold", f, "windows", len(te_idx), flush=True)
    rows = [dict(task=task, operator="R0_dense_int4", n_windows=len(wins), n_locations=len(locs), acc=float(ok0.mean()))]
    for name, thr, cap, refresh in operators:
        st = stat[name]
        err = np.concatenate(st["err"])
        diff = ok0.astype(float) - ok[name].astype(float)
        se = diff.std(ddof=1) / math.sqrt(len(wins))
        drop, hi = 100.0 * diff.mean(), 100.0 * (diff.mean() + 1.96 * se)
        tol = hi <= TOL_PP
        fm, fb = st["macs"] / (dense_macs * steps_total), st["byt"] / (dense_bytes * steps_total)
        worst_m, worst_b = st["wm"] / dense_macs, st["wb"] / dense_bytes
        win = tol and fm <= T.WIN_FRAC and fb <= T.WIN_FRAC and (cap is None or (worst_m <= T.WIN_WORST and worst_b <= 1.0))
        rows.append(dict(task=task, operator=name, n_windows=len(wins), n_locations=len(locs), acc=float(ok[name].mean()),
                         err_mean=float(err.mean()), err_p99=float(np.percentile(err, 99)), macs_rel0=fm, bytes_rel0=fb,
                         worst_macs_frac=worst_m, worst_bytes_rel0=worst_b, drop_pp=drop, drop_hi_pp=hi,
                         within_tol=int(tol), wins=int(win), bit_exact=int(st["exact"])))
        print({k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in rows[-1].items()}, flush=True)
    rho = A.spearman([r["err_mean"] for r in rows[1:]], [r["drop_pp"] for r in rows[1:]])
    for r in rows:
        r["spearman_err_vs_drop"] = rho
    return rows


def main(data):
    _, touch, ex_t = T.windows(data)
    _, tact, ex_v = V.windows(data)
    print("touch windows", len(touch), ex_t, "digit windows", len(tact), ex_v, flush=True)
    rows = cv("touch", touch, 6, T.OPERATORS) + cv("digit", tact, V.N, V.OPERATORS)
    cols = ["task", "operator", "n_windows", "n_locations", "acc", "err_mean", "err_p99", "macs_rel0", "bytes_rel0",
            "worst_macs_frac", "worst_bytes_rel0", "drop_pp", "drop_hi_pp", "within_tol", "wins", "bit_exact", "spearman_err_vs_drop"]
    with open(OUT, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items() if k in cols})
    print(json.dumps({"touch_rho": rows[1]["spearman_err_vs_drop"]}))


def selftest():
    rng = np.random.default_rng(0)
    wins = [dict(loc="l%d" % (i % 7), label=i % 2, q=rng.integers(-50, 50, size=(40, 6)).astype(np.int64)) for i in range(40)]
    rows = cv("selftest", wins, 6, T.OPERATORS[:2])
    assert rows[1]["bit_exact"] == 1 and len(rows) == 3
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
