# SENSILICA: the hypothesis

**Version:** 0.1.0

**Status:** research programme, not confirmed or peer reviewed.

## Statement

Systematic hierarchical hardware-software co-design can discover a manufacturable, non-dominated sensory computing architecture for audio, vision and touch at matched task quality, latency and safety, relative to strong optimized baselines within a pre-registered workload envelope and search budget. CPU, DSP, miniGPU, NPU, event-driven, neuromorphic, fixed-function, near-memory, mixed-signal and hybrid architectures compete. Temporal redundancy, local state, prediction and selective activation are candidate mechanisms, not mandatory features.

## What is assumed

Representative sensory workloads may contain exploitable temporal redundancy. This is a working assumption, not a measured result. Hardware targets and benchmark tolerances are provisional until pre-registered. Safety is a normative eligibility gate, not evidence that a prototype is safe.

## What would refute it

If no eligible candidate improves any cost dimension without being dominated by a strong matched baseline within the declared budget and envelope, the operational hypothesis fails. A failed search is not a proof over all physically possible circuits. A failed safety or rare-event gate excludes a candidate; it is not traded for efficiency.

## What is meant by the words

Architecture includes sensor interfaces, algorithms, numerical representation, compute, state, memory, communication and physical implementation. Manufacturable means compatibility with a specified PDK and verified design rules, timing and integration plan; fabrication and silicon measurements are further gates. Non-dominated refers to Pareto comparison at equal eligibility criteria.

## What remains

Start with a controlled dense versus incremental benchmark; then fault-aware sensory interfaces, competing compute families, fusion, active perception, integer reference, RTL, physical design and sensor integration. Independent safety requirements precede any physical actuation. See [research programme](docs/RESEARCH.md) and [LIFE](SAFETY.md).
