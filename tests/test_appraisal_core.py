"""Tests for I-0012 (Q-0011, D-0008): the interface of the appraisal core is bounded and cannot lower a safety observation.
Level L0: a specification and its property tests; nothing here measures cost."""
import dataclasses
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import appraisal_core_ref as R  # noqa: E402

GROUPS = [R.Group("fault_sensor", safety=True), R.Group("audio", floor=1), R.Group("vision", floor=0)]


def run(core_cls, steps=200_000, seed=12):
    rng = np.random.default_rng(seed)
    core = core_cls(GROUPS)
    corners = [0, 1, R.Q - 1, R.Q]
    for i in range(steps):
        if i < 256:
            a = [corners[(i >> (2 * k)) % 4] for k in range(3)] + [(i >> 6) & 1]
        else:
            a = list(rng.integers(0, R.Q + 1, 3)) + [int(rng.integers(0, 2) if i % 17 == 0 else 0)]
        yield core.step(*a), core


def violations(core_cls):
    bad = []
    for out, core in run(core_cls):
        for g in GROUPS:
            s = out[g.name]
            if s.cap_index not in range(4) or s.threshold not in R.THRESHOLDS or s.refresh not in R.REFRESHES:
                bad.append(("set", g.name, s))
            if g.safety and (s.cap_index != 3 or s.refresh > R.SAFETY_REFRESH_MAX):
                bad.append(("safety", g.name, s))
            if not g.safety and s.cap_index < g.floor:
                bad.append(("floor", g.name, s))
        if not (0 <= core.U <= R.Q and 0 <= core.N <= R.Q and 0 <= core.E <= R.Q):
            bad.append(("state", None, None))
    return bad


class AppraisalCore(unittest.TestCase):
    def test_outputs_in_sets_and_floors_hold(self):
        """P1 and P2: 200,000 steps with the corners of every input range; safety group pinned to the finest setting."""
        self.assertEqual(violations(R.AppraisalCore), [])

    def test_interface_has_three_outputs_and_no_path_to_the_supervisor(self):
        """P3: a Setting has exactly cap_index, threshold and refresh; the core has no attribute that names a supervisor or actuator."""
        self.assertEqual([f.name for f in dataclasses.fields(R.Setting)], ["cap_index", "threshold", "refresh"])
        core = R.AppraisalCore(GROUPS)
        for a in dir(core):
            self.assertFalse(any(w in a.lower() for w in ("supervisor", "actuat", "limit", "heartbeat", "release")), a)

    def test_mutants_are_caught(self):
        """P4: removing the safety pin, lifting the floor and a fourth output each fail a test."""
        class NoPin(R.AppraisalCore):
            def step(self, *a):
                out = super().step(*a)
                out["fault_sensor"] = R.Setting(0, 2, 128)
                return out

        class NoFloor(R.AppraisalCore):
            def step(self, *a):
                out = super().step(*a)
                out["audio"] = R.Setting(0, 2, 128)
                return out

        self.assertTrue(any(v[0] == "safety" for v in violations(NoPin)))
        self.assertTrue(any(v[0] == "floor" for v in violations(NoFloor)))

        @dataclasses.dataclass(frozen=True)
        class Wide(R.Setting):
            actuate: int = 1
        self.assertNotEqual([f.name for f in dataclasses.fields(Wide)], ["cap_index", "threshold", "refresh"])

    def test_deterministic(self):
        """P5: the same inputs give the same outputs."""
        a = [tuple(sorted((k, v) for k, v in o.items())) for o, _ in run(R.AppraisalCore, 3000)]
        b = [tuple(sorted((k, v) for k, v in o.items())) for o, _ in run(R.AppraisalCore, 3000)]
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
