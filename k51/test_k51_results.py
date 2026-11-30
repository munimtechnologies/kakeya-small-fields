# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-checks what k51/RESULT.md states from the stored gate outputs k51/results/g1-v1.json,
k51/results/g2-v1.json and k50/results/exact-b-v1.json:
  * both runs used the exact50.py in this repository (SHA-256), passed the controls, and g1
    reproduced k50's counts for cells (6,6) and (6,7) exactly;
  * every recorded unit's first slice A is the representative of that index, recomputed here
    with exact50.reps_with_zero;
  * cell (6,9) is complete (k50 representatives 0..10 plus g1 11..26) and cell (7,7) is
    complete (g1, all 58), with no set found anywhere; with k50 this means no almost Kakeya
    set in F_5^3 with at most 44 points has a slice of at most 6 points, and none whose two
    smallest slices both have 7 points."""
import hashlib
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_K50 = os.path.join(os.path.dirname(_HERE), "k50")
for _p in (_HERE, _K50):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import exact50 as E  # noqa: E402


def load(path):
    with open(path) as fh:
        return json.load(fh)


def cells_needed(a, q=5, N=25, T=44):
    out = []
    b = max(a, -(-N // a))
    while a + (q - 1) * b <= T:
        out.append((a, b))
        b += 1
    return out


class TestK51Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g1 = load(os.path.join(_HERE, "results", "g1-v1.json"))
        cls.g2 = load(os.path.join(_HERE, "results", "g2-v1.json"))
        cls.k50b = load(os.path.join(_K50, "results", "exact-b-v1.json"))
        with open(os.path.join(_K50, "exact50.py"), "rb") as fh:
            cls.sha = hashlib.sha256(fh.read()).hexdigest()
        sp = E.Space(5, 2)
        gens = sp.gl_generators()
        cls.reps = {a: E.reps_with_zero(sp, a, gens) for a in (6, 7, 8)}

    def test_method(self):
        for r in (self.g1, self.g2):
            self.assertEqual(r["errors"], {})
            self.assertEqual(r["exact50_sha256"], self.sha)
            self.assertTrue(r["controls_ok"])
        for key, r in self.g1["reproduction"].items():
            self.assertEqual(r["units"], 27, key)
            self.assertEqual((r["b_sets"], r["canonical"]), (r["k50_b_sets"], r["k50_canonical"]))
            self.assertEqual(r["found"], 0)
        self.assertEqual({a: len(R) for a, R in self.reps.items()}, {6: 27, 7: 58, 8: 116})

    def test_units_are_the_representatives(self):
        for r in (self.g1, self.g2):
            for u in r["units"] + r["partial"]:
                if u.get("rep") is None:
                    continue
                self.assertEqual(u["A"], self.reps[u["a"]][u["rep"]], (u["a"], u["b"], u["rep"]))
                self.assertEqual(u["reps_total"], len(self.reps[u["a"]]))
                self.assertEqual(u["found"], [])

    def test_coverage(self):
        self.assertEqual(cells_needed(6), [(6, 6), (6, 7), (6, 8), (6, 9)])
        self.assertEqual(cells_needed(7), [(7, 7), (7, 8), (7, 9)])
        cells = {(c["a"], c["b"]): c for c in self.k50b["parts"]["a6"]["stats"]["cells"]}
        self.assertIsNone(self.k50b["parts"]["a6"]["best_found"])
        for b in (6, 7, 8):
            self.assertTrue(cells[(6, b)]["done"])
        self.assertEqual(cells[(6, 9)]["reps_done"], 11)  # reps 0..10, in the same order
        done = {}
        for r in (self.g1, self.g2):
            for u in r["units"]:
                done.setdefault((u["a"], u["b"]), set()).add(u["rep"])
        self.assertEqual(set(range(11)) | done[(6, 9)], set(range(27)))
        self.assertEqual(done[(7, 7)], set(range(58)))
        # Cells still open after g1/g2 (finished representatives so far):
        self.assertEqual(len(done[(7, 8)]), 10)
        self.assertEqual(len(done[(7, 9)]), 1)
        self.assertEqual(len(done[(8, 8)]), 5)
        self.assertNotIn((8, 9), done)


if __name__ == "__main__":
    unittest.main()
