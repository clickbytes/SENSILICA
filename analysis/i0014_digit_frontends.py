#!/usr/bin/env python3
"""I-0014 / Q-0018: DIGIT front ends F1 to F3 of the random int4 class; the first with a dense accuracy of at least 0.65 is
evaluated with the operators of I-0013.

    python analysis/i0014_digit_frontends.py --data DIR      compute and write analysis/results/i0014_summary.csv
    python analysis/i0014_digit_frontends.py --selftest      checks that need no data

Level L1 for costs (D-0004); accuracy measured on real data. Every parameter was fixed by the prediction written in
iterations/I-0014.md before this file existed. Dependencies: numpy, pandas, Pillow, torch.
"""
import csv
import glob
import io
import json
import os
import sys
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0007_speech_commands as A  # noqa: E402
import i0010_hoi_touch as T  # noqa: E402
import i0013_cv as CV  # noqa: E402

B = A.B
OUT = os.path.join(HERE, "results", "i0014_summary.csv")
SELECT_ACC = 0.65
FRONTENDS = [("F1_left_32", 1024), ("F2_both_16", 512), ("F3_both_32", 2048)]


def reduce(jpeg_bytes, side):
    from PIL import Image
    im = Image.open(io.BytesIO(jpeg_bytes)).convert("L").resize((side, side), Image.BOX)
    return np.asarray(im, dtype=np.uint8).reshape(-1)


def operators(n):
    return [("X_exact", 1, None, False), ("R1_thr2_refresh64", 2, None, True),
            ("R2_thr2_cap_n16", 2, n // 16, False), ("R2_thr2_cap_n8", 2, n // 8, False), ("R2_thr2_cap_n4", 2, n // 4, False),
            ("R2_thr1_cap_n8", 1, n // 8, False), ("R2_thr1_cap_n4", 1, n // 4, False)]


def windows(data):
    """Windows as in I-0011 (left stream decides coverage); per window the three candidate arrays, uint8, (steps, n)."""
    files = sorted(glob.glob(os.path.join(data, "*", "gripper", "interaction_splitting_info_*_confirmed.json")))
    out = {name: [] for name, _ in FRONTENDS}
    for f in files:
        loc = os.path.relpath(f, data).split(os.sep)[0]
        idx = os.path.basename(f)[len("interaction_splitting_info_"):-len("_confirmed.json")]
        try:
            wf = json.load(open(f))
        except Exception:
            continue
        zp = os.path.join(data, loc, "gripper", "gripper", "%s_%s_gripper_bag" % (loc, idx), "digit.zip")
        if not os.path.exists(zp):
            continue
        with zipfile.ZipFile(zp) as z:
            def names(side):
                return {int(os.path.splitext(os.path.basename(n))[0]): n for n in z.namelist()
                        if "/%s/image_raw/" % side in n and n.endswith(".jpg")}
            left, right = names("left"), names("right")
            ls, rs = np.array(sorted(left)), np.array(sorted(right))
            for v in wf.values():
                if "single_word_description" not in v or v["duration_s"] < T.MIN_S:
                    continue
                sel = ls[(ls >= v["start_ns"]) & (ls <= v["end_ns"])]
                if len(sel) < 0.8 * 20 * v["duration_s"]:
                    continue
                ri = np.clip(np.searchsorted(rs, sel), 0, len(rs) - 1)
                L = [z.read(left[int(s)]) for s in sel]
                R = [z.read(right[int(rs[i])]) for s, i in zip(sel, ri)]
                lab = 1 if v["single_word_description"] == "open" else 0
                out["F1_left_32"].append(dict(loc=loc, label=lab, q=np.stack([reduce(a, 32) for a in L])))
                out["F2_both_16"].append(dict(loc=loc, label=lab, q=np.stack([np.concatenate([reduce(a, 16), reduce(b, 16)]) for a, b in zip(L, R)])))
                out["F3_both_32"].append(dict(loc=loc, label=lab, q=np.stack([np.concatenate([reduce(a, 32), reduce(b, 32)]) for a, b in zip(L, R)])))
    return out


def dense_accuracy(wins, n):
    W4i = B.int4(B.weights(n)).T.astype(np.int64)
    locs = sorted({w["loc"] for w in wins})
    fold = np.array([locs.index(w["loc"]) % CV.FOLDS for w in wins])
    y = np.array([w["label"] for w in wins])
    ok = np.zeros(len(wins), bool)
    for f in range(CV.FOLDS):
        tr = [w for w, fo in zip(wins, fold) if fo != f]
        te = [i for i, fo in enumerate(fold) if fo == f]
        if not te:
            continue
        predict = A.train_classifier(np.stack([T.feats(w["q"] @ W4i) for w in tr]), np.array([w["label"] for w in tr]), 2)
        ok[te] = predict(np.stack([T.feats(wins[i]["q"] @ W4i) for i in te])) == y[te]
    return float(ok.mean())


def main(data):
    allw = windows(data)
    dense = {}
    for name, n in FRONTENDS:
        dense[name] = dense_accuracy(allw[name], n)
        print("dense", name, n, len(allw[name]), round(dense[name], 4), flush=True)
    rows = [dict(task="frontend_dense", operator=name, n_windows=len(allw[name]), n_inputs=n, acc=dense[name]) for name, n in FRONTENDS]
    chosen = next(((name, n) for name, n in FRONTENDS if dense[name] >= SELECT_ACC), None)
    if chosen:
        name, n = chosen
        print("selected", name, flush=True)
        rows += CV.cv(name, allw[name], n, operators(n))
    else:
        print("no front end reaches", SELECT_ACC, flush=True)
    cols = ["task", "operator", "n_windows", "n_inputs", "n_locations", "acc", "err_mean", "err_p99", "macs_rel0", "bytes_rel0",
            "worst_macs_frac", "worst_bytes_rel0", "drop_pp", "drop_hi_pp", "within_tol", "wins", "bit_exact", "spearman_err_vs_drop"]
    with open(OUT, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items() if k in cols})
    print("DONE")


def selftest():
    from PIL import Image
    buf = io.BytesIO()
    Image.fromarray(np.tile(np.arange(240, dtype=np.uint8), (320, 1))).convert("RGB").save(buf, "JPEG")
    assert reduce(buf.getvalue(), 32).shape == (1024,)
    ops = operators(512)
    assert [o[2] for o in ops[2:5]] == [32, 64, 128]
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
