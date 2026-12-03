# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored re-check of k61 batches ze-v1 (cell (8,8), orbits 0-57) and zf-v1 (cell (8,8),
orbits 58-115 planned), made on the publish gate on 2026-12-03 by test_k61_e.py and
test_k61_f.py with the committed k61/x61.py.

What the reports say, re-checked here from the unit lists:
- both made by the committed x61.py, x59.py and exact50.py (sha256, any line ending);
- no errors; ze-v1 finished all 58 planned orbits; zf-v1 finished orbits 58-94 (37), left
  95-100 partial and 101-115 not run when its 515 s limit hit;
- each finished orbit's (b_sets, canonical) pair occurs in kak60's (8,8) multiset, and the
  95 finished orbits together are a sub-multiset of it;
- best_rest completed a first and second slice to an almost Kakeya set of at most 46 points
  in exactly one orbit, 89 (first slice {0,1,2,5,6,7,15,17}, invariants (184208, 23026)), in
  exactly one translation class, with 46 points and no fewer; the example it returned is
  re-tested here literally: 46 points, almost Kakeya, not Kakeya, slice square sum 428 < 447.
  kak60 found its 16 leaves in the same orbit.
Orbits 95-115 are filed again as zg-v1 (test_k61_g.py)."""
import hashlib
import json
import os
import sys
import unittest
from collections import Counter

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_HERE)
for _p in (_HERE, os.path.join(ROOT, "k59"), os.path.join(ROOT, "k50")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import exact50 as E  # noqa: E402
import x59 as X59  # noqa: E402

K60_LABELS = ("ya-v1", "yb-v1", "yc-v1", "yd-v1", "ye-v1", "yf-v1", "yg-v1", "ym-v1", "yn-v1")


def sha_variants(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(raw).hexdigest(), hashlib.sha256(lf).hexdigest(),
            hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()}


def load(path):
    with open(path) as fh:
        return json.load(fh)


class TestK61Stored3(unittest.TestCase):
    def setUp(self):
        self.k60 = Counter()
        n = 0
        for lab in K60_LABELS:
            for u in load(os.path.join(ROOT, "k60", "results", lab + ".json"))["units"]:
                if u["status"] == "done" and (u["a"], u["b"]) == (8, 8):
                    self.k60[(u["b_sets"], u["canonical"])] += 1
                    n += 1
        self.assertEqual(n, 116)
        self.ze = load(os.path.join(_HERE, "results", "ze-v1.json"))
        self.zf = load(os.path.join(_HERE, "results", "zf-v1.json"))

    def common(self, r, label, first, last):
        self.assertEqual(r["label"], label)
        self.assertEqual(r["runner"], "k61/x61")
        self.assertEqual((r["q"], r["m"], r["T"]), (5, 2, 46))
        self.assertEqual(r["plan"], [[8, 8, list(range(first, last))]])
        self.assertIn(r["x61_sha256"], sha_variants(os.path.join(_HERE, "x61.py")))
        self.assertIn(r["x59_sha256"], sha_variants(os.path.join(ROOT, "k59", "x59.py")))
        self.assertIn(r["exact50_sha256"],
                      sha_variants(os.path.join(ROOT, "k50", "exact50.py")))
        self.assertEqual(r["errors"], {})
        self.assertEqual(r["unit_errors"], [])
        self.assertEqual(r["orbit_reps"], {"8": 116})
        self.assertEqual(r["check"]["known_mismatch"], [])
        self.assertEqual(r["check"]["k60_signature_mismatch"], [])
        units = {}
        for u in r["units"]:
            self.assertEqual((u["a"], u["b"], u["status"]), (8, 8, "done"))
            self.assertNotIn(u["rep_index"], units)
            self.assertEqual(len(u["A"]), 8)
            self.assertIn((u["b_sets"], u["canonical"]), self.k60, u["rep_index"])
            units[u["rep_index"]] = u
        return units

    def test_ze(self):
        units = self.common(self.ze, "ze-v1", 0, 58)
        self.assertEqual(sorted(units), list(range(58)))
        self.assertEqual(self.ze["partial"], [])
        self.assertEqual(self.ze["not_run"], [])
        for i, u in units.items():
            self.assertEqual(u["found"], 0, i)
            self.assertIsNone(u["best"], i)
        self.assertEqual(self.ze["found_examples"], [])

    def test_zf(self):
        units = self.common(self.zf, "zf-v1", 58, 116)
        self.assertEqual(sorted(units), list(range(58, 95)))
        self.assertEqual(self.zf["partial"], [[8, 8, i] for i in range(95, 101)])
        self.assertEqual(self.zf["not_run"], [[8, 8, i] for i in range(101, 116)])
        for i, u in units.items():
            if i == 89:
                self.assertEqual((u["found"], u["best"]), (1, 46))
                self.assertEqual((u["b_sets"], u["canonical"]), (184208, 23026))
                self.assertEqual(sorted(u["A"]), sorted(
                    [[0, 0], [1, 0], [2, 0], [0, 1], [1, 1], [2, 1], [0, 3], [2, 3]]))
            else:
                self.assertEqual(u["found"], 0, i)
                self.assertIsNone(u["best"], i)

    def test_zf_example_literal(self):
        ex = self.zf["found_examples"]
        self.assertEqual(len(ex), 1)
        f = ex[0]
        self.assertEqual((f["a"], f["b"], f["rep_index"]), (8, 8, 89))
        pts = [tuple(p) for p in f["points"]]
        self.assertEqual(len(set(pts)), 46)
        prof = [sum(1 for p in pts if p[0] == t) for t in range(5)]
        self.assertEqual(prof, f["profile"])
        self.assertEqual(sum(s * s for s in prof), 428)
        self.assertLess(sum(s * s for s in prof), 447)
        self.assertTrue(E.literal_check(5, 2, pts))
        self.assertFalse(X59.is_kakeya_literal(5, 3, pts))
        # slice 0 is orbit 89's first slice {0,1,2,5,6,7,15,17} (x = c0 + 5 c1)
        s0 = sorted(p[1] + 5 * p[2] for p in pts if p[0] == 0)
        self.assertEqual(s0, [0, 1, 2, 5, 6, 7, 15, 17])

    def test_sub_multiset(self):
        done = list(self.common(self.ze, "ze-v1", 0, 58).values())
        done += list(self.common(self.zf, "zf-v1", 58, 116).values())
        sig = Counter((u["b_sets"], u["canonical"]) for u in done)
        self.assertEqual(len(done), 95)
        self.assertEqual(sig - self.k60, Counter())


if __name__ == "__main__":
    unittest.main()
