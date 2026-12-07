# Gated roadmap

| Stage | Deliverable |
| --- | --- |
| 01 | Research foundation, hypothesis and falsifiers |
| 02 | Typed architecture genome and validity constraints |
| 03 | Reference arithmetic, event/state and memory primitives |
| 04 | Reproducible sensor workloads and real-data manifests |
| 05 | Matched-quality optimized baselines |
| 06 | Cost model and evidence fidelity |
| 07 | Compute family comparison |
| 08 | Event/hybrid, exact versus approximate |
| 09 | Valid candidate generator |
| 10 | Budgeted Pareto and strategy comparison |
| 11 | Bounded dataflow and memory |
| 12 | Bit-exact fixed-point reference |
| 13 | RTL differential verification and fault tests |
| 14 | Logic synthesis and matched timing/area |
| 15 | Gate-level activity and critical blocks |
| 16 | Transistor-level PDK/PVT characterization |
| 17 | Physical flow, STA, DRC/LVS, power and area |
| 18 | Safe FPGA bench and measurements |
| 19 | Audio/video/touch/IMU integration; safety review |
| 20 | Evidence-backed finalist selection |
| 21 | Independent design review and authorized tape-out |
| 22 | Silicon measurement and iteration |

Foundation is documentation only. No implementation stage or physical validation is complete. Future progress = completed gates / fixed roadmap stages, reported separately from effort and empirical validation. Do not change denominator silently.

## Where the work stands against these stages (2026-12-07, after 0.32.0)

This table does not change the denominator above; it says where the existing artefacts sit.

| Stage | State |
| --- | --- |
| 06 cost model | Done as an assumed 45 nm model (D-0013, C-0053 to C-0056), exposed in the simulator (`sim/`). |
| 12 bit-exact reference | `analysis/` operators and the simulator engine agree with the delta RTL (C-0045, C-0046). |
| 13 RTL differential verification | Three separate blocks in `hardware/rtl/`: appraisal core, safety supervisor, delta engine (also a block-RAM variant). Each has a testbench; the supervisor and appraisal core have formal properties. They are not integrated. |
| 14 to 17 synthesis, layout | Not started. `tools/doctor.py` reports yosys, sby, nextpnr, OpenROAD (container), magic, netgen, klayout and ngspice present; no PDK is pinned (T-0009, provisional D-0012). |
| 18 FPGA bench | Not started; no board chosen. The 64 x 1024 delta layer fits an ECP5-25F only with `-nodsp`. |
| 21, 22 | Not started. Needs a decision on the route to silicon (multi-project wafer, FPGA prototype or estimate only); shuttle terms are not known here and must be checked first. |

### Next steps, in order

1. **Top-level RTL.** One module joining the delta engine, appraisal core and supervisor, with an iverilog test that replays a simulator scenario (the simulator as golden model). Blocks then earn the fidelity label `rtl`. Record-bearing, so it is a version (one question, one branch).
2. **First ASIC numbers.** yosys and OpenROAD on SKY130 for the appraisal core and supervisor: area, timing, power from simulated activity. Replaces the assumed energy model by rung 3 of D-0013. Needs T-0009 confirmed and a pinned PDK.
3. **Delta engine without DSP.** Shift-and-add int4 multiplication, to remove the 64 DSP blocks the ECP5 build cannot afford.
4. **Fault injection** into the supervisor in the simulator (simulator stage 2), after step 1.
5. **Route to silicon**: the author's decision. Also open for the author: T-0009 (confirm or change D-0012) and T-0004 (patents, needs a lawyer).

Later, not urgent: real Hoi! and Speech recordings as simulator scenarios, views inside blocks (L2), signals from RTL simulation (L3).
