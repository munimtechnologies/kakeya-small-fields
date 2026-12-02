# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-checks what k52/RESULT.md states about runs i1-v1 and p1-v1 from the stored outputs
k52/results/i1-v1.json and p1-v1.json, using only indep52.py (no k50/k51 code; the main
program's stored result files are read for the comparison):

i1-v1:
  * no errors; the controls reached their proved minima (F_3^3: none with 11 points, one with
    12; F_5^2: none with 14, one with 15), each found set line-checked;
  * AGL(2,5) has 12000 elements, Burnside gives 27 / 58 / 116 orbits on 6- / 7- / 8-point
    subsets of F_5^2, and indep52's own orbit enumeration found as many;
  * cells (6,6) and (6,7) complete, nothing found, totals 11856 / 1976 and 150010 / 21430;
  * per-orbit rows add up, one row per orbit, each stored orbit key recomputed and equal.

p1-v1 (par53, six worker processes):
  * ran the indep52.py in this repository (SHA-256), no errors, no partial or unrun units,
    controls at their proved minima;
  * cells (6,6), (6,7), (6,8), (6,9), (7,7), (7,8) complete: one finished unit per orbit,
    every stored orbit key recomputed here, unit counts add up to the cell totals, nothing found;
  * against the main program's stored results (k50/results/exact-b-v1.json, k51/results/
    g1-v1.json, g2-v1.json, g3-v1.json): every orbit the main program stored per unit (16 of
    (6,9), all 58 of (7,7), all 58 of (7,8)) has exactly the same counts; the totals of
    (6,6), (6,7), (6,8), (7,7), (7,8) are equal;
  * cell (6,9): the main program's stored total (k50 reps 0-10 + g1 reps 11-26) is larger than
    p1's by 86165 / 11165.  k50's exact-b run timed out inside representative 11 of (6,9), and
    exact50.search keeps the counts of the unit it was in when time ran out, while "reps_done"
    stays 11; g1 then ran representative 11 in full.  So the stored main total counts part of
    representative 11 twice.  Checked here: the excess is positive and below the full count of
    representative 11 (196092 / 21788, equal in both programs).

Added 2026-12-01 (k51 run g8-v1, main program, representatives 0-10 of (6,9) stored per unit):
  * all 27 orbits of cell (6,9) now have per-unit counts from the main program (g8 + g1), one
    unit per orbit, and every one equals p1's count for that orbit; the per-unit total equals
    p1's 5630130 / 625570;
  * k50's stored "reps 0-10" total minus g8's per-unit sum of representatives 0-10 is exactly
    86165 / 11165, the excess found above: the explanation is now checked directly.
  * In all, 143 orbits (27 + 58 + 58) are compared one by one and all six cell totals agree.

Added 2026-12-02 (fill runs g12-v1-k52 and g13-v1-k52, stored inside k51/results/g12-v1.json and
g13-v1.json under "k52_fill"):
  * both ran the indep52.py in this repository, no errors, no partial or unrun units, controls at
    their proved minima, 58 orbits of 7-point slices;
  * together they finished all 58 orbits of cell (7,9) (own orbits 0-28 and 29-57), every stored
    orbit key recomputed here, 58 distinct keys, nothing found; total 22556160 / 2506240;
  * every one of the 58 equals the main program's per-unit counts for that orbit (k51 g2, g4,
    g5, recomputed here, not taken from the stored comparison), so the cell totals are equal;
  * in all, 201 orbits (27 + 58 + 58 + 58) are compared one by one and seven of the nine cells
    ((6,6), (6,7), (6,8), (6,9), (7,7), (7,8), (7,9)) agree in full; (8,8) and (8,9) remain."""
import hashlib
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import indep52 as I  # noqa: E402

EXACT50 = {"6,6": (11856, 1976), "6,7": (150010, 21430)}
P1_CELLS = {"6,6": 27, "6,7": 27, "6,8": 27, "6,9": 27, "7,7": 58, "7,8": 58}
MAIN_RUNS = ("g1-v1", "g2-v1", "g3-v1")
PER_UNIT_CELLS = {(6, 9): 16, (7, 7): 58, (7, 8): 58}
MAIN_RUNS_79 = ("g2-v1", "g4-v1", "g5-v1")
FILL_79 = {"g12-v1": list(range(0, 29)), "g13-v1": list(range(29, 58))}


def load(path):
    with open(path) as fh:
        return json.load(fh)


class TestK52Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = load(os.path.join(_HERE, "results", "i1-v1.json"))
        cls.p1 = load(os.path.join(_HERE, "results", "p1-v1.json"))
        cls.geo = I.Geometry(5, 2)
        cls.group = cls.geo.affine_group()
        cls._keys = {}

    def key(self, rep):
        rep = tuple(rep)
        if rep not in self._keys:
            self._keys[rep] = I.orbit_key(rep, self.group)
        return self._keys[rep]

    def check_controls(self, c, best="best"):
        self.assertTrue(c["q3_m2_T11"]["complete"])
        self.assertIsNone(c["q3_m2_T11"][best])
        self.assertEqual(c["q3_m2_T12"][best], 12)
        self.assertTrue(c["q3_m2_T12"]["literal_ok"])
        self.assertTrue(c["q5_m1_T14"]["complete"])
        self.assertIsNone(c["q5_m1_T14"][best])
        self.assertEqual(c["q5_m1_T15"][best], 15)
        self.assertTrue(c["q5_m1_T15"]["literal_ok"])

    # ---------------- i1 ----------------
    def test_controls_and_orbits(self):
        r = self.r
        self.assertEqual(r["errors"], {})
        self.check_controls(r["controls"])
        self.assertEqual(r["group_order"], 12000)
        self.assertEqual(len(self.group), 12000)
        for k, v in ((6, 27), (7, 58), (8, 116)):
            self.assertEqual(r["burnside"][str(k)], v)
            self.assertEqual(r["orbit_reps"][str(k)], v)

    def test_cells(self):
        for key, want in EXACT50.items():
            cell = self.r["cells"][key]
            self.assertTrue(cell["complete"], key)
            self.assertEqual(cell["reps_done"], 27, key)
            self.assertEqual((cell["b_sets"], cell["canonical"]), want, key)
            self.assertEqual(cell["found"], [], key)
            rows = cell["per_orbit"]
            self.assertEqual(len(rows), 27, key)
            self.assertEqual(sum(x["b_sets"] for x in rows), want[0], key)
            self.assertEqual(sum(x["canonical"] for x in rows), want[1], key)
            keys = set()
            for x in rows:
                k = self.key(x["rep"])
                self.assertEqual(k, x["orbit_key"], (key, x["rep"]))
                self.assertEqual(x["rep"][0], 0)
                self.assertEqual(len(x["rep"]), 6)
                keys.add(k)
            self.assertEqual(len(keys), 27, key)

    # ---------------- p1 ----------------
    def test_p1_method(self):
        p = self.p1
        with open(os.path.join(_HERE, "indep52.py"), "rb") as fh:
            self.assertEqual(p["indep52_sha256"], hashlib.sha256(fh.read()).hexdigest())
        self.assertEqual(p["errors"], {})
        self.assertEqual(p["unit_errors"], [])
        self.assertEqual(p["partial"], [])
        self.assertEqual(p["not_run"], [])
        self.assertEqual(p["mode"], "parallel")
        self.assertTrue(p["controls_ok"])
        self.check_controls(p["controls"])
        self.assertEqual(p["group_order"], 12000)
        self.assertEqual(p["orbit_reps"], {"6": 27, "7": 58})

    def test_p1_cells(self):
        p = self.p1
        self.assertEqual(set(p["cells"]), set(P1_CELLS))
        for key, n in P1_CELLS.items():
            a, b = (int(x) for x in key.split(","))
            cell = p["cells"][key]
            units = [u for u in p["units"] if (u["a"], u["b"]) == (a, b)]
            self.assertTrue(cell["complete"], key)
            self.assertEqual(cell["reps_total"], n, key)
            self.assertEqual(cell["reps_done"], n, key)
            self.assertEqual(cell["found"], 0, key)
            self.assertEqual(sorted(u["rep_index"] for u in units), list(range(n)), key)
            keys = set()
            for u in units:
                self.assertEqual(u["status"], "done", key)
                self.assertEqual(u["found"], [], key)
                self.assertEqual(len(u["rep"]), a, key)
                self.assertEqual(u["rep"][0], 0, key)
                k = self.key(u["rep"])
                self.assertEqual(k, u["orbit_key"], (key, u["rep"]))
                keys.add(k)
            self.assertEqual(len(keys), n, key)
            self.assertEqual(sum(u["b_sets"] for u in units), cell["b_sets"], key)
            self.assertEqual(sum(u["canonical"] for u in units), cell["canonical"], key)
        for key, want in EXACT50.items():
            c = p["cells"][key]
            self.assertEqual((c["b_sets"], c["canonical"]), want, key)

    def test_p1_vs_main(self):
        p = self.p1
        k50 = load(os.path.join(_ROOT, "k50", "results", "exact-b-v1.json"))
        k50cells = {(c["a"], c["b"]): c for c in k50["parts"]["a6"]["stats"]["cells"]}
        per = {}
        rep11 = None
        for name in MAIN_RUNS:
            d = load(os.path.join(_ROOT, "k51", "results", name + ".json"))
            for u in d["units"]:
                cell = (u.get("a"), u.get("b"))
                if cell not in PER_UNIT_CELLS or "A" not in u:
                    continue
                if "status" in u and u["status"] != "done":
                    continue
                k = self.key(I.main_mask_to_rep(self.geo, u["A"]))
                per.setdefault(cell, {}).setdefault(k, set()).add((u["b_sets"], u["canonical"]))
                if cell == (6, 9) and u["rep"] == 11:
                    rep11 = (k, (u["b_sets"], u["canonical"]))
        ind = {}
        for u in p["units"]:
            ind.setdefault((u["a"], u["b"]), {})[u["orbit_key"]] = (u["b_sets"], u["canonical"])
        # per orbit: every orbit the main program stored per unit has the same counts
        matched = 0
        for cell, n in PER_UNIT_CELLS.items():
            self.assertEqual(len(per[cell]), n, cell)
            for k, vals in per[cell].items():
                self.assertEqual(vals, {ind[cell][k]}, (cell, k))
                matched += 1
        self.assertEqual(matched, 132)
        # totals
        tot = lambda c: (p["cells"][c]["b_sets"], p["cells"][c]["canonical"])  # noqa: E731
        for b in (6, 7, 8):
            c = k50cells[(6, b)]
            self.assertTrue(c["done"])
            self.assertEqual((c["b_sets"], c["canonical"]), tot("6,%d" % b))
        for cell in ((7, 7), (7, 8)):
            s = (sum(next(iter(v))[0] for v in per[cell].values()),
                 sum(next(iter(v))[1] for v in per[cell].values()))
            self.assertEqual(s, tot("%d,%d" % cell), cell)
        # cell (6,9): the 11 orbits k50 covered (reps 0-10) are the ones g1 did not store
        c69 = k50cells[(6, 9)]
        self.assertFalse(c69["done"])
        self.assertEqual(c69["reps_done"], 11)
        self.assertFalse(k50["parts"]["a6"]["complete"])  # the k50 run timed out in (6,9)
        other = [v for k, v in ind[(6, 9)].items() if k not in per[(6, 9)]]
        self.assertEqual(len(other), 11)
        excess = (c69["b_sets"] - sum(v[0] for v in other),
                  c69["canonical"] - sum(v[1] for v in other))
        self.assertEqual(excess, (86165, 11165))
        self.assertIsNotNone(rep11)
        self.assertEqual(rep11[1], (196092, 21788))
        self.assertEqual(ind[(6, 9)][rep11[0]], rep11[1])
        self.assertTrue(0 < excess[0] < rep11[1][0] and 0 < excess[1] < rep11[1][1])

    # ---------------- g8 closes cell (6,9) orbit by orbit ----------------
    def test_g8_closes_69(self):
        p = self.p1
        ind = {u["orbit_key"]: (u["b_sets"], u["canonical"]) for u in p["units"]
               if (u["a"], u["b"]) == (6, 9)}
        g8 = load(os.path.join(_ROOT, "k51", "results", "g8-v1.json"))
        g1 = load(os.path.join(_ROOT, "k51", "results", "g1-v1.json"))
        u8 = [u for u in g8["units"] if (u.get("a"), u.get("b")) == (6, 9)]
        u1 = [u for u in g1["units"] if (u.get("a"), u.get("b")) == (6, 9)]
        self.assertEqual(sorted(u["rep"] for u in u8), list(range(11)))
        self.assertEqual(sorted(u["rep"] for u in u1), list(range(11, 27)))
        seen = {}
        for u in u8 + u1:
            self.assertEqual(u.get("status", "done"), "done")
            k = self.key(I.main_mask_to_rep(self.geo, u["A"]))
            self.assertNotIn(k, seen, u["rep"])
            seen[k] = (u["b_sets"], u["canonical"])
            self.assertEqual(seen[k], ind[k], (u["rep"], k))
        self.assertEqual(len(seen), 27)
        tot = (sum(v[0] for v in seen.values()), sum(v[1] for v in seen.values()))
        self.assertEqual(tot, (p["cells"]["6,9"]["b_sets"], p["cells"]["6,9"]["canonical"]))
        self.assertEqual(tot, (5630130, 625570))
        k50 = load(os.path.join(_ROOT, "k50", "results", "exact-b-v1.json"))
        c69 = {(c["a"], c["b"]): c for c in k50["parts"]["a6"]["stats"]["cells"]}[(6, 9)]
        s010 = (sum(u["b_sets"] for u in u8), sum(u["canonical"] for u in u8))
        self.assertEqual((c69["b_sets"] - s010[0], c69["canonical"] - s010[1]), (86165, 11165))

    # ---------------- g12/g13 fill closes cell (7,9) orbit by orbit ----------------
    def test_fill_closes_79(self):
        with open(os.path.join(_HERE, "indep52.py"), "rb") as fh:
            sha = hashlib.sha256(fh.read()).hexdigest()
        ind = {}
        for name, idx in FILL_79.items():
            f = load(os.path.join(_ROOT, "k51", "results", name + ".json"))["k52_fill"]
            self.assertEqual(f["indep52_sha256"], sha, name)
            self.assertEqual(f["errors"], {}, name)
            self.assertEqual(f["unit_errors"], [], name)
            self.assertEqual(f["partial"], [], name)
            self.assertEqual(f["not_run"], [], name)
            self.assertEqual(f["mode"], "parallel", name)
            self.assertTrue(f["controls_ok"], name)
            self.check_controls(f["controls"])
            self.assertEqual(f["group_order"], 12000, name)
            self.assertEqual(f["orbit_reps"], {"7": 58}, name)
            units = [u for u in f["units"] if (u["a"], u["b"]) == (7, 9)]
            self.assertEqual(len(units), len(f["units"]), name)
            self.assertEqual(sorted(u["rep_index"] for u in units), idx, name)
            for u in units:
                self.assertEqual(u["status"], "done")
                self.assertEqual(u["found"], [])
                self.assertEqual(len(u["rep"]), 7)
                self.assertEqual(u["rep"][0], 0)
                k = self.key(u["rep"])
                self.assertEqual(k, u["orbit_key"], (name, u["rep_index"]))
                self.assertNotIn(k, ind)
                ind[k] = (u["b_sets"], u["canonical"])
            self.assertEqual(f["vs_main"]["7,9"]["mismatches"], [], name)
            self.assertEqual(f["vs_main"]["7,9"]["unmatched"], [], name)
        self.assertEqual(len(ind), 58)
        tot = (sum(v[0] for v in ind.values()), sum(v[1] for v in ind.values()))
        self.assertEqual(tot, (22556160, 2506240))
        # the main program's per-unit counts, recomputed here from its stored units
        per = {}
        for name in MAIN_RUNS_79:
            d = load(os.path.join(_ROOT, "k51", "results", name + ".json"))
            for u in d["units"]:
                if (u.get("a"), u.get("b")) != (7, 9) or "A" not in u:
                    continue
                if "status" in u and u["status"] != "done":
                    continue
                k = self.key(I.main_mask_to_rep(self.geo, u["A"]))
                per.setdefault(k, set()).add((u["b_sets"], u["canonical"]))
        self.assertEqual(len(per), 58)
        for k, vals in per.items():
            self.assertEqual(vals, {ind[k]}, k)
        main_tot = (sum(next(iter(v))[0] for v in per.values()),
                    sum(next(iter(v))[1] for v in per.values()))
        self.assertEqual(main_tot, tot)


if __name__ == "__main__":
    unittest.main()
