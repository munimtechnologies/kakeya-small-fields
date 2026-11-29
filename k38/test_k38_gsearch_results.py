# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-check the committed results of runs gsearch-a, gsearch-b and struct-v1 (k38/results/).

The checker here is written from scratch for this file and imports no search or checker code
of the repository: field tables from integer arithmetic (prime q) or carry-less multiplication
modulo x^3 + x + 1 / x^4 + x + 1 (q = 8, 16), directions = non-zero vectors whose first non-zero
coordinate is 1, and for each direction a scan of every point of the set for a full line.

Main claim re-checked: run gsearch-a found a Kakeya set of 128 points in F_7^3, one point below
the 129 points of the Station family (2p^3 + 7p^2 + 3)/8 for p = 3 mod 4 (arXiv:2608.23691) and
two below AlphaEvolve's (2p^3 + 7p^2 + 2p - 3)/8 = 130 at p = 7 (as quoted in that paper).
Also: every other best set of both runs, and the control numbers of struct-v1. Writes
OUT/gsearch-recheck.json and a clean copy of the 128-point set to OUT7/f7-128.json."""
import json
import os
import unittest
from math import comb

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")
OUT = os.environ.get("K38_OUT") or r"E:\MV2-Pursuit\work\20261129T030548Z-mathematics\gate-out\k38"
OUT7 = os.environ.get("K37_OUT") or r"E:\MV2-Pursuit\work\20261129T030548Z-mathematics\gate-out\k37"

BIN = {4: (2, 0b111), 8: (3, 0b1011), 16: (4, 0b10011)}
PRIME = (3, 5, 7, 11, 13)


def tables(q):
    if q in PRIME:
        A = [[(a + b) % q for b in range(q)] for a in range(q)]
        M = [[(a * b) % q for b in range(q)] for a in range(q)]
        return A, M
    k, mod = BIN[q]

    def mul(a, b):
        r = 0
        for i in range(k):
            if (b >> i) & 1:
                r ^= a << i
        for i in range(2 * k - 2, k - 1, -1):
            if (r >> i) & 1:
                r ^= mod << (i - k)
        return r
    A = [[a ^ b for b in range(q)] for a in range(q)]
    M = [[mul(a, b) for b in range(q)] for a in range(q)]
    # field sanity: every non-zero element has an inverse, no zero divisors
    for a in range(1, q):
        if sorted(M[a][1:]) != list(range(1, q)):
            raise AssertionError("not a field: %d" % q)
    return A, M


def dirs_of(q):
    out = []
    for x in range(q):
        for y in range(q):
            for z in range(q):
                v = (x, y, z)
                if v != (0, 0, 0) and next(c for c in v if c) == 1:
                    out.append(v)
    assert len(out) == q * q + q + 1
    return out


def full_lines(q, A, M, S, d):
    steps = [(M[t][d[0]], M[t][d[1]], M[t][d[2]]) for t in range(q)]
    found = set()
    for p in S:
        L = frozenset((A[p[0]][s[0]], A[p[1]][s[1]], A[p[2]][s[2]]) for s in steps)
        if len(L) == q and L <= S:
            found.add(L)
    return found


def examine(q, points, minimal=True):
    A, M = tables(q)
    S = set(tuple(p) for p in points)
    assert all(0 <= c < q for p in S for c in p)
    per = [full_lines(q, A, M, S, d) for d in dirs_of(q)]
    missing = sum(1 for L in per if not L)
    hist = {}
    for L in per:
        hist[len(L)] = hist.get(len(L), 0) + 1
    out = {"q": q, "listed": len(points), "distinct": len(S), "missing_directions": missing,
           "kakeya": missing == 0,
           "lines_per_direction": {str(k): hist[k] for k in sorted(hist)},
           "layers_z": [sum(1 for p in S if p[2] == c) for c in range(q)]}
    if minimal and missing == 0:
        out["removable"] = sum(1 for p in S if all(any(p not in L for L in Ls) for Ls in per))
    return out


def load(name):
    with open(os.path.join(RES, name)) as fh:
        return json.load(fh)


class TestGSearchResults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        a, b = load("gsearch-a.json"), load("gsearch-b.json")
        cls.a, cls.b, cls.s = a, b, load("struct-v1.json")
        rep = {"made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "checker": "test_k38_gsearch_results.py (no shared code)", "fields": {}}
        for run in (a, b):
            for qs, f in run["fields"].items():
                q = int(qs)
                best = f["best"]
                pts = best.get("pruned_points", best["points"])
                r = examine(q, pts, minimal=q <= 13)
                r["claimed_size"] = f["best_low"]
                r["reference"] = f["reference"]
                r["dvir"] = comb(q + 2, 3)
                r["group"] = best["group"]
                rep["fields"][qs] = r
        # the 128-point set of F_7^3, checked again and written out cleanly
        p7 = sorted(tuple(p) for p in a["fields"]["7"]["best"]["points"])
        S7 = set(p7)
        hand = {"(t, 5, 0)": [(t, 5, 0) for t in range(7)],
                "(1, t, 0)": [(1, t, 0) for t in range(7)],
                "(4, 5, t)": [(4, 5, t) for t in range(7)],
                "(1 + t, 5, t)": [((1 + t) % 7, 5, t) for t in range(7)]}
        rep["hand_lines_f7"] = {k: all(x in S7 for x in v) for k, v in hand.items()}
        e7 = rep["fields"]["7"]
        clean = {"title": "A Kakeya set of 128 points in F_7^3",
                 "made_with": rep["made_with"], "q": 7, "size": len(S7),
                 "found_by": "gsearch.py, run gsearch-a (k38/results/gsearch-a.json, "
                             "fields.7.best), unrestricted iterated local search, seed 7101",
                 "reference_before": {"Station (2p^3+7p^2+3)/8, arXiv:2608.23691": 129,
                                      "AlphaEvolve p = 3 mod 4 size as quoted there": 130,
                                      "classical (2p^3+10p^2-2p-2)/8": 145,
                                      "Dvir lower bound C(9,3)": 84},
                 "check": e7, "hand_lines": rep["hand_lines_f7"],
                 "points": [list(p) for p in p7]}
        os.makedirs(OUT, exist_ok=True)
        os.makedirs(OUT7, exist_ok=True)
        with open(os.path.join(OUT, "gsearch-recheck.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        with open(os.path.join(OUT7, "f7-128.json"), "w") as fh:
            json.dump(clean, fh, indent=1)
        cls.rep = rep

    def test_every_best_set_is_kakeya(self):
        for qs, r in self.rep["fields"].items():
            self.assertTrue(r["kakeya"], qs)
            self.assertEqual(r["distinct"], r["claimed_size"], qs)
            self.assertGreaterEqual(r["distinct"], r["dvir"], qs)

    def test_f7_record(self):
        r = self.rep["fields"]["7"]
        self.assertEqual(r["distinct"], 128)
        self.assertTrue(r["kakeya"])
        self.assertEqual(r["removable"], 0)
        self.assertEqual(sum(r["layers_z"]), 128)
        self.assertTrue(all(self.rep["hand_lines_f7"].values()), self.rep["hand_lines_f7"])
        # the Station's value at p = 7 really is 129, and AlphaEvolve's quoted one 130
        self.assertEqual((2 * 343 + 7 * 49 + 3) // 8, 129)
        self.assertEqual((2 * 343 + 7 * 49 + 2 * 7 - 3) // 8, 130)

    def test_controls(self):
        f = self.rep["fields"]
        self.assertEqual(f["3"]["distinct"], 13)
        self.assertEqual(f["4"]["distinct"], 28)
        self.assertEqual(f["8"]["distinct"], 174)
        self.assertEqual(f["16"]["distinct"], 1216)
        s = self.s
        for c in s["control_q4_classes"]:
            self.assertEqual(c["computed"], c["published_stabiliser"])
        self.assertEqual(s["kss8"]["stabiliser"], 8064)
        self.assertTrue(s["control_moved_copy"]["found"])


if __name__ == "__main__":
    unittest.main()
