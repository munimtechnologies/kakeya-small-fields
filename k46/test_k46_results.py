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
Writes OUT/results-check-v1.json before asserting."""
import json
import os
import unittest
from itertools import product

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")
OUT = os.environ.get("K46_OUT") or r"E:\MV2-Pursuit\work\20261129T212937Z-mathematics\gate-out\k46"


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


class TestK46Results(unittest.TestCase):
    def test_results(self):
        runs = {}
        for part in ("a", "b", "c"):
            with open(os.path.join(RES, "tri-%s-v1.json" % part)) as fh:
                runs[part] = json.load(fh)
        rep = {"label": "results-check-v1", "parts": {}, "products": {}}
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
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "results-check-v1.json"), "w") as fh:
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


if __name__ == "__main__":
    unittest.main()
