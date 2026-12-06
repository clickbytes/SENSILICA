# SENSILICA: the hypothesis

**Version:** 0.11.0

**Status:** a research programme, not a confirmed theory. Unpublished and not peer reviewed.

## Statement

SENSILICA investigates whether systematic, hierarchical hardware-software co-design can discover a manufacturable, non-dominated sensory computing architecture for audio, vision and tactile sensing at matched task quality, latency and safety. CPU, DSP, miniGPU, NPU, event-driven, neuromorphic, fixed-function, near-memory, mixed-signal and hybrid designs compete; no architecture is predetermined. Temporal redundancy, local state, prediction and selective activation are candidate mechanisms, not mandatory features. The primary comparison is against strong optimized references on a declared workload envelope, including data movement and full-system energy.

## What is assumed

C-0001 is a working assumption, not a measured result. Hardware targets and benchmark tolerances in the research plan are provisional until pre-registered. Safety is a normative eligibility gate (D-0003), not a claim that the prototype is safe.

## What would refute it

Within a pre-registered search budget and workload envelope, if no eligible candidate improves any cost dimension without being dominated by a strong matched baseline, the operational hypothesis fails. A failed search is not a proof over all physically possible circuits. Individual mechanisms have separate falsifiers in claims. A failure of safety or required rare-event detection excludes that candidate rather than being traded for efficiency.

## What is meant by the words

A sensory architecture is the combination of sensing interfaces, algorithms, numerical representation, compute, state, memory, communication and physical implementation. Manufacturable means a candidate compatible with a specified PDK and design rules, verified timing and physical checks, and a feasible integration plan; fabrication and silicon measurements are further gates. Non-dominated refers to Pareto comparison at equal eligibility criteria. See [research programme](docs/RESEARCH.md) and [LIFE](SAFETY.md).

## What remains

1. Q-0002: establish the first controlled benchmark.
2. Q-0003: validate event semantics and faults.
3. Q-0004: compare competing hardware families.
4. Q-0005: test sharing and fusion.
5. Q-0006: active perception.
6. Q-0007: independent safety boundary (mandatory before actuation).
7. Q-0008: bit-exact bounded implementation.
8. Q-0009: physical viability.
9. Q-0010: sensor prototype.
