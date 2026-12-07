# Hardware path: C reference and RTL (T-0006)

A first, small cut of roadmap stages 12 and 13: a bit-exact C99 reference of the I-0002 operators, one SystemVerilog block, and a differential test of the three implementations. It is a path, not a result: no claim rests on it yet, and it measures nothing about energy, timing or area.

| File | What it is |
| --- | --- |
| `ref/delta_ref.c` | integer reference: dense, exact delta, thresholded delta with refresh; also counts executed MACs. No floating point |
| `rtl/delta_engine.sv` | the update array: on each accepted change (column, delta) all M lanes add `W[k][col] * delta` in one cycle. The change detector and the refresh policy are outside it |
| `test/vectors.py` | the shared vectors: audio stream, seed 101, first 300 steps, same weights as `analysis/i0002_delta_bench.py` |
| `test/test_delta_engine.py` | cocotb test: replays the host-side policy against the RTL and compares every lane at every step with the C output |
| `test/run.py` | runs all four checks below |
| `rtl/safety_supervisor.sv`, `.sby` | the first cut of the independent actuation supervisor (T-0005), with its formal properties |

```sh
python hardware/test/run.py     # needs gcc, verilator, cocotb (the .venv); writes hardware/build/ (not committed)
```

1. C dense equals numpy dense, bit for bit.
2. C exact delta equals C dense, bit for bit.
3. C thresholded delta equals the Python bench (outputs and counted MACs).
4. RTL (Verilator, cocotb) equals the C reference at every step, for exact and thresholded delta.

The test was seen to fail when the adder in the RTL was changed to a subtractor, so a pass is not vacuous.

**What it does not cover.** The change detector, thresholding and refresh scheduling are not in RTL; the weight memory is a register array, not an SRAM; there is no backpressure, no worst-case bound on updates per step (Q-0012), no fault injection and no safety supervisor (D-0006, T-0005); the RTL was simulated, not synthesised. Cycle counts here (one update per cycle, a refresh as N updates) are a property of this block, not a measurement of a design.

## The supervisor (T-0005, C-0008)

`rtl/safety_supervisor.sv` sees only a numeric request and a heartbeat. A request over the limit is never passed on and latches the safe state; a heartbeat missing for `HB_TIMEOUT` cycles latches it; leaving it needs a restart held for `RESTART_GOOD` good cycles. Six properties are checked with SymbiYosys (bounded model check to depth 40 and k-induction, engine z3; `sby -f hardware/rtl/safety_supervisor.sby`, or `python -m unittest tests.test_supervisor_formal`): the output never exceeds the limit, the safe state outputs the safe value, an over-limit request and a silent heartbeat each enter it, it is not left without a restart request, nor in the first cycle of one. They pass, and three deliberate faults (timeout late, limit moved, one-cycle restart) are each refuted, so the properties are not vacuous.

The formal run found a real fault in the first draft: a SystemVerilog size cast such as `W'(LIMIT)` is unsigned, which made every limit comparison unsigned. It is now a signed constant, with a comment saying why.

**What it does not cover.** The fault model is only "a bad request, a silent heartbeat, a restart", over one signal; there is no clock fault, no reset-during-operation analysis, no common-cause analysis, no physical hazard analysis (HAZARDS.md), no actuator model and no timing. Whether `SAFE_VALUE = 0` is a safe state depends on the application (SAFETY.md section 3). It is the RTL model that was checked, not a fabricated or synthesised device. C-0008 stays open: no claim is recorded, and an iteration with a pre-registered fault model is needed to record one.

## The appraisal core (Q-0023, C-0038)

`rtl/appraisal_core.sv` is the interface of D-0008 as RTL: three bounded integer states, a pinned safety group and a non-safety group, three outputs per group from finite sets, a read-only fault input and no other output. `test/tb_appraisal_core.sv` replays shared vectors; `rtl/appraisal_core.sby` holds four properties (safety group at its finest setting, frame group at the finest setting while fault is high, outputs in their sets, states bounded, and the finest setting in the cycle after a reset, D-0010), proved by k-induction for unconstrained inputs. `python -m unittest tests.test_appraisal_rtl` runs the equality check against `analysis/appraisal_core_ref.py`, the proof and three mutants that must be refuted (it needs iverilog, sby, yosys and z3 and skips without them).

**What it does not cover.** No clock or reset fault, no timing, no weight-update array, no physical attacker (D-0006); 509 generic cells in Yosys, no library, no area, no power.

## The block-RAM delta engine (Q-0008, C-0045, C-0046)

`rtl/delta_engine_bram.sv` keeps the int4 weight indices of an M by N operator in a memory read one column per update (a block RAM on ECP5), adds weight x delta into M 24-bit accumulators, one update per cycle with two cycles of latency, and reads a result through a lane index. `test/tb_delta_engine_bram.sv` and `python -m unittest tests.test_delta_engine_bram` compare it with numpy at 8 by 16 and 64 by 1024 (iverilog). `python analysis/i0026_bram_fit.py` runs `synth_ecp5` and `nextpnr-ecp5` (LFE5U-25F): 15 DP16KD, and place-and-route completes only with the multipliers in LUTs (`-nodsp`), 16,703 of 24,288 LUT4; the default mapping needs 64 DSP blocks against 28.

**What it does not cover.** No timing constraint (the frequency nextpnr prints is not a result), no power, no second layer or change detector, no board, no ASIC memory.

## Synthesis smoke test (stage 14 preview, not a result)

`yosys -p "read_verilog -sv rtl/safety_supervisor.sv; synth -top safety_supervisor; stat"` reads and synthesises the supervisor (110 generic cells in Yosys 0.52). `delta_engine` with `M=8, N=16` also synthesises (about 12 000 generic cells, mostly the weight register array that an SRAM would replace). These are generic-cell counts: no library, no timing, no area, no power.
