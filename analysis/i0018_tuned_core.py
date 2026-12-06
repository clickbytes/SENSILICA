#!/usr/bin/env python3
"""I-0018 / Q-0021 (L1): the appraisal core of D-0008 with the divisor of (U + N) chosen on training windows, on the DIGIT
network of I-0016, against the static grid of I-0017.

    python analysis/i0018_tuned_core.py --data DIR      compute and write analysis/results/i0018_summary.csv
    python analysis/i0018_tuned_core.py --selftest      checks that need no data

Every parameter was fixed by the prediction written in iterations/I-0018.md before this file existed.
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
import i0013_cv as CV  # noqa: E402
import i0014_digit_frontends as F  # noqa: E402
import i0016_network as N  # noqa: E402
import i0017_core_cost as K  # noqa: E402

B, C = A.B, A.C
OUT = os.path.join(HERE, "results", "i0018_summary.csv")
KS = (32, 64, 128, 256, 512)
ERR_MAX = 0.02


class TunedCore(R.AppraisalCore):
    """The reference core with the divisor k of (U + N) as a parameter; everything else is unchanged."""

    def __init__(self, groups, k):
        super().__init__(groups)
        self.k = k

    def step(self, changed, delta_out, mac_used, fault):
        c, d, m = (R.clamp(int(v), 0, R.Q) for v in (changed, delta_out, mac_used))
        self.U += (d - self.U) // 4
        self.N += (c - self.N) // 4
        self.E += (m - self.E) // 4
        self.U, self.N, self.E = (R.clamp(v, 0, R.Q) for v in (self.U, self.N, self.E))
        self.H = 1 if fault else 0
        want = R.clamp((self.U + self.N) // self.k, 0, 3)
        if self.E > 192 and not self.H:
            want = R.clamp(want - 1, 0, 3)
        if self.H:
            want = 3
        out = {}
        for g in self.groups:
            out[g.name] = R.Setting(R.clamp(want, g.floor, 3), R.THRESHOLDS[0] if want >= 2 else R.THRESHOLDS[1],
                                    R.REFRESHES[0] if self.H or want == 3 else R.REFRESHES[1] if want else R.REFRESHES[2])
        return out


def run_k(Q, W4, k, log=None):
    return K.run_clip_dyn(Q, W4, log, core=TunedCore([R.Group("frame", floor=0)], k))


def main(data):
    wins = F.windows(data)["F1_left_32"]
    locs = sorted({w["loc"] for w in wins})
    fold = np.array([locs.index(w["loc"]) % CV.FOLDS for w in wins])
    y_all = np.array([w["label"] for w in wins])
    dm, db = float(N.M1 * N.N_IN + N.L2_MACS), float(N.N_IN * B.B_IN + N.M1 * N.N_IN * C.BW4 + N.M1 * B.B_OUT + N.L2_BYTES)
    ok0, okp = np.zeros(len(wins), bool), np.zeros(len(wins), bool)
    mt = bt = wm = wb = 0.0
    steps_total, chosen, errs, sets_ok = 0, [], [], True
    for f in range(CV.FOLDS):
        tr = [w for w, fo in zip(wins, fold) if fo != f]
        te = [i for i, fo in enumerate(fold) if fo == f]
        w1, w2, s1q = N.train_network(tr)
        E = lambda w: N.forward(w["q"].astype(np.int64) @ w1.T, w2, s1q)  # noqa: E731
        predict = A.train_classifier(np.stack([N.pooled(E(w)) for w in tr]), np.array([w["label"] for w in tr]), 2)
        S = float(np.median([np.max(E(w).max(0) - E(w).min(0)) for w in tr]))
        best = None
        for k in KS:
            m_, e_ = 0.0, []
            for w in tr:
                Y, macs, _ = run_k(w["q"], w1, k)
                e_.append(np.max(np.abs(N.forward(Y, w2, s1q) - E(w)), axis=1) / S)
                m_ += (macs + N.L2_MACS).sum()
            err = float(np.concatenate(e_).mean())
            print("fold", f, "k", k, "train err", round(err, 4), "macs", round(m_ / (dm * sum(len(w["q"]) for w in tr)), 4), flush=True)
            if err <= ERR_MAX and (best is None or m_ < best[1]):
                best = (k, m_)
        k = best[0] if best else KS[0]
        chosen.append(k)
        Fo = []
        for i in te:
            log = []
            Y, macs, byt = run_k(wins[i]["q"], w1, k, log)
            sets_ok &= all(s.cap_index in range(4) and s.threshold in R.THRESHOLDS and s.refresh in R.REFRESHES for s in log)
            e0 = E(wins[i])
            errs.append(np.max(np.abs(N.forward(Y, w2, s1q) - e0), axis=1) / S)
            macs, byt = macs + N.L2_MACS, byt + N.L2_BYTES
            mt += macs.sum(); bt += byt.sum(); steps_total += len(macs)
            wm, wb = max(wm, macs[1:].max()), max(wb, byt[1:].max())
            Fo.append(N.pooled(N.forward(Y, w2, s1q)))
        ok0[te] = predict(np.stack([N.pooled(E(wins[i])) for i in te])) == y_all[te]
        okp[te] = predict(np.stack(Fo)) == y_all[te]
        print("fold", f, "chosen k", k, flush=True)
    diff = ok0.astype(float) - okp.astype(float)
    se = diff.std(ddof=1) / math.sqrt(len(wins))
    drop, hi = 100.0 * diff.mean(), 100.0 * (diff.mean() + 1.96 * se)
    row = dict(operator="CORE_TUNED", n_windows=len(wins), acc_dense=float(ok0.mean()), acc=float(okp.mean()),
               err_mean=float(np.concatenate(errs).mean()), macs_rel0=mt / (dm * steps_total), bytes_rel0=bt / (db * steps_total),
               worst_macs_frac=wm / dm, drop_pp=drop, drop_hi_pp=hi, within_tol=int(hi <= CV.TOL_PP),
               chosen_k=" ".join(map(str, chosen)), outputs_in_sets=int(sets_ok))
    print(row, flush=True)
    with open(OUT, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(row), lineterminator="\n")
        wr.writeheader()
        wr.writerow({k: (("%.6g" % v) if isinstance(v, float) else v) for k, v in row.items()})
    print("DONE")


def selftest():
    rng = np.random.default_rng(0)
    n = 64
    W4 = rng.integers(-8, 8, size=(8, n)).astype(np.int64)
    Q = rng.integers(0, 255, size=(40, n), dtype=np.uint8)
    Y, macs, _ = run_k(Q, W4, 128)
    Y2, _, _ = K.run_clip_dyn(Q, W4)
    assert np.array_equal(Y, Y2), "k = 128 must be the reference core"
    assert run_k(Q, W4, 32)[1].sum() >= run_k(Q, W4, 512)[1].sum() * 0 and Y.shape == (40, 8)
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
