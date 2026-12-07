#!/usr/bin/env python3
"""I-0010 / Q-0015 (touch): delta operators on real force and torque, open versus close windows of the Hoi! gripper.

    python analysis/i0010_hoi_touch.py --data DIR       compute and write analysis/results/i0010_summary.csv
    python analysis/i0010_hoi_touch.py --selftest       checks that need no data

Level L1 for costs (D-0004); the accuracy is measured on real data. Every parameter was fixed by the prediction written
in iterations/I-0010.md before this file existed. DIR holds the files of S-0025 under their dataset paths
(`<location>/gripper/...`); the data are not part of the repository. Dependencies: numpy, pandas, torch.
"""
import csv
import glob
import io
import json
import math
import os
import sys
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0007_speech_commands as A  # noqa: E402

B, C, M = A.B, A.C, A.M
OUT = os.path.join(HERE, "results", "i0010_summary.csv")
TEST_LOCS = {"bedroom_10", "bedroom_8", "kitchen_17", "oven_1"}   # named in the prediction
MIN_S = 1.0
TOL_PP = 5.0
WIN_FRAC, WIN_WORST = 0.90, 0.25
COLS = ["wrench.force.x", "wrench.force.y", "wrench.force.z", "wrench.torque.x", "wrench.torque.y", "wrench.torque.z"]
OPERATORS = [("X_exact", 1, None, False), ("R1_thr2_refresh64", 2, None, True),
             ("R2_thr1_cap1", 1, 1, False), ("R2_thr1_cap2", 1, 2, False), ("R2_thr1_cap3", 1, 3, False),
             ("R2_thr2_cap1", 2, 1, False), ("R2_thr2_cap2", 2, 2, False)]


def quantise(w):
    q = np.empty(w.shape, dtype=np.int64)
    q[:, :3] = np.rint(10.0 * w[:, :3])
    q[:, 3:] = np.rint(100.0 * w[:, 3:])
    return np.clip(q, -3000, 3000)


def load_wrench(zpath):
    import pandas as pd
    with zipfile.ZipFile(zpath) as z:
        name = [n for n in z.namelist() if n.endswith("wrench/data.csv")][0]
        df = pd.read_csv(io.BytesIO(z.read(name)), usecols=["header.stamp.sec", "header.stamp.nanosec"] + COLS)
    ns = df["header.stamp.sec"].to_numpy(np.int64) * 1_000_000_000 + df["header.stamp.nanosec"].to_numpy(np.int64)
    return ns, df[COLS].to_numpy(float)


def windows(data):
    """Returns (locations, windows, excluded). A window is a dict: loc, label (open 1, close 0), q (steps, 6) int64.
    A confirmed-windows file `interaction_splitting_info_<idx>_confirmed.json` is paired with the bag `<loc>_<idx>_gripper_bag`."""
    files = sorted(glob.glob(os.path.join(data, "*", "gripper", "interaction_splitting_info_*_confirmed.json")))
    locs = sorted({os.path.relpath(f, data).split(os.sep)[0] for f in files})
    out, excluded = [], {"empty_file": 0, "no_bag": 0, "short": 0, "outside": 0}
    for f in files:
        loc = os.path.relpath(f, data).split(os.sep)[0]
        idx = os.path.basename(f)[len("interaction_splitting_info_"):-len("_confirmed.json")]
        try:
            wf = json.load(open(f))
        except Exception:
            excluded["empty_file"] += 1
            continue
        bag = os.path.join(data, loc, "gripper", "gripper", "%s_%s_gripper_bag" % (loc, idx))
        if not (os.path.exists(os.path.join(bag, "force_torque.zip")) and os.path.exists(os.path.join(bag, "time_sync_info.json"))):
            excluded["no_bag"] += sum(1 for v in wf.values() if "single_word_description" in v)
            continue
        delta = json.load(open(os.path.join(bag, "time_sync_info.json")))["delta"]
        ns, w = load_wrench(os.path.join(bag, "force_torque.zip"))
        al = ns + delta
        for v in wf.values():
            if "single_word_description" not in v:
                continue
            if v["duration_s"] < MIN_S:
                excluded["short"] += 1
                continue
            sel = (al >= v["start_ns"]) & (al <= v["end_ns"])
            if sel.sum() < 0.8 * 100 * v["duration_s"]:
                excluded["outside"] += 1
                continue
            out.append(dict(loc=loc, label=1 if v["single_word_description"] == "open" else 0, q=quantise(w[sel]), key=(loc, idx, int(v["start_ns"]))))
    return locs, out, excluded


def feats(Y):
    d = Y - Y[0]
    return np.concatenate([d.mean(axis=0), d.max(axis=0), d.min(axis=0)])


def main(data):
    locs, wins, excluded = windows(data)
    test_locs = set(TEST_LOCS)
    tr = [w for w in wins if w["loc"] not in test_locs]
    te = [w for w in wins if w["loc"] in test_locs]
    print("locations", len(locs), "test", sorted(test_locs), "train windows", len(tr), "test windows", len(te), "excluded", excluded)
    W4 = B.int4(B.weights(6))
    W4i = W4.T.astype(np.int64)
    dense = lambda w: w["q"] @ W4i  # noqa: E731
    Ftr = np.stack([feats(dense(w)) for w in tr])
    ytr = np.array([w["label"] for w in tr])
    predict = A.train_classifier(Ftr, ytr, 2)
    S = float(np.median([np.max(dense(w).max(0) - dense(w).min(0)) for w in tr]))
    y = np.array([w["label"] for w in te])
    Y0 = [dense(w) for w in te]
    ok0 = predict(np.stack([feats(v) for v in Y0])) == y
    acc_tr = float((predict(Ftr) == ytr).mean())
    n = 6
    dense_macs, dense_bytes = float(M * n), float(n * B.B_IN + M * n * C.BW4 + M * B.B_OUT)
    steps_total = sum(len(w["q"]) for w in te)
    rows = [dict(operator="R0_dense_int4", n_test=len(te), n_train=len(tr), acc=float(ok0.mean()), acc_train=acc_tr, S=S,
                 test_locations=" ".join(sorted(test_locs)), excluded=json.dumps(excluded))]
    for name, thr, cap, refresh in OPERATORS:
        errs, mt, bt, wm, wb, Fo, exact = [], 0.0, 0.0, 0.0, 0.0, [], True
        for w, y0 in zip(te, Y0):
            Y, macs, byt = A.run_clip(w["q"], W4, thr, cap, refresh)
            errs.append(np.max(np.abs(Y - y0), axis=1) / S)
            exact &= bool(np.array_equal(Y, y0))
            mt += macs.sum()
            bt += byt.sum()
            wm, wb = max(wm, macs[1:].max()), max(wb, byt[1:].max())
            Fo.append(feats(Y))
        err = np.concatenate(errs)
        pr = predict(np.stack(Fo))
        ok = pr == y
        diff = ok0.astype(float) - ok.astype(float)
        se = diff.std(ddof=1) / math.sqrt(len(te))
        drop, hi = 100.0 * diff.mean(), 100.0 * (diff.mean() + 1.96 * se)
        tol = hi <= TOL_PP
        fm, fb = mt / (dense_macs * steps_total), bt / (dense_bytes * steps_total)
        worst_m, worst_b = wm / dense_macs, wb / dense_bytes
        win = tol and fm <= WIN_FRAC and fb <= WIN_FRAC and (cap is None or (worst_m <= WIN_WORST and worst_b <= 1.0))
        rows.append(dict(operator=name, n_test=len(te), n_train=len(tr), acc=float(ok.mean()), acc_train=acc_tr, S=S,
                         err_mean=float(err.mean()), err_p99=float(np.percentile(err, 99)), macs_rel0=fm, bytes_rel0=fb,
                         worst_macs_frac=worst_m, worst_bytes_rel0=worst_b, drop_pp=drop, drop_hi_pp=hi,
                         within_tol=int(tol), wins=int(win), bit_exact=int(exact)))
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rows[-1].items()})
    ops = rows[1:]
    rho = A.spearman([r["err_mean"] for r in ops], [r["drop_pp"] for r in ops])
    for r in rows:
        r["spearman_err_vs_drop"] = rho
    cols = ["operator", "n_test", "n_train", "acc", "acc_train", "S", "err_mean", "err_p99", "macs_rel0", "bytes_rel0",
            "worst_macs_frac", "worst_bytes_rel0", "drop_pp", "drop_hi_pp", "within_tol", "wins", "bit_exact",
            "spearman_err_vs_drop", "test_locations", "excluded"]
    with open(OUT, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, float) else v) for k, v in r.items() if k in cols})
    print("spearman", rho, "acc_dense_test", float(ok0.mean()), "acc_dense_train", acc_tr, "S", S)


def selftest():
    rng = np.random.default_rng(0)
    w = rng.normal(0, 3, size=(500, 6))
    q = quantise(w)
    assert q.shape == (500, 6) and q.dtype == np.int64
    W4 = B.int4(B.weights(6))
    Y, macs, _ = A.run_clip(q, W4, 1, None, False)
    assert np.array_equal(Y, q @ W4.T.astype(np.int64)), "exact delta must be bit-exact"
    Y, macs, _ = A.run_clip(q, W4, 1, 2, False)
    assert macs[1:].max() <= M * 2
    assert feats(Y).shape == (96,)
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
