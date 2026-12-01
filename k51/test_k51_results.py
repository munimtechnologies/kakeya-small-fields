# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-checks what k51/RESULT.md states from the stored gate outputs k51/results/g1-v1.json
... g6-v1.json and k50/results/exact-b-v1.json:
  * every run used the exact50.py in this repository (SHA-256) and passed the controls; g1
    reproduced k50's counts for cells (6,6) and (6,7) exactly, and every parallel run (g3-g6)
    reproduced cell (6,6) exactly (all 27 units; g6 with every unit cut into K = 2 sub-units);
  * every recorded unit's first slice A is the representative of that index, recomputed here
    with exact50.reps_with_zero, and no unit found a set;
  * only finished units are counted (partial or open ones never are); in the split runner
    (g6, par52) every finished unit's sub-units agreed and no unit was inconsistent;
  * cells (6,9), (7,7), (7,8), (7,9) and (8,8) are complete, so with k50 part a: an almost
    Kakeya set in F_5^3 with at most 44 points has exactly 44 points and slices of sizes
    8, 9, 9, 9, 9 (cell (8,9)), which is the only open cell."""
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

RUNS = ("g1-v1", "g2-v1", "g3-v1", "g4-v1", "g5-v1", "g6-v1")
PARALLEL = ("g3-v1", "g4-v1", "g5-v1", "g6-v1")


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
        for name in PARALLEL:
            r = self.runs[name]
            self.assertEqual(r["mode"], "parallel", name)
            self.assertEqual(r["unit_errors"], [], name)
            rr = r["reproduction"]["6,6"]
            self.assertEqual(rr["units"], 27, name)
            self.assertEqual((rr["b_sets"], rr["canonical"]), (11856, 1976), name)
            self.assertEqual(rr["found"], 0, name)
        g6 = self.runs["g6-v1"]
        self.assertEqual(g6["runner"], "par52")
        self.assertEqual(g6["reproduction"]["6,6"]["K"], 2)
        self.assertEqual(g6["inconsistent"], [])
        self.assertEqual(g6["sub_found"], [])
        self.assertEqual({a: len(R) for a, R in self.reps.items()}, {6: 27, 7: 58, 8: 116})

    def test_split_units_agree(self):
        g6 = self.runs["g6-v1"]
        subs = {}
        for s in g6["subs"]:
            if s.get("status") == "done":
                subs.setdefault((s["a"], s["b"], s["rep"]), []).append(s)
        for u in g6["units"]:
            lst = subs[(u["a"], u["b"], u["rep"])]
            self.assertEqual(sorted(s["k"] for s in lst), list(range(u["K"])))
            for s in lst:
                self.assertEqual((s["b_sets"], s["canonical"]), (u["b_sets"], u["canonical"]))
                self.assertEqual(s["A"], u["A"])
            self.assertEqual(sum(s["mine"] for s in lst), u["canonical"])

    def test_units_are_the_representatives(self):
        for name, r in self.runs.items():
            for u in r["units"] + r.get("partial", []):
                if u.get("rep") is None or "A" not in u:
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
        self.assertEqual(done[(7, 9)], set(range(58)))
        self.assertEqual(done[(8, 8)], set(range(116)))
        # The only open cell after g1-g6 (finished representatives so far):
        self.assertEqual(done[(8, 9)], {0})


if __name__ == "__main__":
    unittest.main()
