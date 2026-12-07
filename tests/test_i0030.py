"""Tests for I-0030 (T-0003, hosted on Q-0004): the architecture genome, resource bound and Pareto search of analysis/i0030_genome.py.
Runs without data: it reads analysis/results/i0030_base.csv (per-stream delta totals written from the real streams) and the I-0029 table.
Level L1: counted MAC slots and bytes, no energy, no speed."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import i0030_genome as G  # noqa: E402

I29 = os.path.join(ROOT, "analysis", "results", "i0029_summary.csv")
SUMMARY = os.path.join(ROOT, "analysis", "results", "i0030_summary.csv")
MATCH = {"D1_scalar_dense": ("dense", 1, False), "D2_simd16_dense": ("dense", 16, False), "D3_stationary_dense": ("dense", 1, True),
         "X1_scalar_exact_delta": ("exact_delta", 1, False), "R1_scalar_thr2_delta": ("thr2_delta", 1, False),
         "X3_stationary_exact_delta": ("exact_delta", 1, True), "R3_stationary_thr2_delta": ("thr2_delta", 1, True)}


class I0030(unittest.TestCase):
    def test_selftest(self):
        G.selftest()

    def test_reproduces_i0029_counts(self):
        """P1: the genome's cost at width 4 reproduces the seven I-0029 models on all three streams. The reference table has 6 significant
        digits, so the delta models agree to 5e-6 (not the 1e-9 of the prediction); the dense models agree to 1e-9."""
        base = G.load_base()
        with open(I29, newline="") as f:
            ref = {(r["task"], r["model"]): r for r in csv.DictReader(f)}
        for (task, model), r in ref.items():
            op, lanes, res = MATCH[model]
            m, b = G.cost(task, dict(operator=op, lanes=lanes, width=4, resident=res), base)
            tol = 1e-9 if op == "dense" else 5e-6
            self.assertLess(abs(m / float(r["mac_slots_per_s"]) - 1), tol, (task, model))
            self.assertLess(abs(b / float(r["bytes_per_s"]) - 1), 5e-6 if op != "dense" else 1e-9, (task, model))

    def test_search_and_bound(self):
        """C-0051: 54 designs per stream, 45 feasible on DIGIT (resident width 8 needs 8,192 bytes against 4,096); random search with a
        fixed seed repeats, another seed differs, every random point is covered by the exhaustive frontier; it recovers the whole frontier on
        2 of 3 streams (cost-value ties make the frontier 12 to 18 designs); width has no effect on cost when resident."""
        rows = {r["task"]: r for r in csv.DictReader(open(SUMMARY, newline=""))}
        self.assertEqual({t: r["feasible_designs"] for t, r in rows.items()}, {"touch": "54", "digit": "45", "audio": "54"})
        self.assertEqual(rows["digit"]["resident_w8_feasible"], "0")
        self.assertEqual(rows["digit"]["resident_w4_feasible"], "1")
        for r in rows.values():
            self.assertEqual((r["random0_equals_rerun"], r["random1_differs"], r["random_points_all_covered"]), ("1", "1", "1"))
        self.assertEqual(sum(int(r["random_recovers_frontier"]) for r in rows.values()), 2)
        base = G.load_base()
        for t in G.RATE:
            c = {w: G.cost(t, dict(operator="dense", lanes=1, width=w, resident=True), base) for w in (2, 4, 8)}
            self.assertEqual(c[2], c[8])
        with self.assertRaises(ValueError):
            G.validate(dict(operator="x", lanes=1, width=4, resident=True))


if __name__ == "__main__":
    unittest.main()
