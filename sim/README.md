# The simulator

A digital twin of the sensing robot's data path, built on the counted cost models of `analysis/`. It runs a scenario of seeded
synthetic sensor streams through a block graph (sensors, front end, operator, classifier head, appraisal core, safety supervisor,
actuator) and shows, per block and per flow, the counted MACs and bytes per second over time, for two designs side by side.

```sh
./start.sh            # Linux and macOS; start.ps1 on Windows
python -m sim --no-open --port 8765     # without the supervisor and the browser
```

It creates `.venv` if there is none, installs numpy if it is missing, starts the server on 127.0.0.1 and opens the browser. While it
runs, a change to a file of `sim/` reloads the page, and a change to a `.py` file of `sim/` or `analysis/` restarts the server.

## What it shows and what it does not

**Counted MACs and bytes (L1, D-0004), and a modelled power. No timing, no measurement.** Power is the energy per second of an assumed
45 nm model (decision D-0013, assumptions C-0053 to C-0055, source S-0027): MACs x 0.3 pJ, plus the bytes moved x the energy per byte of the
memory tier that holds them (1.25 pJ up to 8 KB, 2.5 up to 32 KB, 12.5 up to 1 MB, 244 for DRAM), plus the weights touched at their tier or,
if resident, at an assumed 0 pJ. Dynamic energy only: no leakage, clock, control or sensors. The page labels it *assumed model*, lets you edit
the three coefficients (the label then reads *own assumption*), and a conclusion drawn from it names the coefficients it depends on (C-0056).

Every block carries a fidelity label:

| Label | Meaning |
|---|---|
| `counted` | the arithmetic and the counts are those of the earlier iterations (`run_clip`, the byte model of I-0002 and I-0029) |
| `assumed` | a placeholder with constants written in `sim/engine.py`; the RTL of the appraisal core and the supervisor exists but is not simulated in the loop yet |
| `synthetic` | the seeded random-walk input stream of the scenario |

The weight width and residency change only the weight bytes (as in `analysis/i0030_genome.py`); the arithmetic is the int4 operator.

## Layout

| Path | Role |
|---|---|
| `sim/engine.py` | scenario validation, streams, counted cost and modelled power per block and flow, 100 time bins |
| `sim/energy.py` | the assumed energy model: coefficients, memory tiers, label |
| `sim/server.py` | static files, `/api/scenarios`, `/api/run`, `/api/events` (reload channel); standard library only |
| `sim/__main__.py` | `python -m sim`: supervisor with restart, browser |
| `sim/scenarios/*.json` | one scenario each: sensors (inputs, rate, profile), duration, seed, the design under test |
| `sim/web/` | the page: SVG diagram with semantic zoom (L0 overview, L1 pipeline), animated flows, time slider, chart, A/B table |
| `tests/test_sim_*.py` | engine against `run_clip`, determinism, validation, the server, path traversal, the start scripts |

## Adding to it

- **A scenario**: a JSON file in `sim/scenarios/` named after its `id`; unknown keys are refused. `python -m unittest tests.test_sim_engine`.
- **A block or an RTL from an iteration**: register it in `build_graph` and `simulate` with an honest fidelity label, and say in the
  iteration where it was wired in. A block does not become `counted` until its counts agree with an analysis script under a test.
- A deep link: `http://127.0.0.1:8765/?scenario=idle&level=0`; `?noreload` turns the live channel off (screenshots, tests).

## Not yet

Leakage, clock and control power; post-layout or measured power replacing the model (rung by rung, D-0013); the real streams (Hoi!, Speech Commands) as scenarios; the front-end reductions of I-0028; the network
of I-0016, the appraisal core and the supervisor in the loop, with fault injection; the signals level (L3) from RTL simulation.
