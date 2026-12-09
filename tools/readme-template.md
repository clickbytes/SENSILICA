# SENSILICA

**From senses to silicon.**

![Research architecture](docs/architecture.svg)

**Human safety is non-negotiable.** Read [SENSILICA LIFE](SAFETY.md) before any experiment or design. No optimization may waive safety.

This is a research compendium. What the project knows is held in records, one file each: claims with their evidence and status, open questions with what would close them, decisions, sources with how far each was read, and outstanding work. Evidence is append-only; a claim changes status and is never reworded to earn one; a wrong claim stays, marked as refuted. Every statement below the title is either a fixed description of this form or computed from those records.

## What the project proposes

<!-- statement -->

The full formulation, with what is assumed and what would refute it, is in [`HYPOTHESIS.md`](HYPOTHESIS.md).

## State

<!-- state -->

## What is happening now

<!-- now -->

## What has been overturned

<!-- overturned -->

## What stands

<!-- standing -->

## What is open, and who has to move it

<!-- open -->

## Recent versions

<!-- versions -->

## What to read

| File | What it is |
| --- | --- |
| [`SAFETY.md`](SAFETY.md) | LIFE: non-harm, independent safety and incident non-replication |
| [`docs/RESEARCH.md`](docs/RESEARCH.md) | consolidated programme, architecture families and preserved branches |
| [`docs/COMPETITION.md`](docs/COMPETITION.md) | competition and prior-art research queue |
| [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md) | experimental protocol and evidence fidelity |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | gated path to silicon |
| [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) | the ASIC threat model: attacker classes and surfaces; the classes in scope are decided by a record |
| [`docs/DATASETS.md`](docs/DATASETS.md) | candidate datasets, the licence read from a primary page, and which are eligible |
| [`docs/TOOLCHAIN.md`](docs/TOOLCHAIN.md) | tools by roadmap stage: installed, planned, not yet chosen; what to pin |
| [`docs/HAZARDS.md`](docs/HAZARDS.md) | preliminary hazard register |
| [`HYPOTHESIS.md`](HYPOTHESIS.md) | the current formulation |
| [`build/BRIEF.md`](build/BRIEF.md) | the whole state on one page, leading with what was overturned. Start here to review or to resume |
| [`build/paper.md`](build/paper.md) | the paper, assembled from `manuscript/` and the records |
| [`claims/`](claims/README.md) | every claim with its type, status and evidence |
| [`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md) | where the thinking forks, and what would close each fork |
| [`TODO.md`](TODO.md) | outstanding work |
| [`VERSIONS.md`](VERSIONS.md) | every released version, with its iteration and decision |
| [`CHANGELOG.md`](CHANGELOG.md) | what changed by version, and which way each change cut |

## Reproducing the numbers

Each number is produced by a command listed in the [analysis guide](analysis/README.md). `python research.py context ID` prints one record and what it rests on; `python research.py check ID` runs the tests a claim names as its evidence.

```sh
python init.py              # once per clone: installs the commit gate and validates
python build.py --check     # before a commit
python build.py --test      # before a version
```

Nothing needs installing to read, record or validate: the framework runs on the Python standard library and `git`. Simulation, synthesis and physical-design tools are needed only from the roadmap stage that uses them; `python tools/doctor.py` shows what this machine has and what each missing tool blocks, and [`docs/TOOLCHAIN.md`](docs/TOOLCHAIN.md) says what is planned. Where only `python3` exists, read `python` as `python3`. Anyone, human or agent, who changes anything here reads [`AGENTS.md`](AGENTS.md) first. The reasons for the rules are in [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md).

## Citing

[`CITATION.cff`](CITATION.cff). Cite the tag you read, not the branch.

## Licence

Public domain. Everything written for this project (text, data and code) is dedicated to the public domain under [CC0 1.0](LICENSE): no rights are claimed, and anyone may copy, change and use it for any purpose without asking. Third-party material keeps its own licence; it is listed in [`CREDITS.md`](CREDITS.md) and marked file by file in [`REUSE.toml`](REUSE.toml).

If you think I deserve a contribution, please put my name somewhere in credits list. That should warm my heart <3
