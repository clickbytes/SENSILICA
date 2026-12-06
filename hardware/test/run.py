#!/usr/bin/env python3
"""Differential check of the three implementations of the I-0002 operators (level L3 for the RTL part, D-0004).

    python hardware/test/run.py            run everything; exit 1 on the first disagreement

1. C reference dense  == numpy dense, bit for bit
2. C reference exact delta == C reference dense, bit for bit
3. C reference thresholded delta == analysis/i0002_delta_bench.py (outputs and counted MACs)
4. RTL (Verilator, cocotb) == C reference, every step, for exact and thresholded delta
Needs gcc, verilator and cocotb (docs/TOOLCHAIN.md). Writes only under hardware/build/ (not committed).
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(ROOT, "hardware", "build")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import vectors  # noqa: E402
import i0002_delta_bench as B  # noqa: E402


def c_run(exe, vec, mode, thr, refresh):
    with open(vec) as f:
        out = subprocess.run([exe, mode, str(thr), str(refresh)], stdin=f, capture_output=True, text=True, check=True).stdout
    lines = out.strip().splitlines()
    macs = int(lines[-1].split()[1])
    return np.array([list(map(int, l.split())) for l in lines[:-1]], dtype=np.int64), macs, out


def main():
    os.makedirs(BUILD, exist_ok=True)
    exe = os.path.join(BUILD, "delta_ref")
    subprocess.run(["gcc", "-std=c99", "-Wall", "-Wextra", "-Werror", "-O2", "-o", exe,
                    os.path.join(ROOT, "hardware", "ref", "delta_ref.c")], check=True)
    vec = os.path.join(BUILD, "vectors.txt")
    X, W = vectors.write(vec)
    T = X.shape[0]
    B.T = T                                          # the bench reads T as a module constant

    dense, dmacs, _ = c_run(exe, vec, "dense", 1, 0)
    assert np.array_equal(dense, X @ W.T), "1: C dense differs from numpy"
    exact, emacs, _ = c_run(exe, vec, "delta", 1, 0)
    assert np.array_equal(exact, dense), "2: C exact delta is not bit-identical to C dense"
    thr_y, tmacs, _ = c_run(exe, vec, "delta", 2, B.REFRESH)
    Yb, macs_b, _, _ = B.run_delta(X, W, 2, B.REFRESH)
    assert np.array_equal(thr_y, Yb), "3: C thresholded delta differs from the Python bench"
    assert tmacs == int(macs_b.sum()), "3: counted MACs differ (C %d, bench %d)" % (tmacs, macs_b.sum())
    print("C reference: dense=numpy, exact delta=dense, thresholded delta=bench (outputs and %d MACs): ok" % tmacs)
    print("counted MACs over %d steps: dense %d, exact delta %d, thresholded %d" % (T, dmacs, emacs, tmacs))

    from cocotb_tools.runner import get_results, get_runner
    for label, thr, refresh in (("exact", 1, 0), ("thresholded", 2, B.REFRESH)):
        _, _, text = c_run(exe, vec, "delta", thr, refresh)
        ref = os.path.join(BUILD, "ref_%s.txt" % label)
        open(ref, "w").write(text)
        env = dict(VECTORS=vec, REF_OUT=ref, THR=str(thr), REFRESH=str(refresh))
        os.environ.update(env)
        runner = get_runner("verilator")
        bdir = os.path.join(BUILD, "sim_" + label)
        runner.build(sources=[os.path.join(ROOT, "hardware", "rtl", "delta_engine.sv")], hdl_toplevel="delta_engine",
                     parameters={"M": B.M, "N": B.N_IN["audio"]}, build_dir=bdir, always=True,
                     build_args=["-Wno-fatal"])
        xml = runner.test(hdl_toplevel="delta_engine", test_module="test_delta_engine", build_dir=bdir,
                          test_dir=HERE)
        total, failed = get_results(xml)
        print("RTL %s delta == C reference: %s (%d test, %d failed)" % (label, "ok" if total and not failed else "FAILED",
                                                                      total, failed))
        if not total or failed:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
