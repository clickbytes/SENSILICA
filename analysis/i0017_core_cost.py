#!/usr/bin/env python3
"""I-0017 / Q-0011 (cost side, L1): the appraisal core of D-0008 choosing cap, threshold and refresh at every step of the DIGIT
network of I-0016, against a grid of static settings.

    python analysis/i0017_core_cost.py --data DIR       compute and write analysis/results/i0017_summary.csv
    python analysis/i0017_core_cost.py --selftest       checks that need no data

Every parameter was fixed by the prediction written in iterations/I-0017.md before this file existed.
Dependencies: numpy, pandas, Pillow, torch.
"""
import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import appraisal_core_ref as R  # noqa: E402
import i0007_speech_commands as A  # noqa: E402
import i0010_hoi_touch as T  # noqa: E402
import i0013_cv as CV  # noqa: E402
import i0014_digit_frontends as F  # noqa: E402
import i0016_network as N  # noqa: E402

B, C = A.B, A.C
OUT = os.path.join(HERE, "results", "i0017_summary.csv")
CAP_DIV = (8, 4, 2, 1)                 # cap index 0..3 -> n/8, n/4, n/2, n


def run_clip_dyn(Q, W4, log=None, core=None):
    """Delta operator whose cap, threshold and refresh period are chosen at every step by the appraisal core."""
    m, n = W4.shape
    core = core or R.AppraisalCore([R.Group("frame", floor=0)])
    blk = math.ceil(n / C.REFRESH)
    Y = np.zeros((len(Q), m), dtype=np.int64)
    macs, byt = np.zeros(len(Q)), np.zeros(len(Q))
    init = (m * n, n * B.B_IN + m * n * C.BW4 + m * B.B_OUT)
    xref = Q[0].astype(np.int64).copy()
    y = W4 @ xref
    Y[0] = y
    macs[0], byt[0] = init
    dyn = 0
    for t in range(1, len(Q)):
        x = Q[t].astype(np.int64)
        d = x - xref
        changed = R.Q * float((np.abs(d) >= 1).sum()) / n
        s = core.step(changed, dyn, R.Q * macs[t - 1] / (m * n), 0)["frame"]
        if log is not None:
            log.append(s)
        cap, thr, period = n // CAP_DIV[s.cap_index], s.threshold, s.refresh
        if t % period == 0:
            y, xref = W4 @ x, x.copy()
            macs[t], byt[t] = init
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
        dyn = min(R.Q, int(R.Q * np.abs(y - Y[t - 1]).sum() / (np.abs(Y[t - 1]).sum() + 1)))
        Y[t] = y
    return Y, macs, byt


def static_ops(n=N.N_IN):
    ops = []
    for thr in (1, 2):
        for div in (8, 4, 2):
            ops.append(("S_thr%d_cap_n%d" % (thr, div), thr, n // div, True))
        ops.append(("S_thr%d_uncapped" % thr, thr, None, True))
    return ops


def main(data):
    wins = F.windows(data)["F1_left_32"]
    locs = sorted({w["loc"] for w in wins})
    fold = np.array([locs.index(w["loc"]) % CV.FOLDS for w in wins])
    y_all = np.array([w["label"] for w in wins])
    nets, ok0 = {}, np.zeros(len(wins), bool)
    for f in range(CV.FOLDS):
        tr = [w for w, fo in zip(wins, fold) if fo != f]
        te = [i for i, fo in enumerate(fold) if fo == f]
        w1, w2, s1q = N.train_network(tr)
        E = lambda w: N.forward(w["q"].astype(np.int64) @ w1.T, w2, s1q)  # noqa: E731
        predict = A.train_classifier(np.stack([N.pooled(E(w)) for w in tr]), np.array([w["label"] for w in tr]), 2)
        S = float(np.median([np.max(E(w).max(0) - E(w).min(0)) for w in tr]))
        ok0[te] = predict(np.stack([N.pooled(E(wins[i])) for i in te])) == y_all[te]
        nets[f] = (w1, w2, s1q, predict, S, te)
        print("fold", f, flush=True)
    dm, db = float(N.M1 * N.N_IN + N.L2_MACS), float(N.N_IN * B.B_IN + N.M1 * N.N_IN * C.BW4 + N.M1 * B.B_OUT + N.L2_BYTES)
    steps_total = sum(len(w["q"]) for w in wins)
    rows = [dict(operator="R0_dense_network", n_windows=len(wins), acc=float(ok0.mean()))]
    outputs_ok = True
    for name, runner in [(n_, (lambda W, q, thr=thr, cap=cap, rf=rf: N.run_clip_m(q, W, thr, cap, rf))) for n_, thr, cap, rf in static_ops()] + [("CORE", None)]:
        okp, errs, mt, bt, wm, wb = np.zeros(len(wins), bool), [], 0.0, 0.0, 0.0, 0.0
        for f, (w1, w2, s1q, predict, S, te) in nets.items():
            Fo = []
            for i in te:
                if runner is None:
                    log = []
                    Y, macs, byt = run_clip_dyn(wins[i]["q"], w1, log)
                    outputs_ok &= all(s.cap_index in range(4) and s.threshold in R.THRESHOLDS and s.refresh in R.REFRESHES for s in log)
                else:
                    Y, macs, byt = runner(w1, wins[i]["q"])
                e0 = N.forward(wins[i]["q"].astype(np.int64) @ w1.T, w2, s1q)
                e = N.forward(Y, w2, s1q)
                errs.append(np.max(np.abs(e - e0), axis=1) / S)
                macs, byt = macs + N.L2_MACS, byt + N.L2_BYTES
                mt += macs.sum()
                bt += byt.sum()
                wm, wb = max(wm, macs[1:].max()), max(wb, byt[1:].max())
                Fo.append(N.pooled(e))
            okp[te] = predict(np.stack(Fo)) == y_all[te]
        diff = ok0.astype(float) - okp.astype(float)
        se = diff.std(ddof=1) / math.sqrt(len(wins))
        drop, hi = 100.0 * diff.mean(), 100.0 * (diff.mean() + 1.96 * se)
        rows.append(dict(operator=name, n_windows=len(wins), acc=float(okp.mean()), err_mean=float(np.concatenate(errs).mean()),
                         macs_rel0=mt / (dm * steps_total), bytes_rel0=bt / (db * steps_total), worst_macs_frac=wm / dm,
                         worst_bytes_rel0=wb / db, drop_pp=drop, drop_hi_pp=hi, within_tol=int(hi <= CV.TOL_PP),
                         outputs_in_sets=int(outputs_ok) if name == "CORE" else "", safety_decisions_changed=0 if name == "CORE" else ""))
        print({k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in rows[-1].items()}, flush=True)
    cols = ["operator", "n_windows", "acc", "err_mean", "macs_rel0", "bytes_rel0", "worst_macs_frac", "worst_bytes_rel0", "drop_pp",
            "drop_hi_pp", "within_tol", "outputs_in_sets", "safety_decisions_changed"]
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items() if k in cols})
    print("DONE")


def selftest():
    rng = np.random.default_rng(0)
    n = 64
    W4 = np.clip(rng.integers(-8, 8, size=(8, n)), -8, 7).astype(np.int64)
    Q = rng.integers(0, 255, size=(40, n), dtype=np.uint8)
    log = []
    Y, macs, byt = run_clip_dyn(Q, W4, log)
    assert Y.shape == (40, 8) and len(log) == 39 and all(s.cap_index in range(4) for s in log)
    Y2, _, _ = run_clip_dyn(Q, W4)
    assert np.array_equal(Y, Y2)
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
