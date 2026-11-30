# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k47 results re-check (no code imported from ls.py).

Reads results/ls-a-v1.json (F_3^4, F_3^5), ls-b-v1.json (F_3^6), ls-c-v1.json (F_3^7) and
checks, with plain mod-3 arithmetic written here:
  * no run reported an error;
  * the best set of each dimension is a valid almost Kakeya set (a line {(t, x + t u)} in each
    direction (1, u)) and has exactly the stored number of distinct points;
  * the outcome stated in k47/RESULT.md: the best sizes are 23 (F_3^4), 46 (F_3^5),
    92 (F_3^6) and 176 (F_3^7), i.e. no walk went below the product sets built from k46's
    23-point set, and every walk's best is at least that.
Writes OUT/results-check-v1.json before asserting."""
import json
import os
import unittest
from itertools import product

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")
OUT = os.environ.get("K47_OUT") or r"E:\MV2-Pursuit\work\20261130T004335Z-mathematics\gate-out\k47"

FILES = {"3": "ls-a-v1.json", "4": "ls-a-v1.json", "5": "ls-b-v1.json", "6": "ls-c-v1.json"}
PRODUCT_SIZE = {"3": 23, "4": 46, "5": 92, "6": 176}


def valid(points, m):
    pts = set(tuple(p) for p in points)
    S0 = [p[1:] for p in pts if p[0] == 0]
    for u in product(range(3), repeat=m):
        if not any((1,) + tuple((x[j] + u[j]) % 3 for j in range(m)) in pts and
                   (2,) + tuple((x[j] + 2 * u[j]) % 3 for j in range(m)) in pts for x in S0):
            return False
    return True


class TestK47Results(unittest.TestCase):
    def test_results(self):
        data = {}
        for f in set(FILES.values()):
            with open(os.path.join(RES, f)) as fh:
                data[f] = json.load(fh)
        rep = {"label": "results-check-v1", "errors": {f: d["errors"] for f, d in data.items()},
               "dims": {}}
        for m, f in FILES.items():
            r = data[f]["runs"][m]
            pts = r["best_points"]
            rep["dims"][m] = {"n": int(m) + 1, "best": r["best"], "dvir": r["dvir"],
                              "distinct": len(set(map(tuple, pts))),
                              "valid_here": valid(pts, int(m)),
                              "walks": {w["start"]: [w.get("start_size"), w["best"]]
                                        for w in r["walks"]}}
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "results-check-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        for f, e in rep["errors"].items():
            self.assertEqual(e, {}, f)
        for m, d in rep["dims"].items():
            self.assertTrue(d["valid_here"], m)
            self.assertEqual(d["distinct"], d["best"], m)
            self.assertEqual(d["best"], PRODUCT_SIZE[m], m)
            for name, (s0, b) in d["walks"].items():
                self.assertGreaterEqual(b, PRODUCT_SIZE[m], (m, name))
            self.assertEqual(d["dvir"], 3 * 2 ** int(m), m)


if __name__ == "__main__":
    unittest.main()
