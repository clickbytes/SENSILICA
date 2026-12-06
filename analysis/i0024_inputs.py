#!/usr/bin/env python3
"""I-0024 (T-0011): fix the real inputs by SHA-256 and build the verdict table of C-0009, C-0011 and C-0012 on real recordings.

    python analysis/i0024_inputs.py --register --hoi DIR [--speech TARBALL]   list the files in data/inputs.tsv (idempotent)
    python analysis/i0024_inputs.py --verify --hoi DIR [--speech TARBALL]     recompute and compare with data/inputs.tsv
    python analysis/i0024_inputs.py --verdicts                                write analysis/results/i0024_summary.csv

The data are not in the repository (data/README.md). The verdicts read only saved tables, so they need no data and no torch.
"""
import csv
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TSV = os.path.join(ROOT, "data", "inputs.tsv")
OUT = os.path.join(HERE, "results", "i0024_summary.csv")
SPEECH_SOURCE, HOI_SOURCE, DATE = "S-0017", "S-0025", "2026-12-06"
RES = os.path.join(HERE, "results")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def listing(hoi, speech):
    rows = []
    if speech:
        rows.append(("speech_commands_v0.02.tar.gz", SPEECH_SOURCE, DATE, os.path.getsize(speech), sha256(speech)))
    for dirpath, _, names in sorted(os.walk(hoi)):
        for n in sorted(names):
            p = os.path.join(dirpath, n)
            rows.append(("hoi/" + os.path.relpath(p, hoi).replace(os.sep, "/"), HOI_SOURCE, DATE, os.path.getsize(p), sha256(p)))
    return rows


def read_tsv():
    with open(TSV, encoding="utf-8") as f:
        head = [ln for ln in f if ln.startswith("#")]
    with open(TSV, encoding="utf-8") as f:
        rows = [ln.rstrip("\n").split("\t") for ln in f if ln.strip() and not ln.startswith("#")]
    return head, rows


def register(hoi, speech):
    head, _ = read_tsv()
    rows = listing(hoi, speech)
    with open(TSV, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(head)
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")
    print("registered", len(rows))


def verify(hoi, speech):
    _, rows = read_tsv()
    bad = []
    for path, _s, _d, size, digest in rows:
        local = speech if path.startswith("speech_") else os.path.join(hoi, path[len("hoi/"):])
        if local is None or not os.path.exists(local) or os.path.getsize(local) != int(size) or sha256(local) != digest:
            bad.append(path)
    print("checked", len(rows), "differing", len(bad))
    return bad


def table(name, key):
    with open(os.path.join(RES, name), newline="", encoding="utf-8") as f:
        return {(r.get("task", ""), r["operator"]): r for r in csv.DictReader(f)}


def verdicts():
    audio, nets = table("i0007_summary.csv", None), table("i0013_summary.csv", None)
    rows = []
    for task, t, key in (("audio", audio, ""), ("touch", nets, "touch"), ("vision_digit", nets, "digit")):
        x, r1 = t[(key, "X_exact")], t[(key, "R1_thr2_refresh64")]
        rows.append(dict(task=task, exact_macs=float(x["macs_rel0"]), exact_bytes=float(x["bytes_rel0"]),
                         r1_macs=float(r1["macs_rel0"]), r1_bytes=float(r1["bytes_rel0"]),
                         dense_int4_bytes=1.0, claim_c9_r1_macs="0.038-0.069", claim_c9_r1_bytes="0.19-0.35",
                         claim_c11_exact_macs_noisefree="0.002-0.076", claim_c11_exact_macs_noisy="0.67-0.69",
                         claim_c12_exact_bytes="0.50-0.67", claim_c12_dense_int4_bytes="0.54-0.58"))
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.6g" % v) if isinstance(v, float) else v) for k, v in r.items()})
    for r in rows:
        print(r["task"], round(r["exact_macs"], 3), round(r["exact_bytes"], 3), round(r["r1_macs"], 3), round(r["r1_bytes"], 3))


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


if __name__ == "__main__":
    if "--register" in sys.argv:
        register(arg("--hoi"), arg("--speech"))
    elif "--verify" in sys.argv:
        sys.exit(1 if verify(arg("--hoi"), arg("--speech")) else 0)
    elif "--verdicts" in sys.argv:
        verdicts()
    else:
        print(__doc__)
