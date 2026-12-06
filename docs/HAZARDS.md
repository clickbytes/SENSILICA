# Preliminary hazard register (open; not a safety case)

| Hazard | Failure | Required mitigation/test | State |
| --- | --- | --- | --- |
| HZ-01 | Person mistaken for an object/animal | Classification-independent protective envelope, ambiguity and occlusion tests | Open |
| HZ-02 | Learned/commanded aggression | No harm objectives; bounded actuation; unsafe command rejection | Open |
| HZ-03 | Stale or silent sensor | Heartbeat, timestamps, sequence/timeout; conservative fallback | Open |
| HZ-04 | Sensor/model disagreement | Conservative arbitration and independent safety inputs | Open |
| HZ-05 | Excess force, speed, heat, stored energy | Mechanical/electrical limits, independent shutdown, measured bounds | Open |
| HZ-06 | Common-cause power/timing/firmware fault | Fault analysis and independent protection as required | Open |
| HZ-07 | Unreviewed learning/update | Signed versions, review, rollback and deployment gate | Open |
| HZ-08 | Incident behavior spreads | Quarantine, audit, fleet hold, root-cause and regression tests | Open |
| HZ-09 | Privacy/spoofing | Access controls, data minimization, threat model, input integrity | Open |
| HZ-10 | Unsafe stop/restart | Define safe state per hazard, validated stop and restart | Open |

No mitigation is implemented or validated by this register. No physical actuation is authorized. Follow [LIFE](../SAFETY.md).
