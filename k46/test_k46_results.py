# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k46 results re-check (no code imported from tri.py or indep.py).

Reads results/tri-a-v1.json, tri-b-v1.json, tri-c-v1.json and checks:
  * all three parts report complete with no errors; parts a (smallest slice <= 5) and
    b (smallest slice 6) found nothing with at most 23 points;
  * part c (smallest slice 7) found a set and its stored 23 points, split by first coordinate
    into slices of sizes 7, 8, 8, hold a line {(t, x + t u)} in each of the 27 directions
    (1, u), checked here with plain mod-3 arithmetic;
  * after that find, part c's bound was 22 and it still finished every orbit representative
    with middle slice 7, the only shape left (7 + 2 * 7 = 21 <= 22 < 7 + 2 * 8);
  * products: the slice triple of the 23-point set times Dvir's slice triples, and times a
    permuted copy of itself, give almost Kakeya sets in F_3^5, F_3^6, F_3^7 with 46, 92 and
    176 points (Dvir's sets: 48, 96, 192), each checked line by line.

Since v2 it also reads results/indep-1-v1.json ... indep-5-v1.json, the separately written
search (indep.py) at T = 22, and checks:
  * every part reports complete, no errors, T = 22 and nothing found;
  * together the parts cover every possible smallest-slice size: 3, 4, 5 (part 1), 6 (parts
    2 and 3), 7 (parts 4 and 5).  Sizes 1 and 2 are impossible because every u in F_3^3 is
    b - a with a in A, b in B, so |A| |B| >= 27 while |B| <= (22 - |A|) / 2; sizes 8 and more
    are impossible because 3 * 8 > 22.  Both facts are re-derived here by arithmetic;
  * for sizes 6 and 7 the two halves' representative ranges are [0, k) and [k, R) where R is
    the number of orbit representatives, and each part lists every representative in its range
    as finished; for sizes 3-5 every representative is finished;
  * every orbit list accounts for all C(27, a) subsets;
  * part 1's method checks (F_3^2: 6 found, none at 5; F_3^3: 12 found, none at 11);
  * part 5's positive control at T = 23 found a set of 23 points, re-checked here line by line.
Writes OUT/results-check-v2.json before asserting."""
import json
import os
import unittest
from itertools import product
from math import comb

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")
OUT = os.environ.get("K46_OUT") or r"E:\MV2-Pursuit\work\20261130T004335Z-mathematics\gate-out\k46"

INDEP_PARTS = {1: ([3, 4, 5], None), 2: ([6], [0, 5]), 3: ([6], [5, 10]),
               4: ([7], [0, 8]), 5: ([7], [8, 16])}


def slices_of(points):
    sl = {0: set(), 1: set(), 2: set()}
    for p in points:
        sl[p[0]].add(tuple(p[1:]))
    return sl[0], sl[1], sl[2]


def almost_kakeya(A, B, C, m):
    """Every u in F_3^m: some x in A with x + u in B and x + 2u in C."""
    for u in product(range(3), repeat=m):
        if not any(tuple((x[j] + u[j]) % 3 for j in range(m)) in B and
                   tuple((x[j] + 2 * u[j]) % 3 for j in range(m)) in C for x in A):
            return False
    return True


def times(S, T):
    return {s + t for s in S for t in T}


def dvir_triple(m):
    """Slices of Dvir's set {(t, u^2 + t u)} in F_3^(m+1)."""
    return tuple({tuple((c * c + t * c) % 3 for c in u) for u in product(range(3), repeat=m)}
                 for t in range(3))


def feasible_smallest_slices(T, N):
    """Smallest-slice sizes a for which some a <= b <= c, a + b + c <= T, a * b >= N exist."""
    out = []
    for a in range(1, T + 1):
        if any(a * b >= N for b in range(a, (T - a) // 2 + 1)):
            out.append(a)
    return out


class TestK46Results(unittest.TestCase):
    def test_results(self):
        runs = {}
        for part in ("a", "b", "c"):
            with open(os.path.join(RES, "tri-%s-v1.json" % part)) as fh:
                runs[part] = json.load(fh)
        rep = {"label": "results-check-v2", "parts": {}, "products": {}, "indep": {}}
        for part, r in runs.items():
            mn = r["main"]
            rep["parts"][part] = {"complete": mn["complete"], "T": mn["T"],
                                  "a_values": mn["a_values"], "best_found": mn["best_found"],
                                  "errors": r["errors"]}
        c = runs["c"]["main"]
        A, B, C = slices_of(c["points"])
        rep["set23"] = {"size": len(c["points"]), "distinct": len(set(map(tuple, c["points"]))),
                        "slice_sizes": [len(A), len(B), len(C)],
                        "ok": almost_kakeya(A, B, C, 3)}
        pairs_b7 = sorted(p[1] for p in c["stats"]["pairs_done"] if p[0] == 7 and p[2] == 7)
        rep["c_reps"] = c["stats"]["reps"]["7"]
        rep["c_pairs_b7"] = pairs_b7
        D1 = dvir_triple(1)
        D2 = dvir_triple(2)
        cases = {
            "n5": ((times(A, D1[0]), times(B, D1[1]), times(C, D1[2])), 4, 48),
            "n6": ((times(A, D2[0]), times(B, D2[1]), times(C, D2[2])), 5, 96),
            "n7": ((times(A, B), times(B, A), times(C, C)), 6, 192),
        }
        for key, ((X, Y, Z), m, dvir) in cases.items():
            rep["products"][key] = {"size": len(X) + len(Y) + len(Z),
                                    "slice_sizes": [len(X), len(Y), len(Z)],
                                    "dvir": dvir, "ok": almost_kakeya(X, Y, Z, m)}
        rep["dvir_sizes_checked"] = {str(m + 1): sum(len(s) for s in dvir_triple(m))
                                     for m in (1, 2, 3)}

        # ---- independent search (indep.py), T = 22 ----
        rep["feasible_smallest_slices_T22"] = feasible_smallest_slices(22, 27)
        ind = {}
        for i in INDEP_PARTS:
            with open(os.path.join(RES, "indep-%d-v1.json" % i)) as fh:
                ind[i] = json.load(fh)
        covered_a = set()
        done = {}
        nreps = {}
        for i, (avals, rr) in INDEP_PARTS.items():
            r = ind[i]
            mn = r["main"]
            orbit_ok = all(o["covered"] == o["expected"] == o["sizes_sum"] == comb(27, int(a))
                           for a, o in mn["stats"]["orbits"].items())
            for a, o in mn["stats"]["orbits"].items():
                nreps[int(a)] = o["reps"]
            for a, idx, _b in mn["stats"]["A_done"]:
                done.setdefault(a, set()).add(idx)
            covered_a |= set(mn["a_values"])
            rep["indep"][str(i)] = {"complete": mn["complete"], "found": mn["found"],
                                    "T": mn["T"], "a_values": mn["a_values"],
                                    "rep_range": mn["rep_range"], "orbit_ok": orbit_ok,
                                    "errors": r["errors"], "seconds": mn["seconds"],
                                    "statement": mn.get("statement")}
        rep["indep_reps"] = {str(a): n for a, n in sorted(nreps.items())}
        rep["indep_done"] = {str(a): sorted(s) for a, s in sorted(done.items())}
        rep["indep_covered_a"] = sorted(covered_a)
        chk = ind[1]["checks"]
        rep["indep_method"] = {k: {"found": v["found"], "size": v.get("size"),
                                   "complete": v["complete"],
                                   "literal_ok": v.get("literal_ok")} for k, v in chk.items()}
        ctl = ind[5]["control"]
        cA, cB, cC = slices_of(ctl["points"])
        rep["indep_control"] = {"found": ctl["found"], "size": ctl["size"],
                                "points": len(set(map(tuple, ctl["points"]))),
                                "slice_sizes": [len(cA), len(cB), len(cC)],
                                "ok_here": almost_kakeya(cA, cB, cC, 3)}

        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "results-check-v2.json"), "w") as fh:
            json.dump(rep, fh, indent=1)

        for part, p in rep["parts"].items():
            self.assertTrue(p["complete"], part)
            self.assertEqual(p["T"], 23, part)
            self.assertEqual(p["errors"], {}, part)
        self.assertEqual(rep["parts"]["a"]["a_values"], [1, 2, 3, 4, 5])
        self.assertEqual(rep["parts"]["b"]["a_values"], [6])
        self.assertEqual(rep["parts"]["c"]["a_values"], [7])
        self.assertIsNone(rep["parts"]["a"]["best_found"])
        self.assertIsNone(rep["parts"]["b"]["best_found"])
        self.assertEqual(rep["parts"]["c"]["best_found"], 23)
        self.assertEqual(c["found_sequence"] if "found_sequence" in c else
                         c["stats"]["found_sequence"], [23])
        s = rep["set23"]
        self.assertEqual((s["size"], s["distinct"]), (23, 23))
        self.assertEqual(s["slice_sizes"], [7, 8, 8])
        self.assertTrue(s["ok"])
        self.assertEqual(pairs_b7, list(range(rep["c_reps"])))
        self.assertEqual(rep["dvir_sizes_checked"], {"2": 6, "3": 12, "4": 24})
        for key, size in (("n5", 46), ("n6", 92), ("n7", 176)):
            self.assertEqual(rep["products"][key]["size"], size, key)
            self.assertTrue(rep["products"][key]["ok"], key)

        # independent search: complete, empty, and covering every feasible smallest slice
        self.assertEqual(rep["feasible_smallest_slices_T22"], [3, 4, 5, 6, 7])
        for i, (avals, rr) in INDEP_PARTS.items():
            p = rep["indep"][str(i)]
            self.assertEqual(p["errors"], {}, i)
            self.assertTrue(p["complete"], i)
            self.assertFalse(p["found"], i)
            self.assertEqual(p["T"], 22, i)
            self.assertEqual(p["a_values"], avals, i)
            self.assertEqual(p["rep_range"], rr, i)
            self.assertTrue(p["orbit_ok"], i)
        self.assertEqual(rep["indep_covered_a"], [3, 4, 5, 6, 7])
        for a in (3, 4, 5):
            self.assertEqual(rep["indep_done"][str(a)], list(range(nreps[a])), a)
        self.assertEqual(nreps[6], 10)
        self.assertEqual(nreps[7], 16)
        self.assertEqual(rep["indep_done"]["6"], list(range(10)))
        self.assertEqual(rep["indep_done"]["7"], list(range(16)))
        mth = rep["indep_method"]
        self.assertEqual((mth["m1_T6"]["found"], mth["m1_T6"]["size"]), (True, 6))
        self.assertEqual((mth["m2_T12"]["found"], mth["m2_T12"]["size"]), (True, 12))
        self.assertTrue(mth["m1_T6"]["literal_ok"] and mth["m2_T12"]["literal_ok"])
        self.assertFalse(mth["m1_T5"]["found"])
        self.assertFalse(mth["m2_T11"]["found"])
        self.assertTrue(all(v["complete"] for v in mth.values()))
        ic = rep["indep_control"]
        self.assertTrue(ic["found"])
        self.assertEqual((ic["size"], ic["points"]), (23, 23))
        self.assertTrue(ic["ok_here"])


if __name__ == "__main__":
    unittest.main()
