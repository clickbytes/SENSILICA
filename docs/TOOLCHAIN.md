# Toolchain

What the programme uses, what it intends to use, and what is not yet chosen. Decision: [D-0005](../decisions/D-0005.md). Check the machine with `python tools/doctor.py` (add `--stage N` for one gate). The list in `tools/doctor.py` and the tables here state the same thing and are changed together; `tests/test_doctor.py` fails if a tool is probed but not documented.

**Status words.** *installed*: present on the reference workstation on the date given. *planned*: intended, not installed. *option*: one of several, not chosen (see [T-0009](../tasks/T-0009.md)). **Pin** is the version, and the image digest or commit when built from source; it is empty until the tool produces a result, and a result is never recorded before its pin is (D-0005, D-0004).

## What the programme does without installing anything

The record framework (`build.py`, `research.py`, `init.py`, `tools/`) runs on the Python 3.10+ standard library and `git`. `pandoc` is needed only to typeset `build/paper.md`; without it `tools/render.py` cannot make the PDF. Nothing below is required to read, record or validate.

The commands in these documents say `python`. Some systems have only `python3` (the reference workstation is one); make an alias or a symlink, or read `python` as `python3`. The commit gate (`tools/hooks/pre-commit`) already falls back to `python3`.

## By roadmap stage

Stage numbers are those of [ROADMAP.md](ROADMAP.md). Fidelity levels L0 to L6 are those of [BENCHMARKS.md](BENCHMARKS.md).

| Stages | Fidelity | Purpose | Tools | Status |
| --- | --- | --- | --- | --- |
| 1 to 3 | L0 | records, hypothesis, cost models on paper | `python3`, `python`, `git`, `pandoc` | installed |
| 4 to 6 | L1 | workloads, baselines, cost model, executed functional simulation | `numpy`, `scipy`, `matplotlib`, `pandas`, `torch`, `onnx`, `uv`, `pytest`, `ruff` | installed (`torch` is the CPU build; GPU work is for a separate machine) |
| 7 to 11 | L1 to L2 | compute-family comparison, search, calibrated cycle model | the above, plus a cycle-level simulator and a dataflow and memory cost model (candidates in [COMPETITION.md](COMPETITION.md): Timeloop/Accelergy, MAESTRO, ZigZag, gem5) | option, none chosen |
| 12 | L1 | bit-exact fixed-point C reference | `gcc`, `make`, `cmake` | installed |
| 13 | L3 | RTL simulation, differential check against the C reference, fault injection | `verilator`, `iverilog`, `cocotb`, `gtkwave` | installed |
| 14 to 15 | L3 | logic synthesis, matched timing and area, gate-level activity, formal checks of the supervisor | `yosys`, `sby`, `docker` | installed (`sby` built from the release tag v0.71 into `~/.local`, solver z3) |
| 16 | L4 | transistor-level PDK and PVT characterisation | `ngspice`, and a PDK | `ngspice` installed; PDK is an option |
| 17 | L4 | physical flow, STA, DRC, LVS, power and area | `openroad` (or LibreLane around it), `klayout`, `magic`, `netgen` | installed (`magic` built from tag 8.3.710 into `~/.local`; OpenROAD from a container image pinned by digest) |
| 18 | L5 | safe FPGA bench | `nextpnr-ice40`, `nextpnr-ecp5` (open flow) or a vendor tool | the open tools are installed; the choice is an option; board waits for [T-0007](../tasks/T-0007.md) |
| 19 to 20 | L5 | sensor integration, safety review, finalist selection | bench instruments, to be listed with T-0007 | not chosen |
| 21 to 22 | L6 | authorised tape-out, silicon measurement | foundry or shuttle flow | not chosen; needs independent design review |

A tool is not a compute family: GPU timing, FPGA measurement and silicon measurement are different observations and are recorded separately (D-0004).

## Reference workstation

Facts, not requirements. Observed on 2026-12-06 with `python tools/doctor.py` and `uname`, and to be re-observed when it changes.

| Item | Observed |
| --- | --- |
| OS | Debian GNU/Linux, kernel 6.12 (amd64) |
| Python | 3.13.5; `python` provided by `python-is-python3`; the project environment is `.venv` (not committed), made with `--system-site-packages` |
| C and build | gcc 14.2, GNU Make 4.4, CMake 3.31 |
| Python packages | numpy 2.2.4, scipy 1.15.3, matplotlib 3.10.1 (system); pandas 3.1.2, cocotb 2.1.0, ruff 0.17.6, uv 0.13.13 (`.venv`) |
| Containers | Docker 26.1 |
| GPU | none, and none needed here. GPU training is for a separate machine the author will provide; its specification is recorded when it is first used. [RESEARCH.md](RESEARCH.md) mentions an RTX 3070 Ti as a desktop specification, not as a fact about this machine |

Installed on 2026-12-06 (see Pins). Nothing in the doctor's list is absent. No PDK is installed: that waits for T-0009.

## Packaging: native or container (option, T-0009)

| | Native | Container with a pinned image digest |
| --- | --- | --- |
| Reproducibility | drifts between machines and updates | the digest is the pin |
| Speed and convenience | best | an extra layer; waveform and layout viewers need display forwarding |
| Cost to set up | one package list per distribution | an image recipe kept in the repository |

Until T-0009 decides, a result produced with a natively installed tool records its exact version; a result produced in a container records the image digest.

## Python environment

`pyproject.toml` lists `numpy>=2.0`, which the I-0002 analysis needs, and the CI installs it; nothing else is declared yet, and nothing is locked. When an analysis needs another package: add it to `pyproject.toml`, create the lockfile (`uv lock`, then `uv sync --locked`; where `uv` is not installed, `python3 -m venv .venv && .venv/bin/pip install -e .` with the versions quoted in the iteration), and commit the lockfile. The framework itself must stay on the standard library.

## Licences

The open EDA tools above are under open licences, but PDKs and vendor tools have their own terms, and some forbid publishing results or redistributing files. [T-0004](../tasks/T-0004.md) audits them before a tool or PDK is adopted; no choice in this file is a licence review.

## Pins

| Tool | Pin | Used for (iteration or record) |
| --- | --- | --- |
| verilator | 5.032-1 (Debian apt) | `hardware/test/run.py` (simulation only, no result recorded) |
| iverilog | 12.0-2 (Debian apt) | none yet |
| yosys | 0.52-2 (Debian apt) | `hardware/rtl` generic synthesis smoke test and sby (no result recorded) |
| gtkwave | 3.3.121-1 (Debian apt) | none yet |
| ngspice | 44.2+ds-1 (Debian apt) | none yet |
| klayout | 0.30.0-1 (Debian apt) | none yet |
| netgen | 6.2.2501+dfsg1-12 (Debian apt) | none yet |
| nextpnr-ecp5 | 0.7-1 (Debian apt) | I-0026 (`analysis/i0026_bram_fit.py`, place-and-route on the LFE5U-25F) |
| nextpnr-ice40 | 0.7-1 (Debian apt) | none yet |
| pandoc | 3.1.11.1+ds-2 (Debian apt) | none yet |
| cocotb | 2.1.0 (`.venv`) | `hardware/test/run.py` (simulation only, no result recorded) |
| pandas | 3.1.2 (`.venv`) | I-0010 (`analysis/i0010_hoi_touch.py`, reading the force files) |
| Pillow | 11.1.0 (`.venv`) | I-0011 (`analysis/i0011_hoi_digit.py`, decoding the DIGIT frames) |
| ruff, uv | 0.17.6, 0.13.13 (`.venv`) | none yet |
| numpy, scipy, matplotlib | 2.2.4, 1.15.3, 3.10.1 (system) | I-0002 (`analysis/i0002_delta_bench.py`) |
| torch | 2.15.0+cpu (`.venv`) | I-0007 (`analysis/i0007_speech_commands.py`, the classifier), I-0015 and I-0016 (training) |
| onnx | 1.23.2 (`.venv`) | none yet |
| sby | v0.71, built from the git tag into `~/.local`, with z3 4.x from apt | `hardware/rtl/safety_supervisor.sby` (formal run, no result recorded) |
| magic | 8.3.710, built from the git tag into `~/.local` | none yet |
| openroad | `openroad/orfs@sha256:3f81fd68d5041cdd5d61b70b7f2ced9f48952f2b33d0061f8e6cc56c769f6090`, OpenROAD 26Q4-2853-g93e80ffb10 | none yet |

A row is a pin only for what produces a result: those "none yet" are installed versions, to be quoted in the iteration that first uses them. The Python packages are not yet locked (`uv lock` once `pyproject.toml` lists dependencies).
