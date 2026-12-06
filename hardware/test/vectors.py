"""Writes the shared test vectors for the reference and the RTL: the audio stream of I-0002 (held-out seed 101),
shortened. Same weights and frames as analysis/i0002_delta_bench.py, so the three implementations are comparable."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "analysis"))
import i0002_delta_bench as B  # noqa: E402

STEPS = 300


def make(kind="audio", seed=101):
    X, _events = B.make_stream(kind, seed, B.SIGMA)
    return X[:STEPS], B.weights(B.N_IN[kind])


def write(path, kind="audio", seed=101):
    X, W = make(kind, seed)
    with open(path, "w") as f:
        f.write("%d %d %d\n" % (X.shape[1], W.shape[0], X.shape[0]))
        for row in W:
            f.write(" ".join(map(str, row)) + "\n")
        for row in X:
            f.write(" ".join(map(str, row)) + "\n")
    return X, W
