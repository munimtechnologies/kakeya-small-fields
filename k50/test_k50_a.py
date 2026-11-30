# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k50 run exact-a-v1: is Dvir's 45-point almost Kakeya set smallest in F_5^3?
Part a: every set with at most 44 points whose smallest slice has at most 5 points
(Bukh-Chao lower bound 39).  Controls with proved minima, run by the same code:
F_3^2 (6), F_3^3 (12, k45), F_5^2 (15) and F_7^2 (28): at T = minimum - 1 nothing is found
and the search is complete; at T = minimum a set of exactly that size is found.
Also: enum_B is compared with brute force on two small cases, and best_rest must re-find
Dvir's three remaining slices (27 points) from Dvir's first two slices in F_5^3.
Asserts only method facts; the F_5^3 outcome (found or not, complete or not) is recorded.
Writes OUT/exact-a-v1.json before asserting."""
import json
import os
import sys
import time
import traceback
import unittest
from itertools import combinations

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import exact50  # noqa: E402

OUT = os.environ.get("K50_OUT") or r"E:\MV2-Pursuit\work\20261130T110915Z-mathematics\gate-out\k50"
LABEL = "exact-a-v1"
MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def brute_B(sp, A, b):
    need = []
    for u in range(sp.N):
        mk = 0
        for x in exact50.bits(A):
            mk |= 1 << sp.add[x][u]
        need.append(mk)
    out = set()
    for rest in combinations(range(1, sp.N), b - 1):
        B = 1
        for x in rest:
            B |= 1 << x
        if all(B & mk for mk in need):
            out.add(B)
    return need, out


def enum_check(q, m, A_list, b):
    sp = exact50.Space(q, m)
    A = 0
    for c in A_list:
        A |= 1 << sp.idx[c]
    need, brute = brute_B(sp, A, b)
    got = list(exact50.enum_B(sp.N, b, need, exact50.Clock(time.time() + 60)))
    return {"q": q, "m": m, "b": b, "brute": len(brute), "enum": len(got),
            "enum_distinct": len(set(got)), "same": set(got) == brute}


class TestK50A(unittest.TestCase):
    def test_a(self):
        rep = {"label": LABEL, "made_with": MADE, "controls": {}, "errors": {}}
        try:
            rep["enum_checks"] = [enum_check(3, 2, [(0, 0), (1, 0), (0, 1)], 4),
                                  enum_check(5, 1, [(0,), (1,), (3,)], 3),
                                  enum_check(3, 2, [(0, 0), (1, 1)], 5)]
        except Exception:
            rep["errors"]["enum_checks"] = traceback.format_exc()[-2500:]
        try:
            sp = exact50.Space(5, 2)
            S = exact50.dvir_slices(sp)
            res = exact50.best_rest(sp, exact50.bits(S[0]), S[1], 27, 9,
                                    exact50.Clock(time.time() + 60))
            rep["dvir_rest"] = {"slice_sizes": [exact50.popcount(s) for s in S],
                                "rest": None if res is None else res[0]}
        except Exception:
            rep["errors"]["dvir_rest"] = traceback.format_exc()[-2500:]
        for q, m, mn in ((3, 1, 6), (3, 2, 12), (5, 1, 15), (7, 1, 28)):
            for T in (mn - 1, mn):
                key = "q%d_m%d_T%d" % (q, m, T)
                try:
                    r = exact50.search(q, m, T, max_seconds=40.0)
                    r.pop("points", None)
                    rep["controls"][key] = r
                except Exception:
                    rep["errors"][key] = traceback.format_exc()[-2500:]
        try:
            rep["main"] = exact50.search(5, 2, 44, a_values={1, 2, 3, 4, 5}, max_seconds=330.0)
        except Exception:
            rep["errors"]["main"] = traceback.format_exc()[-2500:]
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)

        self.assertEqual(rep["errors"], {})
        for e in rep["enum_checks"]:
            self.assertTrue(e["same"], e)
            self.assertEqual(e["enum"], e["enum_distinct"], e)
        self.assertEqual(rep["dvir_rest"]["slice_sizes"], [9, 9, 9, 9, 9])
        self.assertIsNotNone(rep["dvir_rest"]["rest"])
        self.assertLessEqual(rep["dvir_rest"]["rest"], 27)
        for q, m, mn in ((3, 1, 6), (3, 2, 12), (5, 1, 15), (7, 1, 28)):
            lo = rep["controls"]["q%d_m%d_T%d" % (q, m, mn - 1)]
            hi = rep["controls"]["q%d_m%d_T%d" % (q, m, mn)]
            self.assertTrue(lo["complete"])
            self.assertIsNone(lo["best_found"])
            self.assertTrue(hi["complete"])
            self.assertEqual(hi["best_found"], mn)
            self.assertEqual(hi["minimum"], mn)
            self.assertEqual(hi["literal_size"], mn)
            self.assertTrue(hi["literal_ok"])
        main = rep["main"]
        if main["best_found"] is not None:
            # a set below Dvir's 45: must be genuine and respect Bukh-Chao (39)
            self.assertEqual(main["literal_size"], main["best_found"])
            self.assertTrue(main["literal_ok"])
            self.assertGreaterEqual(main["best_found"], 39)


if __name__ == "__main__":
    unittest.main()
