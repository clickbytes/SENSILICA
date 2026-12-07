# Changelog

What changed in what a reader is given, by version. Every entry says which way it cut for the hypothesis: `[for]`, `[against]` or `[neutral]`. A reader is told to weigh the authors' judgement by that ratio, and `python research.py stat` counts it. An entry says what was overturned, not only what was added.

Version numbers: `0.Y.Z`, where `Y` is the iteration and `Z` an erratum to it. Whether the formulation in HYPOTHESIS.md changed is not in the number: a decision record says so, and [VERSIONS.md](VERSIONS.md) shows it. `1.0.0` is reserved for the first formulation with explicit assumptions, its core claims derived, and at least one falsifiable prediction that was not put in by hand. Tooling and rules take no number. A version is in progress until this file has a section for it.

## Unreleased

## 0.32.0 (2026-12-07)

- [neutral] Under an assumed 45 nm dynamic-energy model, thresholded delta uses less modelled energy than dense on three of five scenarios and more on noisy audio; the ranking follows the MAC-to-memory energy ratio. The simulator shows power per block, labelled as an assumed model (C-0056, I-0032, D-0013).

## 0.31.0 (2026-12-07)

- [neutral] On one CPU in numpy, exact delta beats dense in wall time only on wide sparse streams and loses at 6 inputs and at full activity; seeded synthetic streams with a SHA-256 manifest (C-0052, I-0031, T-0002 narrowed).

## 0.30.0 (2026-12-07)

- [neutral] A bounded architecture genome with a resident-weight budget and a seeded Pareto search over counted cost reproduces the I-0029 counts; its cost model has ties that make width and lanes free in some designs (C-0051, I-0030, T-0003 narrowed).

## 0.29.0 (2026-12-07)

- [for] Counted work of seven execution models on the real streams: delta lowers MAC slots but, with weights resident, never bytes; frontier is stationary dense plus stationary thresholded delta; no energy or speed (C-0050, I-0029).

## 0.28.0 (2026-12-07)

- [for] The smallest useful interface for two real tasks: touch needs force alone at a few values per second (23 of 63 channel subsets within tolerance, torque alone not); audio keeps accuracy with 16 of 64 mel bands and a quarter of the frames; selected on the same folds, so optimistic (C-0048, C-0049, I-0028).

## 0.27.0 (2026-12-07)

- [against] Fusing Hoi! force and torque with the left DIGIT image does not beat force alone for open versus close: early and late fusion lose 7.5 and 5.3 points and cost 4.0 to 9.5 times the MACs; the second modality is near chance (C-0047, I-0027).

## 0.26.0 (2026-12-07)

- [for] A delta engine with block-RAM weights is bit-exact against numpy and the 64 by 1024 layer fits an ECP5-25F with 15 block RAMs and place-and-route completing, only with the multipliers in LUTs (16,703 of 24,288 LUT4), not with DSP blocks (64 against 28); no timing, no power (C-0045, C-0046, I-0026).

## 0.25.0 (2026-12-07)

- [neutral] On real audio, touch and DIGIT, int4 weights and three dropped input bits stay within tolerance (audio is the tight task) and the exact accumulator needs 18 to 21 bits, against 32 in the RTL; Q-0008's arithmetic part answered for these tasks (C-0044, I-0025).

## 0.24.0 (2026-12-07)

- [against] On real recordings the large cuts of C-0009 do not carry over: thresholded delta executes 0.91, 0.44 and 0.16 of the MACs on audio, touch and DIGIT and moves more bytes than dense int4 on audio and touch; the real inputs are fixed by SHA-256 in data/inputs.tsv; T-0011 done (C-0042, C-0043, I-0024).

## 0.23.0 (2026-12-06)

- [neutral] Utilisation of the appraisal core and the delta engine on iCE40 and ECP5 by Yosys counts: the core and an 8 by 16 engine fit; 32 by 64 fits none; 64 by 1024 did not synthesise; D-0012 supersedes D-0009 as a provisional refinement (C-0041, I-0023).

## 0.22.0 (2026-12-06)

- [neutral] Threat model decided for attacker classes A0 and A1 (D-0011, T-0010 done); the appraisal core's RTL exposes only its declared ports and 27 state bits, and the requirement is a checked property; A2 to A4 are named as not covered (C-0040, I-0022).

## 0.21.0 (2026-12-06)

- [neutral] The appraisal core started at the coarsest setting after reset; D-0010 (superseding D-0008) starts it at the finest, the RTL proves this for every input and still equals the reference started the same way (C-0039, I-0021).

## 0.20.0 (2026-12-06)

- [for] The appraisal core as RTL equals its Python reference on 20,000 vectors, keeps the safety group at its finest setting and the frame group at its finest cap during a fault for every fault sequence (k-induction), three mutants refuted, 509 generic cells; not a claim against attack (C-0038, I-0020).

## 0.19.0 (2026-12-06)

- [for] On 323 real DIGIT windows with faults injected at 5 per cent, the appraisal core's safety floor held in every one of 66,622 steps; a property of the reference, not of hardware or against attack (C-0037, I-0019).

## 0.18.0 (2026-12-06)

- [against] An appraisal core whose sensing divisor is chosen on training windows is within tolerance on the DIGIT network but executes 0.273 of the MACs against 0.176 for the cheapest static setting within tolerance; Q-0021 is answered negatively (C-0036, I-0018).

## 0.17.0 (2026-12-06)

- [against] The appraisal core of D-0008 lowers no cost at equal quality on the DIGIT network: it executes 0.147 of the MACs at 0.622 accuracy, matching a static setting, and is not within the 3-point tolerance; Q-0011 is answered negatively on cost at L1 (C-0035, I-0017).

## 0.16.0 (2026-12-06)

- [for] A trained int4 and int8 two-layer network on DIGIT frames reaches a dense accuracy of 0.653; delta on its first layer executes 0.48 (exact) and 0.19 (thresholded) of the network's MACs with a full worst step and wins; no capped operator is within 3 points (C-0033, C-0034, I-0016).

## 0.15.0 (2026-12-06)

- [against] A trained, int4-quantised linear operator on 32 by 32 DIGIT frames reaches a dense accuracy of 0.610 on open versus close, below the 0.65 bar and no better than a random one (C-0032, I-0015).

## 0.14.0 (2026-12-06)

- [against] No random int4 projection of DIGIT frames reaches a dense accuracy of 0.65 on open versus close (best 0.619 of three front ends), so no delta operator was evaluated on tactile images; a trained encoder is the next question (C-0031, I-0014).

## 0.13.0 (2026-12-06)

- [against] Cross-validation over every labelled Hoi! gripper window: on force and torque the cap of three of six updates is within 3 points and one or two are not, and no operator saves bytes; the DIGIT open-versus-close task is near chance at 16 by 16 grayscale, which qualifies the accuracy part of C-0026 and C-0027 (C-0029, C-0030, I-0013).

## 0.12.0 (2026-12-06)

- [neutral] Specify the appraisal core's interface (D-0008) with a bounded reference and property tests (C-0028, I-0012, level L0); record provisional toolchain choices (D-0009) and a draft threat model (docs/THREAT_MODEL.md).

## 0.11.0 (2026-12-06)

- [for] On a real 256-input tactile image stream (Hoi! DIGIT) exact and thresholded delta save MACs (0.38, 0.16) and bytes (0.64, 0.42) without measurable loss, with an unbounded worst step; capped delta costs 0.05 to 0.23 of the MACs and its tolerance is not established on 60 windows (C-0026, C-0027, I-0011).

## 0.10.0 (2026-12-06)

- [against] On real force and torque (Hoi!, six inputs) every delta operator moves more bytes than dense int4 though MACs fall; the cap of three of six updates loses no accuracy, one or two lose 3 to 7 points (C-0024, C-0025, I-0010).

## 0.9.0 (2026-12-06)

- [for] Hoi! is reachable without an account and has labelled windows and a 100 Hz force and torque signal, so the touch part of Q-0015 can be run (I-0009, S-0025).

## 0.8.0 (2026-12-06)

- [neutral] Read the licences of the last four candidates (MLPerf Tiny, ObjectFolder Real, Hoi!, AV-HuBERT); Hoi! is eligible by licence (CC BY 4.0); Q-0016 answered (I-0008).

## 0.7.0 (2026-12-06)

- [against] On real speech (Speech Commands v0.02) exact delta saves 4 per cent of the MACs and moves more bytes than dense; capped operators lose 2 to 17 accuracy points; error and accuracy drop rank together (C-0022, C-0023, I-0007).

- [neutral] Read the licence of Speech Commands v0.02 from its own archive (CC BY 4.0, eligible); VisTouch is eligible by licence but its data sit on Baidu Netdisk (S-0017, S-0023, Q-0016).

## 0.6.0 (2026-12-06)

- [neutral] Audit the licences of eight candidate datasets: VisTouch is eligible, three are provisional, four are not; adopt the rule that a dataset is used only with a licence read from a primary page (D-0007, I-0006).

## 0.5.0 (2026-12-06)

- [against] The worst-case reading of I-0002 (C-0010) is refuted: it counted the initialisation step; exact delta's worst step is 0.6 to 0.9 of a dense step on audio, vision and touch (C-0021, I-0005).
- [against] No capped delta operator meets the output error bound and the worst-step bound together on any stream: the cap n/4 leaves 1.05 to 1.3 times the bound; selecting by age raises the error (C-0019, C-0020).

## 0.4.0 (2026-12-06)

- [against] Under a bound of 0.05 of the event response on the mean output error, no delta operator of the I-0003 family is eligible on any synthetic stream, capped or not; the floor comes from the threshold (C-0016, C-0017, I-0004). The gain of C-0013 stands under its own rules and is not accompanied by that accuracy.

## 0.3.0 (2026-12-06)

- [for] On four synthetic streams, int4 delta with a cap on updates per step beats dense int4 in counted MACs and bytes under a stated worst-step bound (C-0013, I-0003); level L1, not energy.
- [against] The test that said so is recall only, and the output error of the capped operator is several times larger than the uncapped one's (C-0015); three of the four predictions of I-0003 failed in part.

## 0.2.0 (2026-12-06)

- [for] On synthetic streams, delta operators cut counted MACs by large factors against dense (C-0009, C-0011); a level L1 count, not energy (I-0002).
- [against] The worst-case step of delta operators equals dense (C-0010), and quantised dense moves as few bytes as exact delta on two of three streams (C-0012); the gain of C-0002 is narrower than it looked (I-0002).

- [neutral] Name the toolchain by roadmap stage, require pins before results, and add `tools/doctor.py` (D-0005).

- [neutral] Make protection of people a gate that does not weaken with complexity, and open the internal-state core question (D-0006, Q-0011).

## 0.1.0 (2026-12-06)

- [neutral] Adopt the architecture-neutral hypothesis and research programme (D-0002).
- [neutral] Adopt LIFE, independent safety supervision and incident non-replication (D-0003).
- [neutral] Establish fidelity levels, benchmark plan and research queue (D-0004).
