#!/usr/bin/env python3
"""I-0011 / Q-0015 (vision): delta operators on the left DIGIT tactile image stream of the Hoi! gripper, open versus close.

    python analysis/i0011_hoi_digit.py --data DIR       compute and write analysis/results/i0011_summary.csv
    python analysis/i0011_hoi_digit.py --selftest       checks that need no data

Level L1 for costs (D-0004); the accuracy is measured on real data. Every parameter was fixed by the prediction written
in iterations/I-0011.md before this file existed. Windows, test locations and rules are those of i0010_hoi_touch.py.
DIR holds the files of S-0025 under their dataset paths. Dependencies: numpy, Pillow, torch.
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
import i0010_hoi_touch as T  # noqa: E402

B, C, M = A.B, A.C, A.M
OUT = os.path.join(HERE, "results", "i0011_summary.csv")
SIDE = 16
N = SIDE * SIDE
OPERATORS = [("X_exact", 1, None, False), ("R1_thr2_refresh64", 2, None, True),
             ("R2_thr2_cap16", 2, 16, False), ("R2_thr2_cap32", 2, 32, False), ("R2_thr2_cap64", 2, 64, False),
             ("R2_thr1_cap32", 1, 32, False), ("R2_thr1_cap64", 1, 64, False)]


def small(jpeg_bytes):
    from PIL import Image
    im = Image.open(io.BytesIO(jpeg_bytes)).convert("L").resize((SIDE, SIDE), Image.BOX)
    return np.asarray(im, dtype=np.int64).reshape(-1)


def windows(data):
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
        zp = os.path.join(data, loc, "gripper", "gripper", "%s_%s_gripper_bag" % (loc, idx), "digit.zip")
        if not os.path.exists(zp):
            excluded["no_bag"] += sum(1 for v in wf.values() if "single_word_description" in v)
            continue
        with zipfile.ZipFile(zp) as z:
            names = {int(os.path.splitext(os.path.basename(n))[0]): n for n in z.namelist() if "/left/image_raw/" in n and n.endswith(".jpg")}
            stamps = np.array(sorted(names))
            for v in wf.values():
                if "single_word_description" not in v:
                    continue
                if v["duration_s"] < T.MIN_S:
                    excluded["short"] += 1
                    continue
                sel = stamps[(stamps >= v["start_ns"]) & (stamps <= v["end_ns"])]
                if len(sel) < 0.8 * 20 * v["duration_s"]:
                    excluded["outside"] += 1
                    continue
                q = np.stack([small(z.read(names[int(s)])) for s in sel])
                out.append(dict(loc=loc, label=1 if v["single_word_description"] == "open" else 0, q=q, key=(loc, idx, int(v["start_ns"]))))
    return locs, out, excluded


def main(data):
    locs, wins, excluded = windows(data)
    test_locs = set(T.TEST_LOCS)
    tr = [w for w in wins if w["loc"] not in test_locs]
    te = [w for w in wins if w["loc"] in test_locs]
    print("locations", len(locs), "train windows", len(tr), "test windows", len(te), "excluded", excluded)
    W4 = B.int4(B.weights(N))
    W4i = W4.T.astype(np.int64)
    dense = lambda w: w["q"] @ W4i  # noqa: E731
    Ftr = np.stack([T.feats(dense(w)) for w in tr])
    ytr = np.array([w["label"] for w in tr])
    predict = A.train_classifier(Ftr, ytr, 2)
    S = float(np.median([np.max(dense(w).max(0) - dense(w).min(0)) for w in tr]))
    y = np.array([w["label"] for w in te])
    Y0 = [dense(w) for w in te]
    ok0 = predict(np.stack([T.feats(v) for v in Y0])) == y
    acc_tr = float((predict(Ftr) == ytr).mean())
    dense_macs, dense_bytes = float(M * N), float(N * B.B_IN + M * N * C.BW4 + M * B.B_OUT)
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
            Fo.append(T.feats(Y))
        err = np.concatenate(errs)
        ok = predict(np.stack(Fo)) == y
        diff = ok0.astype(float) - ok.astype(float)
        se = diff.std(ddof=1) / math.sqrt(len(te))
        drop, hi = 100.0 * diff.mean(), 100.0 * (diff.mean() + 1.96 * se)
        tol = hi <= T.TOL_PP
        fm, fb = mt / (dense_macs * steps_total), bt / (dense_bytes * steps_total)
        worst_m, worst_b = wm / dense_macs, wb / dense_bytes
        win = tol and fm <= T.WIN_FRAC and fb <= T.WIN_FRAC and (cap is None or (worst_m <= T.WIN_WORST and worst_b <= 1.0))
        rows.append(dict(operator=name, n_test=len(te), n_train=len(tr), acc=float(ok.mean()), acc_train=acc_tr, S=S,
                         err_mean=float(err.mean()), err_p99=float(np.percentile(err, 99)), macs_rel0=fm, bytes_rel0=fb,
                         worst_macs_frac=worst_m, worst_bytes_rel0=worst_b, drop_pp=drop, drop_hi_pp=hi,
                         within_tol=int(tol), wins=int(win), bit_exact=int(exact)))
        print({k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in rows[-1].items()})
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
            wr.writerow({k: (("%.6g" % v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items() if k in cols})
    print("spearman", rho, "acc_dense_test", float(ok0.mean()), "acc_dense_train", acc_tr, "S", S)


def selftest():
    from PIL import Image
    buf = io.BytesIO()
    Image.fromarray(np.tile(np.arange(240, dtype=np.uint8), (320, 1))).convert("RGB").save(buf, "JPEG")
    v = small(buf.getvalue())
    assert v.shape == (N,) and v.min() >= 0 and v.max() <= 255
    rng = np.random.default_rng(0)
    q = rng.integers(0, 256, size=(60, N)).astype(np.int64)
    W4 = B.int4(B.weights(N))
    Y, macs, _ = A.run_clip(q, W4, 1, None, False)
    assert np.array_equal(Y, q @ W4.T.astype(np.int64)), "exact delta must be bit-exact"
    Y, macs, _ = A.run_clip(q, W4, 2, 16, False)
    assert macs[1:].max() <= M * 16
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
