# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k64 checks and gate batch kb-v1 (47-point Kakeya sets in F_5^3).

test_a: plus_one and plus_two against literal brute force on random slice configurations of
F_5^3 that are one or two points short of a full line in every horizontal direction (the
removed points must be among the answers).
test_b: batch kb-v1 = all seven controls (brute-force closure checks in F_3^2 at 7 and 8 and
F_5^2 at 17; nothing in F_3^2 at 6, F_5^2 at 16, F_3^3 at 12; hits in F_3^3 at 13) plus a timing
sample at T = 47: orbit 89 of (8,8), both orbits of the new cell (3,11), all 11 of the new cell
(5,10) and orbit 0 of each other cell, limits 470/500 s.  The test asserts that the code runs
without errors, the orbit counts and that no hit fails its literal check.  Whether every
control passed is recorded in the report (controls_ok) and checked again by the long runner
(kak64.main), which runs no F_5^3 unit unless every control passes.

First filing (batch ka-v1, 2026-12-04 03:xxZ) stopped at its first line: the folder constant
K60 was shadowed by the imported module.  Fixed by renaming the folder constants.

Predictions (2026-12-04 ~12:50Z, before the run; graded next run):
- the test passes and the commit lands (80%);
- every control is ok, including closure = brute force in F_5^2 at 17 (75%);
- no hit at all in the sampled units (95%);
- at least 15 of the 31 sample units finish inside 470 s (45%).
Writes gate-out/k64/kb-v1.json in run 20261204T122739Z's folder BEFORE asserting."""
import json
import os
import random
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261204T122739Z-mathematics", "gate-out", "k64")

import kak64 as G  # noqa: E402

I, K = G.I, G.K


def _random_config(rng, geo, classes, density):
    q, n = geo.q, geo.n
    sl = [sum(1 << x for x in range(n) if rng.random() < density) for _ in range(q)]
    for cls in classes:
        if not any((L & S) == L for S in sl for L in cls):
            t = rng.randrange(q)
            sl[t] |= rng.choice(cls)
    return sl


def _brute_pairs(sl, ts, classes, n):
    out = set()
    pts = G.outside_points(sl, ts, n)
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            s2 = list(sl)
            for t, x in (pts[i], pts[j]):
                s2[t] |= 1 << x
            if K.horizontal_ok(s2, classes):
                out.add(frozenset((pts[i], pts[j])))
    return out


def _brute_ones(sl, ts, classes, n):
    out = set()
    for t, x in G.outside_points(sl, ts, n):
        s2 = list(sl)
        s2[t] |= 1 << x
        if K.horizontal_ok(s2, classes):
            out.add((t, x))
    return out


class TestK64(unittest.TestCase):
    def test_a_plus_one_two_random(self):
        rng = random.Random(20261204)
        geo = I.Geometry(5, 2)
        classes = K.planar_line_classes(geo)
        ts = [2, 3, 4]
        checked2 = checked1 = nonempty2 = 0
        for trial in range(60):
            sl = _random_config(rng, geo, classes, rng.choice((0.15, 0.3, 0.45)))
            # remove two random points of slices 2..4; adding them back restores every line
            full_pts = [(t, x) for t in ts for x in I.members(sl[t])]
            rng.shuffle(full_pts)
            if len(full_pts) < 2:
                continue
            (t1, x1), (t2, x2) = full_pts[0], full_pts[1]
            s2 = list(sl)
            s2[t1] &= ~(1 << x1)
            s2[t2] &= ~(1 << x2)
            fast = G.plus_two(s2, ts, classes, geo.n)
            brute = _brute_pairs(s2, ts, classes, geo.n)
            self.assertEqual(fast, brute, (trial, s2))
            self.assertIn(frozenset(((t1, x1), (t2, x2))), fast)
            checked2 += 1
            nonempty2 += bool(fast)
            s1 = list(sl)
            s1[t1] &= ~(1 << x1)
            f1 = G.plus_one(s1, ts, classes, geo.n)
            self.assertEqual(f1, _brute_ones(s1, ts, classes, geo.n), (trial, s1))
            self.assertIn((t1, x1), f1)
            checked1 += 1
        self.assertGreater(checked2, 40)
        self.assertEqual(nonempty2, checked2)

    def test_b_gate_batch(self):
        plan = [(8, 8, [89]), (3, 11, None), (5, 10, None)]
        plan += [(a, b, [0]) for a, b in G.CELLS47 if (a, b) not in ((8, 8), (3, 11), (5, 10))]
        rep = G.gate_run("kb-v1", plan, unit_seconds=470.0, stop_seconds=500.0,
                         control_seconds=420.0)
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "kb-v1.json"), "w") as fh:
                json.dump(rep, fh, indent=1)
        except Exception:
            pass
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertEqual(rep.get("control_errors"), {})
        self.assertEqual(rep["orbit_reps"], {"3": 2, "4": 5, "5": 11, "6": 27, "7": 58, "8": 116})
        self.assertEqual(rep["totals"]["hits_literal_fail"], 0)
        self.assertEqual(rep["totals"]["out_of_range"], 0)


if __name__ == "__main__":
    unittest.main()
