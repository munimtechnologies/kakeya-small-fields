# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored re-check of k62 batch ea-v1: every completion of orbit 89 of cell (8,8) at 46 points.

ea-v1 ran on the publish gate on 2026-12-03 (test_k62_a.py, committed ee26ea9) with the
committed k62/enum62.py.  Its report is committed here as k62/results/ea-v1.json.

What is re-checked here, without importing any search code (own literal checkers below):
- provenance: made by the committed enum62.py, exact50.py and x59.py (sha256, any line ending);
  no errors; all four parts done, each saw the orbit's 184,208 admissible second slices in
  23,026 translation classes, and the parts' own shares add up to 23,026; no overflow;
- controls passed (agreement with best_rest on F_3^3 at 11 and 12 and F_5^2 at 14 and 15;
  Dvir's last three slices re-found from his first two, Dvir's set not Kakeya);
- exactly one class has completions, and its leaves are 16 distinct sets of exactly 46 points;
- for EVERY leaf, recomputed from its points: 46 distinct points of F_5^3; slice 0 is orbit 89's
  first slice and slice 1 is the class's second slice; profile (8, 8, 10, 10, 10), slice square
  sum 428 < 447; every later slice has at least 8 points; it is an almost Kakeya set (a full
  line (t, x + t u) for each of the 25 non-horizontal directions u); it is NOT a Kakeya set (at
  least one of the 31 directions has no full line); and the double-count identity holds:
  the 31 plane-family square sums add up to 31 * 46 + 6 * 46 * 45 = 13846;
- the class is the one the second program x61 found in orbit 89 (zf-v1's example has the same
  first two slices), and the leaf count 16 equals kak60's count for that orbit (yn-v1)."""
import hashlib
import itertools
import json
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_HERE)
Q = 5
ORBIT89_A = sorted([(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 3), (2, 3)])


def sha_variants(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(raw).hexdigest(), hashlib.sha256(lf).hexdigest(),
            hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()}


def load(path):
    with open(path) as fh:
        return json.load(fh)


def directions3(q):
    """The q^2 + q + 1 projective directions of F_q^3 (first nonzero coordinate 1)."""
    return [d for d in itertools.product(range(q), repeat=3)
            if any(d) and [x for x in d if x][0] == 1]


def is_kakeya(pts, q=Q):
    P = set(pts)
    for d in directions3(q):
        if not any(all(tuple((p[j] + s * d[j]) % q for j in range(3)) in P for s in range(q))
                   for p in P):
            return False
    return True


def is_almost_kakeya(pts, q=Q):
    """A full line {(t, x + t u) : t in F_q} for every u in F_q^2."""
    P = set(pts)
    for u in itertools.product(range(q), repeat=2):
        if not any(all((t, (x0 + t * u[0]) % q, (x1 + t * u[1]) % q) in P for t in range(q))
                   for x0 in range(q) for x1 in range(q)):
            return False
    return True


def plane_square_sums(pts, q=Q):
    out = []
    for n in directions3(q):
        cnt = [0] * q
        for p in pts:
            cnt[sum(a * b for a, b in zip(n, p)) % q] += 1
        out.append(sum(c * c for c in cnt))
    return out


def slice_set(pts, t):
    return sorted((p[1], p[2]) for p in pts if p[0] == t)


class TestK62Stored(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = load(os.path.join(_HERE, "results", "ea-v1.json"))

    def test_provenance_parts_controls(self):
        r = self.r
        self.assertEqual(r["label"], "ea-v1")
        self.assertEqual(r["runner"], "k62/enum62")
        self.assertEqual((r["q"], r["m"], r["T"]), (5, 2, 46))
        self.assertEqual(r["cell"], [8, 8])
        self.assertEqual(r["orbit"], 89)
        self.assertEqual(r["errors"], {})
        self.assertEqual(r["unit_errors"], [])
        self.assertIn(r["enum62_sha256"], sha_variants(os.path.join(_HERE, "enum62.py")))
        self.assertIn(r["exact50_sha256"], sha_variants(os.path.join(ROOT, "k50", "exact50.py")))
        self.assertIn(r["x59_sha256"], sha_variants(os.path.join(ROOT, "k59", "x59.py")))
        self.assertEqual(r["orbit_reps"], 116)
        self.assertEqual(sorted(tuple(c) for c in r["A_coords"]), ORBIT89_A)
        self.assertEqual(r["A"], [0, 1, 2, 5, 6, 7, 15, 17])
        # x = c0 + 5 c1 numbering, as in kak60's representative
        self.assertEqual(sorted((x % 5, x // 5) for x in r["A"]), ORBIT89_A)
        parts = r["parts"]
        self.assertEqual(sorted(p["part"] for p in parts), [0, 1, 2, 3])
        for p in parts:
            self.assertEqual((p["status"], p["parts"]), ("done", 4))
            self.assertEqual((p["b_sets"], p["canonical"]), (184208, 23026))
            self.assertFalse(p["overflow"])
        self.assertEqual(sum(p["mine"] for p in parts), 23026)
        self.assertEqual(sum(p["paths"] for p in parts), 16)
        self.assertTrue(r["controls_ok"])
        small = r["controls"]["small"]
        for name in ("F3_3_T11", "F3_3_T12", "F5_2_T14", "F5_2_T15"):
            c = small[name]
            self.assertTrue(c["ok"] and c["agree"] and c["complete"] and c["literal_ok"], name)
            self.assertFalse(c["overflow"], name)
            self.assertEqual(c["mismatch"], [], name)
        self.assertEqual(small["F3_3_T12"]["min_total"], 12)
        self.assertEqual(small["F5_2_T15"]["min_total"], 15)
        self.assertIsNone(small["F3_3_T11"]["min_total"])
        self.assertIsNone(small["F5_2_T14"]["min_total"])
        dv = r["controls"]["dvir"]
        self.assertTrue(dv["ok"] and dv["complete"] and dv["dvir_is_leaf"])
        self.assertEqual(dv["dvir_size"], 45)
        self.assertFalse(dv["dvir_kakeya"])
        self.assertEqual(dv["kakeya_leaves"], 0)

    def test_every_leaf_literally(self):
        r = self.r
        s = r["summary"]
        self.assertTrue(s["complete"])
        self.assertEqual(s["classes_searched"], 23026)
        self.assertFalse(s["overflow"])
        classes = [c for c in r["classes"] if c["leaves"]]
        self.assertEqual(len(classes), 1)
        self.assertEqual(len(r["classes"]), 1)
        cls = classes[0]
        self.assertFalse(cls["overflow"])
        B = sorted(tuple(x) for x in cls["B"])
        self.assertEqual(B, ORBIT89_A)  # the class's second slice equals the first slice
        seen = set()
        for leaf in cls["leaves"]:
            pts = [tuple(p) for p in leaf["points"]]
            self.assertEqual(len(pts), 46)
            self.assertEqual(len(set(pts)), 46)
            for p in pts:
                self.assertEqual(len(p), 3)
                self.assertTrue(all(0 <= c < Q for c in p))
            fs = frozenset(pts)
            self.assertNotIn(fs, seen)
            seen.add(fs)
            prof = [sum(1 for p in pts if p[0] == t) for t in range(Q)]
            self.assertEqual(prof, [8, 8, 10, 10, 10])
            self.assertEqual(prof, leaf["profile"])
            self.assertEqual(sum(x * x for x in prof), 428)
            self.assertLess(sum(x * x for x in prof), 447)
            self.assertEqual(slice_set(pts, 0), ORBIT89_A)
            self.assertEqual(slice_set(pts, 1), B)
            self.assertTrue(all(prof[t] >= 8 for t in range(2, Q)))
            self.assertTrue(is_almost_kakeya(pts))
            self.assertFalse(is_kakeya(pts))
            sq = plane_square_sums(pts)
            self.assertEqual(len(sq), 31)
            self.assertEqual(sum(sq), 31 * 46 + 6 * 46 * 45)
            self.assertEqual(max(sq), leaf["max_family_square_sum"])
            self.assertFalse(leaf["kakeya_literal"])
            self.assertTrue(leaf["almost_literal"])
        self.assertEqual(len(seen), 16)
        self.assertEqual(s["leaves"], 16)
        self.assertEqual(s["kakeya_leaves"], 0)
        self.assertEqual(s["profile_pass"], 0)
        self.assertEqual(s["by_total"], {"46": 16})

    def test_same_class_as_x61_and_count_as_kak60(self):
        zf = load(os.path.join(ROOT, "k61", "results", "zf-v1.json"))
        ex = zf["found_examples"]
        self.assertEqual(len(ex), 1)
        pts = [tuple(p) for p in ex[0]["points"]]
        cls = [c for c in self.r["classes"] if c["leaves"]][0]
        self.assertEqual(slice_set(pts, 0), ORBIT89_A)
        self.assertEqual(slice_set(pts, 1), sorted(tuple(x) for x in cls["B"]))
        self.assertIn(frozenset(pts), {frozenset(tuple(p) for p in lf["points"])
                                       for lf in cls["leaves"]})
        yn = load(os.path.join(ROOT, "k60", "results", "yn-v1.json"))
        u89 = [u for u in yn["units"] if (u["a"], u["b"], u["rep_index"]) == (8, 8, 89)]
        self.assertEqual(len(u89), 1)
        self.assertEqual(u89[0]["rep"], self.r["A"])
        self.assertEqual((u89[0]["b_sets"], u89[0]["canonical"]), (184208, 23026))
        self.assertEqual(u89[0]["leaves"], 16)
        self.assertEqual(u89[0]["by_total"], {"46": 16})

    def test_checkers_on_known_sets(self):
        full = list(itertools.product(range(Q), repeat=3))
        self.assertTrue(is_kakeya(full))
        self.assertTrue(is_almost_kakeya(full))
        minus_plane = [p for p in full if p[0] != 0]
        self.assertFalse(is_kakeya(minus_plane))
        self.assertEqual(sum(plane_square_sums(full)), 31 * 125 + 6 * 125 * 124)


if __name__ == "__main__":
    unittest.main()
