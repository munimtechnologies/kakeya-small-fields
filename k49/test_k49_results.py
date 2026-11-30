# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k49 results check: re-reads k49/results/tabu-a-v1.json and tabu-e-v1.json and re-checks,
with its own arithmetic (no code from tabu49.py), every stated best set line by line, its
size and slice sizes, the Bukh-Chao bound, and the best sizes stated in k49/RESULT.md:
12 (F_3^3), 23 (F_3^4), 15 (F_5^2), 45 (F_5^3, every walk), 135 (F_5^4, from Dvir's set;
the random start stopped at 139).  Writes a short report before asserting."""
import json
import os
import unittest
from fractions import Fraction
from itertools import product

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")
OUT = os.environ.get("K49R_OUT") or r"E:\MV2-Pursuit\work\20261130T110915Z-mathematics\gate-out\k49"

STATED = {("tabu-a-v1", "q3_m2"): 12, ("tabu-a-v1", "q3_m3"): 23,
          ("tabu-a-v1", "q5_m1"): 15, ("tabu-a-v1", "q5_m2"): 45,
          ("tabu-e-v1", "q5_m3"): 135}


def floor_bc(q, n):
    v = Fraction(q ** n) / (Fraction(2) - Fraction(1, q)) ** (n - 1)
    f = v.numerator // v.denominator
    return f if f == v else f + 1


def has_all_lines(q, m, pts):
    """For every u in F_q^m some x in F_q^m has (t, x + t u) in pts for all t in F_q."""
    pts = set(tuple(p) for p in pts)
    for u in product(range(q), repeat=m):
        ok = False
        for x in product(range(q), repeat=m):
            if all((t,) + tuple((x[j] + t * u[j]) % q for j in range(m)) in pts
                   for t in range(q)):
                ok = True
                break
        if not ok:
            return False
    return True


class TestK49Results(unittest.TestCase):
    def test_results(self):
        rep = {}
        data = {}
        for lab in ("tabu-a-v1", "tabu-e-v1"):
            with open(os.path.join(RES, lab + ".json")) as fh:
                data[lab] = json.load(fh)
        for (lab, key), want in STATED.items():
            r = data[lab]["runs"][key]
            q, m = r["q"], r["m"]
            pts = [tuple(p) for p in r["best_points"]]
            rep[lab + "/" + key] = {
                "best": r["best"], "distinct": len(set(pts)), "listed": len(pts),
                "lines_ok": has_all_lines(q, m, pts),
                "slices": [sum(1 for p in set(pts) if p[0] == t) for t in range(q)],
                "walk_bests": [w["best"] for w in r["walks"]],
                "floor": floor_bc(q, m + 1)}
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "results-check-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        for lab in data:
            self.assertEqual(data[lab]["errors"], {})
        self.assertEqual(data["tabu-a-v1"]["set23"],
                         {"size": 23, "literal_ok": True, "directions_with_line": 27})
        for (lab, key), want in STATED.items():
            r = data[lab]["runs"][key]
            c = rep[lab + "/" + key]
            q, m = r["q"], r["m"]
            self.assertEqual(r["best"], want, key)
            self.assertEqual(c["distinct"], want, key)
            self.assertEqual(c["listed"], want, key)
            self.assertTrue(c["lines_ok"], key)
            self.assertEqual(sum(c["slices"]), want, key)
            self.assertEqual(c["slices"], r["best_slice_sizes"], key)
            self.assertGreaterEqual(want, c["floor"], key)
            self.assertEqual(r["dvir"], q * ((q + 1) // 2) ** m, key)
            for w in r["walks"]:
                self.assertLessEqual(w["best"], w["start_size"], key)
                self.assertGreaterEqual(w["best"], want, key)
        self.assertEqual(rep["tabu-a-v1/q5_m2"]["walk_bests"], [45, 45, 45, 45, 45])
        self.assertEqual(rep["tabu-e-v1/q5_m3"]["walk_bests"], [135, 139])


if __name__ == "__main__":
    unittest.main()
