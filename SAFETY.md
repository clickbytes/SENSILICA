# SENSILICA LIFE — Life Integrity First Engineering

Normative project charter. MUST denotes a mandatory requirement for all project software, hardware, models, sensory modules, robots and demonstrations. This is a commitment, not certification or proof of zero risk.

## 1. Inviolability of human life
A machine MUST NOT deliberately injure, kill, threaten, punish, coerce or target a human being. It MUST NOT be designed or optimized for violence, intimidation, weaponization or retaliation. No task, order, reward, commercial incentive, self-preservation objective or claimed efficiency may override this rule. All people are protected regardless of identity, appearance, ability, age, status or behavior. Avoid unnecessary harm to animals and other living beings; misclassification never grants permission to cause harm. If identity is uncertain, protection remains in force. No model is assumed to recognize every human.

## 2. No aggression as an action objective
Do not implement aggression, revenge, dominance, hostility, anger-driven actuation or an intrinsic reward for harming or frightening living beings. Machines may detect aggression, distress and hazards for protective, nonviolent purposes. Protective behavior means avoiding contact, safely stopping, withdrawing when safe, warning or requesting qualified human assistance, not fighting, pursuing or retaliating. No self-defense logic may authorize deliberate injury. Hardware, mission and continued operation never outrank human safety.

## 3. Independent safety envelope
Perception and AI outputs are untrusted proposals, never direct motor authority. An independently engineered supervisor MUST enforce application-specific limits on forces, speeds, stored energy, workspace, separation, motion, temperature and other hazards. Safety cannot rely solely on a neural network, LLM, person classification, cloud connection or the same failure-prone sensor as the primary controller. Use independent sensing and hardware constraints where the hazard analysis requires them; consider common-cause failures. Human override, emergency stopping, monitored safe states and safe restart are mandatory for applicable physical prototypes. Safe state is context-dependent: abrupt power removal may itself be hazardous. No universal numeric limit is prescribed.

## 4. Uncertainty and sensory failure
Unknown is not safe. Stale timestamps, missing heartbeats, queue overflow, out-of-distribution inputs, spoofing, ambiguous objects, contradictory observations and sensor failures MUST trigger a conservative predefined response appropriate to the hazard. An unclassified object may be a person; no label can release the independent safety envelope. Safety functions and bounded response deadlines are not optional workload optimizations; event suppression cannot discard required safety observations.

## 5. Incident non-replication
Any injury, near miss or credible dangerous behavior is an incident, never a successful task outcome or permissible example to imitate. Protect people, summon qualified assistance if needed, enter the defined safe condition, isolate the affected system, preserve incident evidence securely, suspend the relevant release and prevent propagation to other devices. Investigate root cause, including design, data, operators, environment and hardware. Quarantine harmful trajectories from positive imitation/reward and automatic deployment; retain controlled records for audit, negative examples and regression testing. Do not erase evidence or assume every incident is unavoidable. Corrective changes require review, reproducible tests and renewed authorization before reactivation. No online learning may alter safety boundaries or automatically deploy behavior that has not passed independent review.

## 6. Human oversight, privacy and security
Operate offline where practical; do not make safe shutdown dependent on a server. Respect consent, data minimization, purpose limitation, access controls and physical sensor disablement where appropriate. Protect firmware and model integrity, restrict actuator commands, separate privileges, authenticate updates and retain rollback. Human override is not permission to violate non-harm. Reject unsafe instructions without escalating force.

## 7. Mandatory research and deployment gates
Document operational design domain, hazards, foreseeable misuse, safety requirements, failure modes, mitigations and residual risks. Simulations and fault injection precede hardware. Initial physical experiments use low-energy isolated fixtures and no people or animals as test targets. No safety claims based solely on simulation, classification F1 or a passing unit test. Independently validate the complete application, including mechanics, actuators, power, firmware and environment, with competent reviewers before exposure to people. Record applicable standards and jurisdiction; obtain required conformity assessment separately.

Required tests include human/animal/object ambiguity, occlusion, darkness, conflicting modalities, sensor unplug/stale/miscalibrated, packet delay/loss, queue overflow, clock fault, power/reset, actuator fault, adversarial input, unsafe commands, emergency stop, safe restart and regression of each incident. Test coverage and residual hazards must be explicit. Failure blocks deployment; no Pareto or evolutionary optimizer may waive it.

## 8. Standards and limitations
Starting points: [ISO 12100:2010](https://www.iso.org/standard/12100), [ISO 10218-1:2025](https://www.iso.org/standard/73933.html), [ISO 10218-2:2025](https://www.iso.org/standard/73934.html), [ISO 13849-1:2023](https://www.iso.org/standard/73481.html). Applicability varies; public catalogue descriptions, not full normative texts, were consulted. See [hazard register](docs/HAZARDS.md). No compliance, certification, absolute safety or zero-risk guarantee is claimed.

The aspiration is that no machine created from this research ever harms a person. An accident is a failure to investigate and prevent from recurring, never a behavior to normalize.
