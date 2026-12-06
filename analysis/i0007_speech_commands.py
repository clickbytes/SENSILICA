#!/usr/bin/env python3
"""I-0007 / Q-0015 (audio): delta operators on a real recorded task, 35-way word recognition on Speech Commands v0.02.

    python analysis/i0007_speech_commands.py --data DIR      compute and write analysis/results/i0007_summary.csv
    python analysis/i0007_speech_commands.py --selftest      checks that need no data

Level L1 for costs (D-0004: counted MACs and bytes, no energy, no speed); the accuracy is measured on real data.
Every parameter was fixed by the prediction written in iterations/I-0007.md before this file existed. DIR is the
extracted archive (S-0017); the data are not part of the repository. Dependencies: numpy, torch.
"""
import csv
import math
import os
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i0003_bounded_delta as C  # noqa: E402

B = C.B
OUT = os.path.join(HERE, "results", "i0007_summary.csv")

SR, FRAME, HOP, NFFT, NMEL, STEPS = 16000, 400, 160, 512, 64, 98
M, REFRESH = B.M, C.REFRESH
SUBSET, SCALE_CLIPS, PERM_SEED = 3000, 2000, 2027
TOL_PP = 1.0                      # upper end of the 95 per cent interval of the accuracy drop, percentage points
WIN_FRAC, WIN_WORST = 0.90, 0.25  # total MACs and bytes vs dense; worst step MACs vs one dense step

# name, threshold, cap (None: uncapped), refresh (R1 only)
OPERATORS = [("X_exact", 1, None, False), ("R1_thr2_refresh64", 2, None, True),
             ("R2_thr2_cap4", 2, 4, False), ("R2_thr2_cap8", 2, 8, False), ("R2_thr2_cap16", 2, 16, False),
             ("R2_thr1_cap8", 1, 8, False), ("R2_thr1_cap16", 1, 16, False), ("R2_thr1_cap32", 1, 32, False)]


def mel_bank():
    hz = np.linspace(0, SR / 2, NFFT // 2 + 1)
    mel = lambda f: 2595.0 * np.log10(1.0 + f / 700.0)  # noqa: E731
    inv = lambda m: 700.0 * (10 ** (m / 2595.0) - 1.0)  # noqa: E731
    pts = inv(np.linspace(mel(20.0), mel(8000.0), NMEL + 2))
    bank = np.zeros((NMEL, len(hz)))
    for i in range(NMEL):
        lo, c, hi = pts[i], pts[i + 1], pts[i + 2]
        bank[i] = np.clip(np.minimum((hz - lo) / (c - lo), (hi - hz) / (hi - c)), 0, None)
    return bank


BANK = mel_bank()
WIN = np.hanning(FRAME + 1)[:-1]            # periodic Hann window


def features(wavs):
    """wavs: (N, 16000) float in [-1, 1] -> (N, 98, 64) int16 quantised log-mel."""
    idx = np.arange(STEPS)[:, None] * HOP + np.arange(FRAME)[None, :]
    out = np.empty((len(wavs), STEPS, NMEL), dtype=np.int16)
    for i in range(0, len(wavs), 256):
        fr = wavs[i:i + 256][:, idx] * WIN
        p = np.abs(np.fft.rfft(fr, n=NFFT, axis=-1)) ** 2
        q = np.rint(4.0 * (10.0 * np.log10(p @ BANK.T + 1e-10) + 100.0))
        out[i:i + 256] = np.clip(q, 0, 800).astype(np.int16)
    return out


def read_wav(path):
    with wave.open(path, "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    y = np.zeros(SR)
    y[:min(SR, len(x))] = x[:SR]
    return y


def load(data):
    words = sorted(d for d in os.listdir(data) if os.path.isdir(os.path.join(data, d)) and not d.startswith("_"))
    rd = lambda f: set(open(os.path.join(data, f)).read().split())  # noqa: E731
    test, val = sorted(rd("testing_list.txt")), sorted(rd("validation_list.txt"))
    skip = set(test) | set(val)
    train = sorted(os.path.join(w, f) for w in words for f in os.listdir(os.path.join(data, w))
                   if f.endswith(".wav") and os.path.join(w, f) not in skip)
    return words, train, val, test


def feats_of(data, files):
    out = []
    for i in range(0, len(files), 2048):
        out.append(features(np.stack([read_wav(os.path.join(data, f)) for f in files[i:i + 2048]])))
    return np.concatenate(out)


def run_clip(Q, W4, thr, cap, refresh):
    """One clip, 98 steps, integer arithmetic. Returns Y (98, M), macs (98), bytes (98). Step 0 is a dense step."""
    n = Q.shape[1]
    blk = math.ceil(n / REFRESH)
    Y = np.zeros((len(Q), M), dtype=np.int64)
    macs, byt = np.zeros(len(Q)), np.zeros(len(Q))
    xref = Q[0].astype(np.int64).copy()
    y = W4 @ xref
    Y[0] = y
    macs[0], byt[0] = C.init_cost(n)
    for t in range(1, len(Q)):
        x = Q[t].astype(np.int64)
        if refresh and t % REFRESH == 0:
            y = W4 @ x
            xref = x.copy()
            macs[t], byt[t] = C.init_cost(n)
        else:
            d = x - xref
            if cap is None:
                chosen = np.flatnonzero(np.abs(d) >= thr)
            else:
                r = t % REFRESH
                forced = [j for j in range(r * blk, min(n, (r + 1) * blk)) if d[j] != 0]
                over = np.flatnonzero(np.abs(d) >= thr)
                fset = set(forced)
                cand = [j for j in over[np.argsort(-np.abs(d[over]), kind="stable")] if j not in fset]
                chosen = np.array(forced + cand[:max(0, cap - len(forced))], dtype=np.int64)
            byt[t] = n * B.B_IN + n * B.B_STATE + M * B.B_OUT
            if len(chosen):
                y = y + W4[:, chosen] @ d[chosen]
                xref[chosen] = x[chosen]
                macs[t] = M * len(chosen)
                byt[t] += len(chosen) * M * C.BW4 + M * B.B_OUT + len(chosen) * B.B_STATE
        Y[t] = y
    return Y, macs, byt


def pooled(Y):
    return np.concatenate([Y.mean(axis=-2), Y.max(axis=-2)], axis=-1)


def dense_pooled(Q, W4):
    out = []
    for i in range(0, len(Q), 1024):
        out.append(pooled(Q[i:i + 1024].astype(np.int64) @ W4.T.astype(np.int64)))
    return np.concatenate(out)


def spearman(a, b):
    def rank(v):
        order = np.argsort(v, kind="stable")
        r = np.empty(len(v))
        r[order] = np.arange(len(v), dtype=float)
        for u in np.unique(v):
            m = v == u
            r[m] = r[m].mean()
        return r
    return float(np.corrcoef(rank(np.asarray(a, float)), rank(np.asarray(b, float)))[0, 1])


def train_classifier(F, y, ncls):
    import torch
    torch.manual_seed(0)
    mu, sd = F.mean(0), F.std(0) + 1e-9
    Xt = torch.tensor((F - mu) / sd, dtype=torch.float32)
    yt = torch.tensor(y)
    lin = torch.nn.Linear(F.shape[1], ncls)
    opt = torch.optim.Adam(lin.parameters(), lr=0.01)
    for _ in range(300):
        opt.zero_grad()
        loss = torch.nn.functional.cross_entropy(lin(Xt), yt) + 1e-3 * (lin.weight ** 2).sum()
        loss.backward()
        opt.step()

    def predict(G):
        with torch.no_grad():
            return lin(torch.tensor((G - mu) / sd, dtype=torch.float32)).argmax(1).numpy()
    return predict


def main(data):
    words, train, val, test = load(data)
    lab = {w: i for i, w in enumerate(words)}
    lab_of = lambda fs: np.array([lab[f.split("/")[0]] for f in fs])  # noqa: E731
    print("words %d train %d val %d test %d" % (len(words), len(train), len(val), len(test)))
    W4 = B.int4(B.weights(64))
    Qtr, Qva, Qte = feats_of(data, train), feats_of(data, val), feats_of(data, test)
    ytr, yva, yte = lab_of(train), lab_of(val), lab_of(test)
    predict = train_classifier(dense_pooled(Qtr, W4), ytr, len(words))
    acc_full = float((predict(dense_pooled(Qte, W4)) == yte).mean())
    acc_val = float((predict(dense_pooled(Qva, W4)) == yva).mean())
    perm = np.random.default_rng(PERM_SEED).permutation(len(test))[:SUBSET]
    permtr = np.random.default_rng(PERM_SEED).permutation(len(train))[:SCALE_CLIPS]
    Yd_tr = Qtr[permtr].astype(np.int64) @ W4.T.astype(np.int64)
    S = float(np.median((Yd_tr.max(axis=1) - Yd_tr.min(axis=1)).max(axis=1)))
    Q = Qte[perm]
    y = yte[perm]
    n = Q.shape[2]
    dense_macs, dense_bytes = float(M * n), float(n * B.B_IN + M * n * C.BW4 + M * B.B_OUT)
    Y0 = Q.astype(np.int64) @ W4.T.astype(np.int64)
    ok0 = predict(pooled(Y0)) == y
    rows = [dict(operator="R0_dense_int4", thr="", cap="", n_clips=SUBSET, acc=float(ok0.mean()), acc_full_test=acc_full,
                 acc_val=acc_val, S=S)]
    for name, thr, cap, refresh in OPERATORS:
        errs, macs_t, byt_t, wm, wb, preds, exact = [], 0.0, 0.0, 0.0, 0.0, [], True
        for c in range(SUBSET):
            Y, macs, byt = run_clip(Q[c], W4, thr, cap, refresh)
            errs.append(np.max(np.abs(Y - Y0[c]), axis=1) / S)
            exact &= bool(np.array_equal(Y, Y0[c]))
            macs_t += macs.sum()
            byt_t += byt.sum()
            wm, wb = max(wm, macs[1:].max()), max(wb, byt[1:].max())
            preds.append(pooled(Y))
        err = np.concatenate(errs)
        ok = predict(np.stack(preds)) == y
        diff = ok0.astype(float) - ok.astype(float)
        se = diff.std(ddof=1) / math.sqrt(SUBSET)
        drop, hi = 100.0 * diff.mean(), 100.0 * (diff.mean() + 1.96 * se)
        tol = hi <= TOL_PP
        frac_m, frac_b = macs_t / (dense_macs * STEPS * SUBSET), byt_t / (dense_bytes * STEPS * SUBSET)
        worst_m, worst_b = wm / dense_macs, wb / dense_bytes
        win = tol and frac_m <= WIN_FRAC and frac_b <= WIN_FRAC and (cap is None or (worst_m <= WIN_WORST and worst_b <= 1.0))
        rows.append(dict(operator=name, thr=thr, cap=cap if cap else "", n_clips=SUBSET, acc=float(ok.mean()),
                         acc_full_test=acc_full, acc_val=acc_val, S=S, err_mean=float(err.mean()),
                         err_p99=float(np.percentile(err, 99)), macs_rel0=frac_m, bytes_rel0=frac_b,
                         worst_macs_frac=worst_m, worst_bytes_rel0=worst_b, drop_pp=drop, drop_hi_pp=hi,
                         within_tol=int(tol), wins=int(win), bit_exact=int(exact),
                         same_pred=int((predict(np.stack(preds)) == predict(pooled(Y0))).all())))
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rows[-1].items()})
    ops = [r for r in rows[1:]]
    rho = spearman([r["err_mean"] for r in ops], [r["drop_pp"] for r in ops])
    for r in rows:
        r["spearman_err_vs_drop"] = rho
    cols = ["operator", "thr", "cap", "n_clips", "acc", "acc_full_test", "acc_val", "S", "err_mean", "err_p99", "macs_rel0",
            "bytes_rel0", "worst_macs_frac", "worst_bytes_rel0", "drop_pp", "drop_hi_pp", "within_tol", "wins",
            "bit_exact", "same_pred", "spearman_err_vs_drop"]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (("%.6g" % v) if isinstance(v, float) else v) for k, v in r.items() if k in cols})
    print("spearman", rho, "acc_full", acc_full, "acc_val", acc_val, "S", S)


def selftest():
    rng = np.random.default_rng(0)
    Q = rng.integers(0, 800, size=(STEPS, 64)).astype(np.int16)
    W4 = B.int4(B.weights(64))
    Y0 = Q.astype(np.int64) @ W4.T.astype(np.int64)
    Y, macs, _ = run_clip(Q, W4, 1, None, False)
    assert np.array_equal(Y, Y0), "exact delta must be bit-exact"
    assert macs[1:].max() <= M * 64
    Y, macs, _ = run_clip(Q, W4, 2, 8, False)
    assert macs[1:].max() <= M * 8
    f = features(np.zeros((2, SR)))
    assert f.shape == (2, STEPS, NMEL) and f.min() == 0
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--data" in sys.argv:
        main(sys.argv[sys.argv.index("--data") + 1])
    else:
        print(__doc__)
