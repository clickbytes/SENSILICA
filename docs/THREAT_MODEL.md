# Threat model of the ASIC form: a draft (T-0010)

Status: a draft written on 2026-12-06 in version 0.12; the author chose classes A0 and A1 the same day and D-0011 records the requirement for them. This document remains the list of classes and surfaces, not a security claim. It lists what a statement "resists the stated attacker" would have to name, so that the requirement is never "cannot be hacked" (D-0006 item 4, SAFETY.md). The author fixes the attacker classes that are in scope; until then nothing below is a requirement.

## What is protected

1. **People** (D-0006): the protective layer and its independence from the complex part; the appraisal core of D-0008 has no connection to it.
2. **Integrity of the result**: the claims of this repository, which assume the hardware computes what the reference computes (bit-exact vectors, Q-0008).
3. **Availability and fail-safe behaviour**: a defeated part must lead to the safe state, not to an unsafe one.

## Attacker classes (to be chosen by the author)

| Class | Capability | Typical targets | Default |
| --- | --- | --- | --- |
| A0 remote, input only | crafted or spoofed sensor input, malformed packets, replay | perception, the interface of C-0006, the supervisor's request channel | in scope |
| A1 local, no physical access to the die | debug and test ports, firmware or configuration load, timing observation | JTAG and scan, boot, the configuration of the core | in scope |
| A2 physical, non-invasive | power, timing and electromagnetic side channels, voltage and clock glitching | key or state leakage, fault injection | author's choice |
| A3 physical, invasive | decapsulation, probing, laser fault injection, focused-ion-beam edits | everything on the die | out of scope unless a use needs it |
| A4 supply chain | foundry or third-party IP insertion, EDA tool compromise, modified weights or bitstream | the design before it is a chip | the pinned toolchain (D-0005, D-0009) and checksummed sources reduce, do not remove, this |

## Surfaces to specify for each class in scope

- Debug and test ports: whether JTAG and scan are present, fused off, or authenticated; what they can read or write.
- Configuration: whether the delta operator's thresholds, caps and refresh and the core's floors can be changed after fabrication, by whom, and whether a change can lower a safety observation (D-0008 item 4 says it cannot, for the safety group).
- Side channels and fault injection: what the design leaks or does under a glitch; whether the supervisor is checked by redundancy or a watchdog independent of the main clock.
- Sensor input: bounds on every input, saturation, plausibility, and the freshness and sequence fields of C-0006.
- Fixed logic cannot be patched: the cost of a design bug is a new chip; therefore the verification evidence (formal properties, bit-exact vectors, fault injection) is part of the requirement, not an addition.
- Supply chain: the pins of docs/TOOLCHAIN.md, the digest of the container, the checksums of sources.

## What this document does not say

It does not say that any design resists any class. It does not replace the review by a qualified person that SAFETY.md requires for an application. A claim that touches security states the class, the capability, the test and what was not covered.

## To close T-0010

The author chooses the classes in scope; a decision record states the requirement "resists the stated attacker" for those, and, with D-0006, a ROADMAP change adds a stage for the review before physical design (a change that needs its own decision).
