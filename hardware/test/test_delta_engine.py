"""cocotb test of rtl/delta_engine.sv against the C reference. Configured by environment variables set in run.py:
VECTORS (file), REF_OUT (the C reference output for the same mode), THR, REFRESH."""
import os

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge


def read_vectors(path):
    with open(path) as f:
        n, m, steps = map(int, f.readline().split())
        W = [list(map(int, f.readline().split())) for _ in range(m)]
        X = [list(map(int, f.readline().split())) for _ in range(steps)]
    return n, m, W, X


def read_ref(path):
    rows, macs = [], None
    with open(path) as f:
        for line in f:
            if line.startswith("macs"):
                macs = int(line.split()[1])
            else:
                rows.append(list(map(int, line.split())))
    return rows, macs


@cocotb.test()
async def matches_reference(dut):
    n, m, W, X = read_vectors(os.environ["VECTORS"])
    ref, ref_macs = read_ref(os.environ["REF_OUT"])
    thr, refresh = int(os.environ["THR"]), int(os.environ["REFRESH"])
    assert int(dut.M.value) == m and int(dut.N.value) == n

    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.rst.value, dut.w_we.value, dut.upd_valid.value = 1, 0, 0
    await RisingEdge(dut.clk)
    for k in range(m):                      # load weights, one per cycle
        for j in range(n):
            dut.w_we.value, dut.w_row.value, dut.w_col.value, dut.w_data.value = 1, k, j, W[k][j]
            await RisingEdge(dut.clk)
    dut.w_we.value = 0

    async def column(j, d):
        dut.upd_valid.value, dut.upd_col.value, dut.upd_delta.value = 1, j, d
        await RisingEdge(dut.clk)
        dut.upd_valid.value = 0

    async def clear():
        dut.rst.value = 1
        await RisingEdge(dut.clk)
        dut.rst.value = 0

    xref = list(X[0])
    macs = 0
    for t, x in enumerate(X):
        if t == 0 or (refresh and t % refresh == 0):
            await clear()                   # a dense pass through the same array: y = sum_j W[:,j] x[j]
            for j in range(n):
                await column(j, x[j])
            xref, macs = list(x), macs + m * n
        else:
            for j in range(n):
                d = x[j] - xref[j]
                if abs(d) >= thr:
                    await column(j, d)
                    xref[j] = x[j]
                    macs += m
        await RisingEdge(dut.clk)           # let the last accumulation settle
        flat = int(dut.y.value)                 # y is a packed array: lane k is bits [32k+31:32k]
        got = [((flat >> (32 * k)) & 0xFFFFFFFF) - (1 << 32) * (((flat >> (32 * k + 31)) & 1)) for k in range(m)]
        assert got == ref[t], "step %d: RTL and C reference differ at lane %d" % (t, next(k for k in range(m) if got[k] != ref[t][k]))
    assert macs == ref_macs, "counted MACs differ: RTL %d, C %d" % (macs, ref_macs)
