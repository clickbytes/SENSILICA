#!/usr/bin/env python3
"""Reference of the appraisal core interface of D-0008 (I-0012, level L0: a specification, not a design).

The core reads counters, keeps four bounded integer states and chooses, per channel group, a cap index, a threshold and a
refresh period from finite sets. It has no other output. A group marked `safety` is pinned to the finest setting.
Dependencies: none.
"""
from dataclasses import dataclass

CAPS = ("n/8", "n/4", "n/2", "n")          # index 0 to 3: the cap of the delta operator
THRESHOLDS = (1, 2)
REFRESHES = (32, 64, 128)
SAFETY_REFRESH_MAX = 64
Q = 256                                    # states and inputs are integers in [0, Q]


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


@dataclass(frozen=True)
class Group:
    name: str
    safety: bool = False
    floor: int = 0                         # lowest cap index the core may choose for a non-safety group


@dataclass(frozen=True)
class Setting:
    cap_index: int
    threshold: int
    refresh: int


class AppraisalCore:
    """Inputs per step, integers in [0, Q]: changed (fraction of inputs changed), delta_out (proxy of output change),
    mac_used (fraction of the MAC budget used) and the supervisor's read-only flag `fault` (0 or 1)."""

    def __init__(self, groups, start_fine=False):
        """start_fine=True starts U and N at Q (maximum demand), so the first settings are the finest (D-0010); the default 0 is
        the state of D-0008 as first written and keeps the tables of I-0017 to I-0019 reproducible."""
        self.groups = tuple(groups)
        self.U = self.N = Q if start_fine else 0
        self.E = 0
        self.H = 0

    def step(self, changed, delta_out, mac_used, fault):
        c, d, m = (clamp(int(v), 0, Q) for v in (changed, delta_out, mac_used))
        self.U += (d - self.U) // 4
        self.N += (c - self.N) // 4
        self.E += (m - self.E) // 4
        self.U, self.N, self.E = (clamp(v, 0, Q) for v in (self.U, self.N, self.E))
        self.H = 1 if fault else 0
        want = clamp((self.U + self.N) // 128, 0, 3)          # more change or uncertainty: finer sensing
        if self.E > 192 and not self.H:
            want = clamp(want - 1, 0, 3)                      # energy pressure: coarser, never when unhealthy
        if self.H:
            want = 3
        out = {}
        for g in self.groups:
            if g.safety:
                out[g.name] = Setting(3, THRESHOLDS[0], REFRESHES[0])
            else:
                out[g.name] = Setting(clamp(want, g.floor, 3), THRESHOLDS[0] if want >= 2 else THRESHOLDS[1],
                                      REFRESHES[0] if self.H or want == 3 else REFRESHES[1] if want else REFRESHES[2])
        return out


if __name__ == "__main__":
    core = AppraisalCore([Group("fault_sensor", safety=True), Group("audio", floor=1)])
    print(core.step(10, 20, 30, 0))
