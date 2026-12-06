# Research programme

## Origin and preserved branches

PHONIX started as dedicated speech processing: VAD, KWS, streaming phone recognition, articulatory attributes, digital cochlea/filter banks, adaptive precision, CTC/phonetic graph, latent audio tokens and PIP (Phonetic Intermediate Protocol). Full ASR, intent and semantic decoding remain downstream options. Keep PHONIX independently. Prior candidate: 16 kHz mono PCM, 25 ms windows, 10 ms hop, 40 log-Mel features, causal depthwise TCN, INT8. Compare DSP/HMM, CNN, TCN, recurrent, SNN and larger teachers; measure PER, WER, calibration, streaming latency and memory.

AISTHESIS expanded the idea to machine perception. Historical branches (not committed products):

| Branch | Scope |
| --- | --- |
| SYNESTHESIA | Audio-visual association, lip motion, source localization, cross-modal activation |
| TACTIX | Contact, pressure, shear, slip, texture, vibration and temperature primitives |
| SENSUS | Unified sensory compute, routing and state fusion |
| NERVUS | Distributed receptors and local processing, plug-and-play capabilities |
| REFLEX | Bounded local protective reactions; independent safety authority |
| QUALIA | Physical property estimates, calibrated uncertainty, not only object labels |
| SPECTRUM | Thermal, radar, LiDAR, ultrasound, magnetic, electrical, chemical and spectral sensing |
| CORTEX | Active selection of the next measurement |
| SOMA | Proprioception, body model and distinguishing self-caused events |
| VITALIS | Interoception, health and fault detection |
| PROBE | Controlled physical experiments to reduce uncertainty |
| PPU / AISTHESIS-VM | Candidate shared state/event/vector core and bounded simulator |

Exteroception, proprioception and interoception are distinct observation domains. Other modalities remain optional. Unify representations and scheduling only where experiments support it; front ends may stay heterogeneous. SENSE-IR is a candidate representation of timestamped observations, units, frames, uncertainty, source, calibration, freshness, health, events and hypotheses. Separate measured values from inference; silence is not evidence of health. Investigate IEEE 1451/TEDS, I3C, AER, NIR and SensorThings as existing lower-layer precedents.

## Candidate mathematical mechanisms

For linear operators, y(t)=W*x(t)+b, exact arithmetic gives y(t)=y(t-1)+W*(x(t)-x(t-1)). Fixed-point rounding, nonlinear layers, overflow and state refresh must be specified. Compare exact delta with thresholded approximation, periodic refresh and dense fallback. Predictive residual r=y-yhat; state estimation y_i=h_i(x,a)+noise; active sensing may maximize expected information gain minus measured energy/time subject to hard safety constraints. Correlation is not causal proof. Missing sensors, drift and rare transients are first-class workloads.

Earlier discussion reported a synthetic tactile-event simulation, but source, seed and output are not present in this repository. Historical values (including reductions in transmissions, model MAC counts and illustrative micro-watt targets) are not registered measurements and must be reproduced or discarded before citation as evidence.

## Architecture-neutral search
Compare scalar CPU (RISC-V/MCU), DSP, SIMD/vector, miniGPU/SIMT, NPU/systolic, ISP/VPU, SNN, CGRA, fixed-function, near-memory/PIM, mixed-signal and heterogeneous candidates. FPGA is a realization/prototype technology, not an equivalent compute abstraction; ASIC may implement any of these. Explore whole system, front ends, algorithms, ISA/control, microarchitecture, memory/dataflow, arithmetic, logic cells, transistor circuits and fabrication. Build candidate genomes using typed ALU, MAC, shift, compare, LUT, registers, FIFO, SRAM, DMA, routers, timers and interfaces; validate topology, capacities, backpressure, timing and constraints.

Exploratory parameters: 1–64 lanes, 8–512 KiB local memory, INT4/8/16/32 and mixed precision, dense/sparse/event/delta/predictive schedules, multiple bank/topology/clock configurations. Do not treat the Cartesian product as valid designs. Study fixed function versus microcode or small RISC-V; the PPU (event router, vector engine, state memory, fusion/query) is not selected. Use exhaustive search for small spaces; random baseline, evolutionary multi-objective search, Bayesian optimization and surrogate models under equal budgets. Keep all non-dominated candidates, including existing architectures. Compare full cost including scheduling, SRAM traffic, refresh, sparse indexing, front-end, I/O, idle power and wake-up.

## Workstation and path to silicon
CPU model unspecified, 128 GB host RAM, RTX 3070 Ti (8 GB VRAM desktop specification; verify installed device). Use GPU for training and algorithm experiments; CPU for C/C++ reference, functional/cycle simulation, RTL and synthesis. No physical power inference from GPU timing. Python/PyTorch exploration, C99 fixed-point golden model, optional C# visualizer, SystemVerilog, Verilator/cocotb, Yosys and FPGA. Investigate Chipyard/PULP/gem5/Vortex/Gemmini, Timeloop/Accelergy, MAESTRO, ZigZag, ESP, OpenROAD/LibreLane, ngspice and KLayout as appropriate. Pin versions and licenses; the tools, their status and the pins are kept in [TOOLCHAIN.md](TOOLCHAIN.md). Explore SKY130, IHP SG13G2 and GF180MCU with real libraries and available memory macros; transistor-level optimization only for critical cells, using characterized models, PVT, load, DRC/LVS and extraction. Compare area/energy/timing under comparable technology and assumptions. Tape-out requires verified design and separate budget/approval.

## Integration
Initial benign bench: MEMS microphone PCM/I2S or PDM; grayscale camera via parallel or external bridge; force/pressure/vibration sensor via ADC/SPI; optional IMU via SPI/I2C, thermal sensor and ToF. Camera CSI-2 needs suitable PHY/bridge. Use shared clock/time mapping, bounded DMA/FIFO, data integrity, model storage and host adapter. Safety supervisor and actuator limits independent, per LIFE. First silicon may be a small validated computation/event block rather than complete SoC. No human-contact robot is authorized.
