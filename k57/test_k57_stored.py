# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored-result check for k57 sa-v1 (annealing for almost Kakeya sets in F_3^5 below 46).

Run 20261202T193130Z.  Reads k57/results/sa-v1.json (written by k57/test_k57_sa.py on the
publish gate on 2026-12-02) and re-checks it without importing sa57.py:

- every one of the 12 annealing runs has no error, three slices of distinct points of
  F_3^m with coordinates in {0,1,2}, slice sizes adding up to the reported best, and is an
  almost Kakeya set in F_3^(m+1): for every u in F_3^m there is a in S0 with a + u in S1
  and a + 2u in S2 (checked here directly, line by line);
- no set is below a proved minimum (12 in F_3^3, 23 in F_3^4) or the Bukh-Chao bound (32 in
  F_3^5), and every slice pair satisfies |S_s| |S_t| >= 3^m (a necessary condition);
- best_verified is the minimum over the runs, the F_3^3 and F_3^4 controls reached the
  proved minima 12 and 23, and the F_3^5 best is exactly 46 (no set of 45 or fewer was found;
  this is a search result, not a proof that 46 is the minimum).

Writes nothing; asserts only."""
import itertools
import json
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(_HERE, "results", "sa-v1.json")
Q = 3
FLOOR = {2: 12, 3: 23, 4: 32}


def is_almost_kakeya(m, slices):
    """Number of directions u in F_3^m with no line (a, a+u, a+2u) in S0 x S1 x S2."""
    s0 = [tuple(p) for p in slices[0]]
    s1 = set(tuple(p) for p in slices[1])
    s2 = set(tuple(p) for p in slices[2])
    bad = 0
    for u in itertools.product(range(Q), repeat=m):
        hit = False
        for a in s0:
            b = tuple((a[i] + u[i]) % Q for i in range(m))
            if b in s1:
                c = tuple((a[i] + 2 * u[i]) % Q for i in range(m))
                if c in s2:
                    hit = True
                    break
        if not hit:
            bad += 1
    return bad


class TestK57Stored(unittest.TestCase):
    def setUp(self):
        with open(RESULTS, "r", encoding="utf-8") as fh:
            self.rep = json.load(fh)

    def test_header(self):
        r = self.rep
        self.assertEqual(r["label"], "sa-v1")
        self.assertEqual(r["errors"], {})
        self.assertIn("AI agents", r["made_with"])
        self.assertEqual(len(r["results"]), 12)
        ms = [x["args"]["m"] for x in r["results"]]
        self.assertEqual(ms, [2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4])
        kinds = [x["args"]["kind"] for x in r["results"] if x["args"]["m"] == 4]
        self.assertEqual(kinds, ["k49x", "k49x", "dvir", "random", "random", "random"])

    def test_every_set_line_by_line(self):
        best = {}
        for x in self.rep["results"]:
            m = x["args"]["m"]
            self.assertNotIn("error", x)
            sl = x["slices"]
            self.assertEqual(len(sl), 3)
            sizes = []
            for s in sl:
                pts = [tuple(p) for p in s]
                for p in pts:
                    self.assertEqual(len(p), m)
                    for c in p:
                        self.assertIn(c, (0, 1, 2))
                self.assertEqual(len(set(pts)), len(pts))
                sizes.append(len(pts))
            self.assertEqual(sizes, x["slice_sizes"])
            self.assertEqual(sum(sizes), x["best"])
            self.assertEqual(x["size_recount"], x["best"])
            self.assertEqual(is_almost_kakeya(m, sl), 0, (m, x["args"]["seed"]))
            self.assertTrue(x["verified"])
            self.assertEqual(x["directions_without_line"], 0)
            self.assertGreaterEqual(x["best"], FLOOR[m])
            for s, t in ((0, 1), (0, 2), (1, 2)):
                self.assertGreaterEqual(sizes[s] * sizes[t], Q ** m)
            best[m] = min(best.get(m, 10 ** 9), x["best"])
        self.assertEqual(best, {2: 12, 3: 23, 4: 46})
        self.assertEqual(self.rep["best_verified"], {"2": 12, "3": 23, "4": 46})
        self.assertFalse(self.rep["f35_at_most_45"])

    def test_every_run_reached_its_value(self):
        for x in self.rep["results"]:
            m = x["args"]["m"]
            self.assertEqual(x["best"], {2: 12, 3: 23, 4: 46}[m], x["args"])

    def test_checker_rejects_a_broken_set(self):
        # Control for the checker itself: drop one point from a stored F_3^4 set of 23
        # points; 22 is below the proved minimum, so some direction must lose its line.
        x = [r for r in self.rep["results"] if r["args"]["m"] == 3][0]
        sl = [list(s) for s in x["slices"]]
        sl[0] = sl[0][1:]
        self.assertGreater(is_almost_kakeya(3, sl), 0)


if __name__ == "__main__":
    unittest.main()
