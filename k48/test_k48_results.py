# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k48 results re-check (no code imported from lsq.py or sym23.py).

Reads results/lsq-a-v1.json (F_3^4, F_5^2, F_5^3), lsq-b-v1.json (F_7^2, F_7^3),
lsq-c-v1.json (F_5^4) and sym-v1.json, and checks with plain arithmetic written here:
  * no run reported an error;
  * every best set is a valid almost Kakeya set (a full line {(t, x + t u)} in every
    direction (1, u)), with exactly the stored number of distinct points;
  * the outcome stated in k48/RESULT.md: best sizes 23 (F_3^4), 15 (F_5^2), 45 (F_5^3),
    28 (F_7^2), 112 (F_7^3), 135 (F_5^4); so no walk went below Dvir's construction for
    q = 5 or 7, and every walk's best is at least the stated best;
  * the stabiliser listed in sym-v1.json has order 2, both maps send k46's 23-point set onto
    itself (applied here point by point), and orbit size = group order / 2.
Writes OUT/results-check-v1.json before asserting."""
import json
import os
import unittest
from itertools import product

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")
OUT = os.environ.get("K48_OUT") or r"E:\MV2-Pursuit\work\20261130T062548Z-mathematics\gate-out\k48"

CASES = {  # key in file -> (file, q, m, stated best)
    "q3_m3": ("lsq-a-v1.json", 3, 3, 23),
    "q5_m1": ("lsq-a-v1.json", 5, 1, 15),
    "q5_m2": ("lsq-a-v1.json", 5, 2, 45),
    "q7_m1": ("lsq-b-v1.json", 7, 1, 28),
    "q7_m2": ("lsq-b-v1.json", 7, 2, 112),
    "q5_m3": ("lsq-c-v1.json", 5, 3, 135),
}

# k46's 23-point set in F_3^4, points (t, x1, x2, x3)
K23 = {
    0: ["000", "001", "010", "011", "100", "101", "110"],
    1: ["000", "002", "012", "020", "100", "102", "120", "221"],
    2: ["000", "002", "020", "112", "200", "202", "220", "221"],
}


def k23():
    return {(t,) + tuple(int(c) for c in s) for t, ss in K23.items() for s in ss}


def valid(points, q, m):
    pts = set(tuple(p) for p in points)
    S0 = [p[1:] for p in pts if p[0] == 0]
    for u in product(range(q), repeat=m):
        ok = False
        for x in S0:
            if all((t,) + tuple((x[j] + t * u[j]) % q for j in range(m)) in pts
                   for t in range(1, q)):
                ok = True
                break
        if not ok:
            return False
    return True


def apply_map(g, pt):
    t, x = pt[0], pt[1:]
    L, w, p = g["L"], g["w"], g["p"]
    t2 = (g["alpha"] * t + g["beta"]) % 3
    x2 = tuple((sum(L[i][j] * x[j] for j in range(3)) + t * w[i] + p[i]) % 3 for i in range(3))
    return (t2,) + x2


class TestK48Results(unittest.TestCase):
    def test_results(self):
        data = {}
        for f in {"lsq-a-v1.json", "lsq-b-v1.json", "lsq-c-v1.json", "sym-v1.json"}:
            with open(os.path.join(RES, f)) as fh:
                data[f] = json.load(fh)
        rep = {"label": "results-check-v1", "errors": {f: d["errors"] for f, d in data.items()},
               "cases": {}}
        for key, (f, q, m, stated) in CASES.items():
            r = data[f]["runs"][key]
            pts = r["best_points"]
            rep["cases"][key] = {
                "q": q, "m": m, "n": m + 1, "best": r["best"], "dvir": r["dvir"],
                "dvir_here": q * ((q + 1) // 2) ** m,
                "distinct": len(set(map(tuple, pts))),
                "valid_here": valid(pts, q, m),
                "walks": {w["start"]: [w.get("start_size"), w["best"]] for w in r["walks"]},
                "stated": stated}
        s = data["sym-v1.json"]["result"]
        K = k23()
        rep["sym"] = {"stabiliser_order": s["stabiliser_order"],
                      "listed": len(s["stabiliser"]),
                      "maps_onto_here": [{apply_map(g, pt) for pt in K} == K for g in s["stabiliser"]],
                      "group_order": s["group_order"], "orbit_size": s["orbit_size"],
                      "group_order_here": 6 * 11232 * 729}
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "results-check-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        for f, e in rep["errors"].items():
            self.assertEqual(e, {}, f)
        for key, d in rep["cases"].items():
            self.assertTrue(d["valid_here"], key)
            self.assertEqual(d["distinct"], d["best"], key)
            self.assertEqual(d["best"], d["stated"], key)
            self.assertEqual(d["dvir"], d["dvir_here"], key)
            for name, (s0, b) in d["walks"].items():
                self.assertGreaterEqual(b, d["stated"], (key, name))
        for key in ("q5_m2", "q7_m2", "q5_m3"):
            self.assertEqual(rep["cases"][key]["best"], rep["cases"][key]["dvir"], key)
        sy = rep["sym"]
        self.assertEqual(sy["stabiliser_order"], 2)
        self.assertEqual(sy["listed"], 2)
        self.assertTrue(all(sy["maps_onto_here"]))
        self.assertEqual(sy["group_order"], sy["group_order_here"])
        self.assertEqual(sy["orbit_size"] * 2, sy["group_order"])


if __name__ == "__main__":
    unittest.main()
