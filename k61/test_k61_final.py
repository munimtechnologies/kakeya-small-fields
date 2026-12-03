# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Final stored check for k61/RESULT.md: every Kakeya set in F_5^3 has at least 47 points.

This asserts, from the committed reports only (no search is run here), every computed fact the
argument in k61/RESULT.md rests on, by two routes that share no search code.

Hand facts, recomputed here by brute force:
  (H1) double count: for a 46-point set the 31 plane families' square sums add up to
       31 * 46 + 6 * 46 * 45 = 13846, so in some frame the slice square sum is >= 447;
  (H2) the 46-point slice profiles (pairwise products >= 25) with square sum >= 447 have their
       two smallest slices in exactly the 18 KEPT cells;
  (H3) tightness: if a 45-point profile plus one point in any slice reaches 447, its two smallest
       slices lie in a KEPT cell.

Route 1 (first program, kak60 = kak58 + indep52): the nine k60 reports cover every orbit of every
KEPT cell, with counts equal to k50-k52's; the only leaves (unions of non-horizontal lines with
at most 46 points) are 16 in orbit 89 of cell (8,8), all with 46 points, none with square sum
>= 447, none Kakeya (Case A and Case B hits: 0).

Route 2 (second program, x61 = exact50.best_rest, then k62 = best_rest listing every leaf):
the six x61 reports za, zc, zd, ze, zf, zg cover every orbit of every KEPT cell exactly once
(zf's partial and unrun orbits were all re-run in zg), with the same per-orbit (b_sets,
canonical) multiset as kak60 and the same cell counts; best_rest completes a first and second
slice to an almost Kakeya set of at most 46 points in ONE translation class only, in orbit 89
of (8,8), and never below 46.  By (H3) a 46-point Kakeya set is therefore tight and equals one
of the completions of that class; k62's ea-v1 lists all 16 and none is Kakeya
(k62/test_k62_stored.py re-tests each leaf literally)."""
import hashlib
import json
import os
import sys
import unittest
from collections import Counter

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_HERE)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

KEPT = [(3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7), (5, 8),
        (5, 9), (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8), (8, 8)]
REPS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}
KNOWN = {
    (3, 9): (0, 0), (3, 10): (1256, 132),
    (4, 7): (7, 1), (4, 8): (288, 36), (4, 9): (10827, 1203), (4, 10): (157890, 15817),
    (5, 5): (631, 135), (5, 6): (7650, 1275), (5, 7): (47404, 6772),
    (5, 8): (226888, 28361), (5, 9): (980019, 108891),
    (6, 6): (11856, 1976), (6, 7): (150010, 21430), (6, 8): (1212192, 151524),
    (6, 9): (5630130, 625570),
    (7, 7): (1096207, 156601), (7, 8): (6476288, 809536),
    (8, 8): (21939440, 2742430),
}
K60_LABELS = ("ya-v1", "yb-v1", "yc-v1", "yd-v1", "ye-v1", "yf-v1", "yg-v1", "ym-v1", "yn-v1")
X61_LABELS = ("za-v1", "zc-v1", "zd-v1", "ze-v1", "zf-v1", "zg-v1")
ORBIT89_A = sorted([[0, 0], [1, 0], [2, 0], [0, 1], [1, 1], [2, 1], [0, 3], [2, 3]])
THR = 447


def sha_variants(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(raw).hexdigest(), hashlib.sha256(lf).hexdigest(),
            hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()}


def load(path):
    with open(path) as fh:
        return json.load(fh)


def profiles(total, q=5, n_plane=25):
    """Non-decreasing q-tuples of slice sizes 1..n_plane with the given total whose two
    smallest entries have product >= n_plane (then every pair does)."""
    out = []

    def rec(prefix, lo, left):
        k = len(prefix)
        if k == q:
            if left == 0:
                out.append(tuple(prefix))
            return
        for s in range(lo, min(n_plane, left) + 1):
            if (q - k) * s > left:
                break
            if k == 1 and prefix[0] * s < n_plane:
                continue
            rec(prefix + [s], s, left - s)
    rec([], 1, total)
    return out


class TestK61Final(unittest.TestCase):
    # ------------------------------------------------------------------ hand facts
    def test_H1_double_count(self):
        total = 31 * 46 + 6 * 46 * 45
        self.assertEqual(total, 13846)
        self.assertEqual(-(-total // 31), THR)
        # a point lies on 31 planes; a pair of distinct points on 6 (one per normal orthogonal
        # to their difference): count normals of F_5^3 orthogonal to a fixed nonzero vector
        normals = [d for d in ((a, b, c) for a in range(5) for b in range(5) for c in range(5))
                   if any(d) and [x for x in d if x][0] == 1]
        self.assertEqual(len(normals), 31)
        for v in ((1, 0, 0), (0, 1, 2), (1, 1, 1), (2, 3, 4)):
            self.assertEqual(sum(1 for n in normals
                                 if sum(a * b for a, b in zip(n, v)) % 5 == 0), 6)

    def test_totals_quoted_in_result(self):
        self.assertEqual(sum(REPS[a] for a, _ in KEPT), 419)
        self.assertEqual(sum(v[0] for v in KNOWN.values()), 37948983)
        self.assertEqual(sum(v[1] for v in KNOWN.values()), 4671690)

    def test_H2_kept_cells(self):
        cells = sorted({p[:2] for p in profiles(46) if sum(s * s for s in p) >= THR})
        self.assertEqual(cells, KEPT)

    def test_H3_tightness(self):
        hit = set()
        for p in profiles(45):
            sq = sum(s * s for s in p)
            for s in p:
                if sq + 2 * s + 1 >= THR:
                    self.assertIn(p[:2], KEPT, p)
                    hit.add(p)
        self.assertIn((6, 9, 9, 9, 12), hit)
        self.assertIn((8, 8, 8, 8, 13), hit)

    # ------------------------------------------------------------------ route 1: kak60
    def test_route1_kak60(self):
        units = {}
        for lab in K60_LABELS:
            r = load(os.path.join(ROOT, "k60", "results", lab + ".json"))
            self.assertEqual(r["errors"], {}, lab)
            self.assertEqual(r["unit_errors"], [], lab)
            self.assertEqual(r["not_run"], [], lab)
            self.assertEqual((r["q"], r["m"], r["T"], r["thr"]), (5, 2, 46, THR), lab)
            self.assertEqual(r["check"]["hits_total"], 0, lab)
            for u in r["units"]:
                key = (u["a"], u["b"], u["rep_index"])
                self.assertNotIn(key, units, key)
                self.assertEqual(u["status"], "done", key)
                units[key] = u
        for a, b in KEPT:
            idx = sorted(i for (x, y, i) in units if (x, y) == (a, b))
            self.assertEqual(idx, list(range(REPS[a])), (a, b))
            self.assertEqual((sum(units[(a, b, i)]["b_sets"] for i in idx),
                              sum(units[(a, b, i)]["canonical"] for i in idx)), KNOWN[(a, b)])
        self.assertEqual(len(units), sum(REPS[a] for a, _ in KEPT))
        leafy = {k: u["leaves"] for k, u in units.items() if u["leaves"]}
        self.assertEqual(leafy, {(8, 8, 89): 16})
        u = units[(8, 8, 89)]
        self.assertEqual(u["by_total"], {"46": 16})
        for f in ("profile_pass", "caseA_kakeya", "caseB_kakeya", "hits_total", "below_T1",
                  "at_T1", "u_kakeya"):
            self.assertEqual(sum(v[f] for v in units.values()), 0, f)

    # ------------------------------------------------------------------ route 2: x61 + k62
    def test_route2_x61_covers_all_cells(self):
        s61 = sha_variants(os.path.join(_HERE, "x61.py"))
        s50 = sha_variants(os.path.join(ROOT, "k50", "exact50.py"))
        s59 = sha_variants(os.path.join(ROOT, "k59", "x59.py"))
        units = {}
        for lab in X61_LABELS:
            r = load(os.path.join(_HERE, "results", lab + ".json"))
            self.assertEqual(r["label"], lab)
            self.assertEqual(r["runner"], "k61/x61")
            self.assertEqual((r["q"], r["m"], r["T"]), (5, 2, 46), lab)
            self.assertIn(r["x61_sha256"], s61, lab)
            self.assertIn(r["exact50_sha256"], s50, lab)
            self.assertIn(r["x59_sha256"], s59, lab)
            self.assertEqual(r["errors"], {}, lab)
            self.assertEqual(r["unit_errors"], [], lab)
            for u in r["units"]:
                key = (u["a"], u["b"], u["rep_index"])
                self.assertNotIn(key, units, (lab, key))
                self.assertEqual(u["status"], "done", key)
                self.assertEqual(len(u["A"]), u["a"], key)
                units[key] = u
            for k in r["partial"] + r["not_run"]:
                self.assertEqual(lab, "zf-v1", (lab, k))
        # zf-v1's unfinished orbits 95-115 are exactly zg-v1's plan, all done there
        zg = load(os.path.join(_HERE, "results", "zg-v1.json"))
        self.assertEqual(zg["plan"], [[8, 8, list(range(95, 116))]])
        self.assertEqual(zg["partial"], [])
        self.assertEqual(zg["not_run"], [])
        self.assertTrue(zg["combined88"]["complete"])
        k60 = {}
        for lab in K60_LABELS:
            for u in load(os.path.join(ROOT, "k60", "results", lab + ".json"))["units"]:
                k60.setdefault((u["a"], u["b"]), []).append((u["b_sets"], u["canonical"]))
        for a, b in KEPT:
            idx = sorted(i for (x, y, i) in units if (x, y) == (a, b))
            self.assertEqual(idx, list(range(REPS[a])), (a, b))
            sig = [(units[(a, b, i)]["b_sets"], units[(a, b, i)]["canonical"]) for i in idx]
            self.assertEqual((sum(s[0] for s in sig), sum(s[1] for s in sig)), KNOWN[(a, b)])
            self.assertEqual(Counter(sig), Counter(k60[(a, b)]), (a, b))
        self.assertEqual(len(units), 419)
        found = {k: (u["found"], u["best"]) for k, u in units.items() if u["found"]}
        self.assertEqual(found, {(8, 8, 89): (1, 46)})
        for k, u in units.items():
            if k != (8, 8, 89):
                self.assertIsNone(u["best"], k)
        u = units[(8, 8, 89)]
        self.assertEqual(sorted(u["A"]), ORBIT89_A)
        self.assertEqual((u["b_sets"], u["canonical"]), (184208, 23026))

    def test_route2_k62_lists_the_class(self):
        r = load(os.path.join(ROOT, "k62", "results", "ea-v1.json"))
        self.assertIn(r["enum62_sha256"], sha_variants(os.path.join(ROOT, "k62", "enum62.py")))
        self.assertEqual((r["cell"], r["orbit"]), ([8, 8], 89))
        self.assertEqual(sorted(r["A_coords"]), ORBIT89_A)
        self.assertTrue(r["controls_ok"])
        s = r["summary"]
        self.assertTrue(s["complete"])
        self.assertFalse(s["overflow"])
        self.assertEqual(s["classes_searched"], 23026)
        self.assertEqual(s["classes_with_leaves"], 1)
        self.assertEqual(s["leaves"], 16)
        self.assertEqual(s["by_total"], {"46": 16})
        self.assertEqual(s["kakeya_leaves"], 0)
        self.assertEqual(s["profile_pass"], 0)
        self.assertTrue(s["best_rest_agrees"])
        ag = r["agreement"]
        for k in ("counts_equal_kak60", "counts_equal_x61", "classes_equal_x61_found",
                  "min_equal_x61_best", "leaves_equal_kak60", "by_total_equal_kak60"):
            self.assertTrue(ag[k], k)


if __name__ == "__main__":
    unittest.main()
