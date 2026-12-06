# Hardware path: C reference and RTL (T-0006)

A first, small cut of roadmap stages 12 and 13: a bit-exact C99 reference of the I-0002 operators, one SystemVerilog block, and a differential test of the three implementations. It is a path, not a result: no claim rests on it yet, and it measures nothing about energy, timing or area.

| File | What it is |
| --- | --- |
| `ref/delta_ref.c` | integer reference: dense, exact delta, thresholded delta with refresh; also counts executed MACs. No floating point |
| `rtl/delta_engine.sv` | the update array: on each accepted change (column, delta) all M lanes add `W[k][col] * delta` in one cycle. The change detector and the refresh policy are outside it |
| `test/vectors.py` | the shared vectors: audio stream, seed 101, first 300 steps, same weights as `analysis/i0002_delta_bench.py` |
| `test/test_delta_engine.py` | cocotb test: replays the host-side policy against the RTL and compares every lane at every step with the C output |
| `test/run.py` | runs all four checks below |

```sh
python hardware/test/run.py     # needs gcc, verilator, cocotb (the .venv); writes hardware/build/ (not committed)
```

1. C dense equals numpy dense, bit for bit.
2. C exact delta equals C dense, bit for bit.
3. C thresholded delta equals the Python bench (outputs and counted MACs).
4. RTL (Verilator, cocotb) equals the C reference at every step, for exact and thresholded delta.

The test was seen to fail when the adder in the RTL was changed to a subtractor, so a pass is not vacuous.

**What it does not cover.** The change detector, thresholding and refresh scheduling are not in RTL; the weight memory is a register array, not an SRAM; there is no backpressure, no worst-case bound on updates per step (Q-0012), no fault injection and no safety supervisor (D-0006, T-0005); the RTL was simulated, not synthesised. Cycle counts here (one update per cycle, a refresh as N updates) are a property of this block, not a measurement of a design.
