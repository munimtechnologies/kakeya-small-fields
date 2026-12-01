# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-checks what k51/RESULT.md states from the stored gate outputs k51/results/g1-v1.json
... g11-v1.json and k50/results/exact-b-v1.json:
  * every run used the exact50.py in this repository (SHA-256) and passed the controls; g1
    reproduced k50's counts for cells (6,6) and (6,7) exactly, and every parallel run (g3-g11)
    reproduced cell (6,6) exactly (all 27 units; g6-g11 with every unit cut into K = 2);
  * every recorded unit's first slice A is the representative of that index, recomputed here
    with exact50.reps_with_zero, and no unit found a set;
  * only finished units are counted (partial or open ones never are); in the split runner
    (g6-g11: par52) every finished unit's sub-units agreed and no unit was inconsistent;
  * cells (6,9), (7,7), (7,8), (7,9) and (8,8) are complete, so with k50 part a: an almost
    Kakeya set in F_5^3 with at most 44 points has exactly 44 points and slices of sizes
    8, 9, 9, 9, 9 (cell (8,9)), which is the only open cell; after g11, representatives
    0-70 and 88-107 of its 116 are finished (91 of 116);
  * g10 finished 23 (8,9) units (31-40, 58-70; 2408.1 s of worker time) and g11 finished 20
    (88-107; 2614.79 s);
  * cell (6,9) is now stored per unit for all 27 representatives (g8: 0-10, g1: 11-26); its
    per-unit total is 5630130 / 625570, and k50's stored "reps 0-10" total exceeds g8's
    per-unit sum of representatives 0-10 by exactly 86165 / 11165 (the partial count of
    representative 11 that k50's timed-out run kept; see ../k52/RESULT.md)."""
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

RUNS = ("g1-v1", "g2-v1", "g3-v1", "g4-v1", "g5-v1", "g6-v1", "g7-v1", "g8-v1", "g9-v1",
        "g10-v1", "g11-v1")
PARALLEL = ("g3-v1", "g4-v1", "g5-v1", "g6-v1", "g7-v1", "g8-v1", "g9-v1", "g10-v1", "g11-v1")
SPLIT = ("g6-v1", "g7-v1", "g8-v1", "g9-v1", "g10-v1", "g11-v1")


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
        for name in SPLIT:
            r = self.runs[name]
            self.assertEqual(r["runner"], "par52", name)
            self.assertEqual(r["reproduction"]["6,6"]["K"], 2, name)
            self.assertEqual(r["inconsistent"], [], name)
            self.assertEqual(r["sub_found"], [], name)
        self.assertEqual({a: len(R) for a, R in self.reps.items()}, {6: 27, 7: 58, 8: 116})

    def test_split_units_agree(self):
        for name in SPLIT:
            r = self.runs[name]
            subs = {}
            for s in r["subs"]:
                if s.get("status") == "done":
                    subs.setdefault((s["a"], s["b"], s["rep"]), []).append(s)
            for u in r["units"]:
                lst = subs[(u["a"], u["b"], u["rep"])]
                self.assertEqual(sorted(s["k"] for s in lst), list(range(u["K"])), name)
                for s in lst:
                    self.assertEqual((s["b_sets"], s["canonical"]), (u["b_sets"], u["canonical"]))
                    self.assertEqual(s["A"], u["A"])
                self.assertEqual(sum(s["mine"] for s in lst), u["canonical"], name)
            # a unit with an unfinished sub-unit is never in "units"
            done_keys = {(u["a"], u["b"], u["rep"]) for u in r["units"]}
            for s in r["subs"]:
                if s.get("status") != "done" and s["K"] == 1:
                    self.assertNotIn((s["a"], s["b"], s["rep"]), done_keys, name)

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
        self.assertEqual(done[(6, 9)], set(range(27)))  # now per unit, without k50's total
        self.assertEqual(done[(7, 7)], set(range(58)))
        self.assertEqual(done[(7, 8)], set(range(58)))
        self.assertEqual(done[(7, 9)], set(range(58)))
        self.assertEqual(done[(8, 8)], set(range(116)))
        # The only open cell after g1-g11 (finished representatives so far):
        self.assertEqual(done[(8, 9)], set(range(71)) | set(range(88, 108)))
        self.assertEqual(len(done[(8, 9)]), 91)

    def test_g10_g11_batches(self):
        g10 = [u for u in self.runs["g10-v1"]["units"] if (u["a"], u["b"]) == (8, 9)]
        g11 = [u for u in self.runs["g11-v1"]["units"] if (u["a"], u["b"]) == (8, 9)]
        self.assertEqual(sorted(u["rep"] for u in g10), list(range(31, 41)) + list(range(58, 71)))
        self.assertEqual(sorted(u["rep"] for u in g11), list(range(88, 108)))
        self.assertAlmostEqual(sum(u["seconds"] for u in g10), 2408.1, places=1)
        self.assertAlmostEqual(sum(u["seconds"] for u in g11), 2614.79, places=1)
        for name in ("g10-v1", "g11-v1"):
            self.assertLessEqual(self.runs[name]["seconds"], 550.0, name)

    def test_cell_69_per_unit(self):
        g8 = [u for u in self.runs["g8-v1"]["units"] if (u["a"], u["b"]) == (6, 9)]
        g1 = [u for u in self.runs["g1-v1"]["units"] if (u.get("a"), u.get("b")) == (6, 9)]
        self.assertEqual(sorted(u["rep"] for u in g8), list(range(11)))
        self.assertEqual(sorted(u["rep"] for u in g1), list(range(11, 27)))
        s010 = (sum(u["b_sets"] for u in g8), sum(u["canonical"] for u in g8))
        self.assertEqual(s010, (2643471, 293719))
        tot = (s010[0] + sum(u["b_sets"] for u in g1), s010[1] + sum(u["canonical"] for u in g1))
        self.assertEqual(tot, (5630130, 625570))
        c69 = {(c["a"], c["b"]): c for c in self.k50b["parts"]["a6"]["stats"]["cells"]}[(6, 9)]
        self.assertEqual((c69["b_sets"] - s010[0], c69["canonical"] - s010[1]), (86165, 11165))
        rep11 = [u for u in g1 if u["rep"] == 11][0]
        self.assertEqual((rep11["b_sets"], rep11["canonical"]), (196092, 21788))
        v = self.runs["g8-v1"]["vs_indep_69"]
        self.assertEqual(v["mismatches"], [])
        self.assertEqual(len(v["rows"]), 11)
        self.assertTrue(v["totals_equal"])
        self.assertEqual(v["main_total_per_unit"], [5630130, 625570])
        self.assertEqual(v["distinct_orbits_main"], 27)


if __name__ == "__main__":
    unittest.main()
