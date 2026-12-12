# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k76: check the route-2 archive at T = 49 unit by unit (K(5,3) >= 50).

Reads k76/kakeya-r2-49.tar.gz (MV2's route 2, k68/route2_t = k65/route48 at KMAX 4, run on
Inspiron 2026-12-08..10) and checks:
  - the tarball hash (recorded on Inspiron and on the Dell when it was copied, 2026-12-11);
  - threshold 505 = ceil((31*49 + 6*49*48)/31) and the 24 cells;
  - every cell has exactly one finished unit per AGL(2,5) orbit representative (2, 5, 11, 27,
    58, 116 for a = 3..8), 533 units in all, none missing, none extra;
  - every unit: T = 49, status done, no hit, no literal failure, no survivor without a union;
  - the per-cell sums equal summary.json, and the controls (with their non-empty positive
    controls) passed;
  - per-cell canonical second-slice counts equal route 3's at T = 50 (k74, a separate program),
    from the numbers below and, when k74/ is present beside k76/, from k74's check files.
Canonical counts do not depend on T, so the two programs must agree cell by cell."""
import hashlib
import json
import math
import os
import tarfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TARBALL = os.path.join(HERE, "kakeya-r2-49.tar.gz")
SHA_PREFIX = "2aa714bb1e98"
REPS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}
CELLS_T49 = [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11), (5, 5), (5, 6),
             (5, 7), (5, 8), (5, 9), (5, 10), (5, 11), (6, 6), (6, 7), (6, 8), (6, 9), (6, 10),
             (7, 7), (7, 8), (7, 9), (8, 8)]
# Route 3 at T = 50 (k74/kakeya-r3-50pB-check.json for 23 cells, k74/kakeya-r3-50pA-check.json
# for (8, 8)).  Route 3's 25th cell (8, 9) is not a T = 49 cell.
ROUTE3_T50_CANONICAL = {
    (3, 9): 0, (3, 10): 132, (3, 11): 1373, (4, 7): 1, (4, 8): 36, (4, 9): 1203, (4, 10): 15817,
    (4, 11): 74538, (5, 5): 135, (5, 6): 1275, (5, 7): 6772, (5, 8): 28361, (5, 9): 108891,
    (5, 10): 335275, (5, 11): 755469, (6, 6): 1976, (6, 7): 21430, (6, 8): 151524,
    (6, 9): 625570, (6, 10): 1655790, (7, 7): 156601, (7, 8): 809536, (7, 9): 2506240,
    (8, 8): 2742430}
ZERO_KEYS = ("hits_total", "hits_allowed", "hits_literal_fail", "literal_not_almost",
             "horizontal_mismatch", "out_of_range", "survivor_without_union")


def threshold(T, q=5):
    # route48's square-sum threshold in F_5^3: thr = ceil((31 T + 6 T (T - 1)) / 31), where 31 is
    # the number of plane directions (5^2 + 5 + 1) and 6 = q + 1 (k65/route48, KEY FACTS in k74)
    return int(math.ceil((31 * T + 6 * T * (T - 1)) / 31.0))


def read_archive():
    units, other = {}, {}
    with tarfile.open(TARBALL, "r:gz") as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            parts = [p for p in m.name.replace("\\", "/").split("/") if p not in ("", ".")]
            if len(parts) >= 2 and parts[-2] == "units" and parts[-1].endswith(".json"):
                units[parts[-1][:-5]] = json.loads(tf.extractfile(m).read().decode("utf-8"))
            elif len(parts) == 2:
                other[parts[-1]] = tf.extractfile(m).read()
    return units, other


def find_cells(obj, out):
    """Collect {"a,b": {"canonical": ...}} maps anywhere inside a k74 check file
    (cell -> set of canonical values of the complete cells found)."""
    if isinstance(obj, dict):
        hit = {k: v for k, v in obj.items() if isinstance(k, str) and "," in k
               and isinstance(v, dict) and "canonical" in v}
        if hit and len(hit) == len([k for k in obj if isinstance(k, str) and "," in k]):
            for k, v in hit.items():
                try:
                    a, b = (int(x) for x in k.split(","))
                except ValueError:
                    continue
                if v.get("complete", True) and (v.get("reps_done") is None
                                                or v.get("reps_done") == v.get("reps_total")):
                    out.setdefault((a, b), set()).add(v["canonical"])
        for v in obj.values():
            find_cells(v, out)
    elif isinstance(obj, list):
        for v in obj:
            find_cells(v, out)


class TestK76(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.units, cls.other = read_archive()
        cls.summary = json.loads(cls.other["summary.json"].decode("utf-8"))
        cls.controls = json.loads(cls.other["controls.json"].decode("utf-8"))

    def test_tarball_hash(self):
        with open(TARBALL, "rb") as fh:
            self.assertTrue(hashlib.sha256(fh.read()).hexdigest().startswith(SHA_PREFIX))

    def test_threshold_and_cells(self):
        self.assertEqual(threshold(49), 505)
        self.assertEqual(threshold(50), 525)
        self.assertEqual(self.summary["thr"], 505)
        self.assertEqual(self.summary["T"], 49)
        self.assertEqual(self.controls["thr_q5_T49"], 505)
        self.assertEqual([tuple(c) for c in self.controls["cells_q5_T49"]], CELLS_T49)
        self.assertEqual(sorted((v["a"], v["b"]) for v in self.summary["cells"].values()),
                         sorted(CELLS_T49))
        self.assertEqual({int(k): v for k, v in self.summary["reps_count"].items()}, REPS)

    def test_every_unit_once(self):
        want = {"%d-%d-%d" % (a, b, i) for a, b in CELLS_T49 for i in range(REPS[a])}
        self.assertEqual(len(want), 533)
        self.assertEqual(set(self.units), want)
        for name, u in self.units.items():
            a, b, i = (int(x) for x in name.split("-"))
            self.assertEqual((u["a"], u["b"], u["rep_index"]), (a, b, i), name)

    def test_every_unit_clean(self):
        for name, u in self.units.items():
            self.assertEqual(u["T"], 49, name)
            self.assertEqual(u["thr"], 505, name)
            self.assertEqual(u["status"], "done", name)
            self.assertEqual(u["kind"], "unit", name)
            self.assertEqual(u["hits"], [], name)
            for k in ZERO_KEYS:
                self.assertEqual(u.get(k, 0), 0, (name, k))

    def test_cell_sums_match_summary(self):
        by = {}
        for u in self.units.values():
            c = by.setdefault((u["a"], u["b"]), {"canonical": 0, "survivors": 0, "unions": 0,
                                                 "n": 0})
            c["canonical"] += u["canonical"]
            c["survivors"] += u["survivors"]
            c["unions"] += u["unions"]
            c["n"] += 1
        for key, cell in self.summary["cells"].items():
            a, b = cell["a"], cell["b"]
            self.assertTrue(cell["complete"], key)
            self.assertEqual(cell["reps_done"], REPS[a], key)
            self.assertEqual(by[(a, b)]["n"], REPS[a], key)
            for k in ("canonical", "survivors", "unions"):
                self.assertEqual(by[(a, b)][k], cell[k], (key, k))
            self.assertEqual(cell["hits_total"], 0, key)
        tot = self.summary["totals"]
        self.assertEqual(tot["units_done"], 533)
        self.assertEqual(tot["units_total"], 533)
        self.assertEqual(tot["cells_complete"], 24)
        self.assertEqual(tot["hits_total"], 0)
        self.assertEqual(tot["canonical"], sum(u["canonical"] for u in self.units.values()))
        self.assertEqual(self.summary["hits"], [])
        self.assertTrue(self.summary["controls_ok"])
        self.assertIn("K(5,3) >= 50", self.summary["statement"])
        self.assertTrue(self.other["done.txt"].decode("utf-8").startswith("rc=0 "))

    def test_controls_passed_and_not_vacuous(self):
        c = self.controls
        self.assertTrue(c["ok"])
        self.assertEqual(c["errors"], {})
        named = {k: v for k, v in c.items() if isinstance(v, dict) and "expect" in v}
        self.assertEqual(len(named), 12)
        for k, v in named.items():
            self.assertTrue(v["ok"], k)
            if v["expect"] in ("brute", "some"):
                self.assertGreater(v["hits_allowed"], 0, k)
            if v["expect"] == "brute":
                self.assertTrue(v["closure_equals_brute"], k)
            if v["expect"] == "none":
                self.assertEqual(v["hits_total"], 0, k)

    def test_canonical_equals_route3(self):
        self.assertEqual(sorted(ROUTE3_T50_CANONICAL), sorted(CELLS_T49))
        for key, cell in self.summary["cells"].items():
            self.assertEqual(cell["canonical"], ROUTE3_T50_CANONICAL[(cell["a"], cell["b"])], key)
        self.assertEqual(sum(ROUTE3_T50_CANONICAL.values()), 10000375)

    def test_canonical_equals_k74_files_when_present(self):
        files = [os.path.join(ROOT, "k74", "kakeya-r3-50p%s-check.json" % x) for x in "AB"]
        if not all(os.path.exists(f) for f in files):
            self.skipTest("k74 check files not beside k76/ in this checkout")
        found = {}
        for f in files:
            with open(f) as fh:
                find_cells(json.load(fh), found)
        for cell in CELLS_T49:
            self.assertIn(cell, found)
            self.assertIn(ROUTE3_T50_CANONICAL[cell], found[cell], cell)


if __name__ == "__main__":
    unittest.main()
