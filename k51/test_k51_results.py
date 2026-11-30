# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-checks what k51/RESULT.md states from the stored gate outputs k51/results/g1-v1.json,
g2-v1.json, g3-v1.json, g4-v1.json and k50/results/exact-b-v1.json:
  * every run used the exact50.py in this repository (SHA-256) and passed the controls; g1
    reproduced k50's counts for cells (6,6) and (6,7) exactly, and the parallel runs g3 and g4
    reproduced cell (6,6) exactly (all 27 units);
  * every recorded unit's first slice A is the representative of that index, recomputed here
    with exact50.reps_with_zero, and no unit found a set;
  * only units with status "done" are counted (partial ones never are);
  * cells (6,9), (7,7) and (7,8) are complete, so with k50 part a: no almost Kakeya set in
    F_5^3 with at most 44 points has a slice of at most 6 points, and if its smallest slice
    has 7 points the second smallest has at least 9.  Open: (7,9), (8,8), (8,9)."""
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

RUNS = ("g1-v1", "g2-v1", "g3-v1", "g4-v1")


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
        cls.runs = {r: load(os.path.join(_HERE, "results", r + ".json")) for r in RUNS}
        cls.k50b = load(os.path.join(_K50, "results", "exact-b-v1.json"))
        with open(os.path.join(_K50, "exact50.py"), "rb") as fh:
            cls.sha = hashlib.sha256(fh.read()).hexdigest()
        sp = E.Space(5, 2)
        gens = sp.gl_generators()
        cls.reps = {a: E.reps_with_zero(sp, a, gens) for a in (6, 7, 8)}

    def test_method(self):
        for name, r in self.runs.items():
            self.assertEqual(r["errors"], {}, name)
            self.assertEqual(r["exact50_sha256"], self.sha, name)
            self.assertTrue(r["controls_ok"], name)
        for key, r in self.runs["g1-v1"]["reproduction"].items():
            self.assertEqual(r["units"], 27, key)
            self.assertEqual((r["b_sets"], r["canonical"]), (r["k50_b_sets"], r["k50_canonical"]))
            self.assertEqual(r["found"], 0)
        for name in ("g3-v1", "g4-v1"):
            r = self.runs[name]
            self.assertEqual(r["mode"], "parallel", name)
            self.assertEqual(r["unit_errors"], [], name)
            rr = r["reproduction"]["6,6"]
            self.assertEqual(rr["units"], 27, name)
            self.assertEqual((rr["b_sets"], rr["canonical"]), (11856, 1976), name)
            self.assertEqual(rr["found"], 0, name)
        self.assertEqual({a: len(R) for a, R in self.reps.items()}, {6: 27, 7: 58, 8: 116})

    def test_units_are_the_representatives(self):
        for name, r in self.runs.items():
            for u in r["units"] + r["partial"]:
                if u.get("rep") is None:
                    continue
                self.assertEqual(u["A"], self.reps[u["a"]][u["rep"]], (name, u["a"], u["b"], u["rep"]))
                self.assertEqual(u["reps_total"], len(self.reps[u["a"]]))
                self.assertEqual(u["found"], [])
            for u in r["units"]:
                if "status" in u:
                    self.assertEqual(u["status"], "done", (name, u["rep"]))

    def test_coverage(self):
        self.assertEqual(cells_needed(6), [(6, 6), (6, 7), (6, 8), (6, 9)])
        self.assertEqual(cells_needed(7), [(7, 7), (7, 8), (7, 9)])
        self.assertEqual(cells_needed(8), [(8, 8), (8, 9)])
        self.assertEqual(cells_needed(9), [])
        cells = {(c["a"], c["b"]): c for c in self.k50b["parts"]["a6"]["stats"]["cells"]}
        self.assertIsNone(self.k50b["parts"]["a6"]["best_found"])
        for b in (6, 7, 8):
            self.assertTrue(cells[(6, b)]["done"])
        self.assertEqual(cells[(6, 9)]["reps_done"], 11)  # reps 0..10, in the same order
        done = {}
        for r in self.runs.values():
            for u in r["units"]:
                done.setdefault((u["a"], u["b"]), set()).add(u["rep"])
        self.assertEqual(set(range(11)) | done[(6, 9)], set(range(27)))
        self.assertEqual(done[(7, 7)], set(range(58)))
        self.assertEqual(done[(7, 8)], set(range(58)))
        # Cells still open after g1-g4 (finished representatives so far):
        self.assertEqual(done[(7, 9)], set(range(41)))
        self.assertEqual(done[(8, 8)], set(range(47)) | {78})
        self.assertNotIn((8, 9), done)


if __name__ == "__main__":
    unittest.main()
