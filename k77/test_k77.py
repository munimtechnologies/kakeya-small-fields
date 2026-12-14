# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k77: no Kakeya set in F_5^3 has 50 points, so K(5,3) >= 51.

Two programs searched all 25 cells (649 units) at T = 50 with no hit:
  - route 3 (k72/kak72.py, k68 route 1 + k71 profile prune): k74/kakeya-r3-50pA (cells (8,8),
    (8,9), 232 units) and k74/kakeya-r3-50pB (the other 23 cells, 417 units);
  - route 4 (k72/route4.py, k65/route48 at KMAX T - 45 + profile prune): k73/kakeya-r4-50pA
    (cells (8,8), (8,9), 232 units) and, new here, k77/kakeya-r4-50pB (the other 23 cells,
    417 units; sealed job kakeya-t50-r4b-v1 on the Dell, 2026-12-12).

This test reads the new route-4 archive unit by unit and checks:
  - its sha256 (recorded in the check file when the tarball was made);
  - threshold 525 = ceil((31*50 + 6*50*49)/31) and the 25 cells of the T = 50 question;
  - exactly one finished unit per AGL(2,5) orbit representative in each of the 23 cells
    (2, 5, 11, 27, 58 for a = 3..7), 417 in all, none missing, none extra;
  - every unit: T = 50, thr 525, status done, pruned, no hit, no literal failure;
  - per-cell sums equal the check file, and the 12 controls passed (the positive ones found sets);
  - per-cell canonical second-slice counts equal route 3's in all 25 cells (canonical counts do
    not depend on T or on the program, so two correct programs must agree), and route 4's two
    groups together cover all 25 cells and 649 units;
  - when k73/ and k74/ sit beside k77/ (a full checkout), the same numbers in their check files.
"""
import hashlib
import json
import math
import os
import tarfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TARBALL = os.path.join(HERE, "kakeya-r4-50pB.tar.gz")
CHECK = os.path.join(HERE, "kakeya-r4-50pB-check.json")
CONTROLS = os.path.join(HERE, "controls-r4-50pB.json")
RESULT = os.path.join(HERE, "result51.json")
SHA = "e8535228fc4c8d87b1a5b9fbe75864e04a56196b911abb29372d3be6993f9e4c"
REPS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}
CELLS_T50 = [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11), (5, 5), (5, 6),
             (5, 7), (5, 8), (5, 9), (5, 10), (5, 11), (6, 6), (6, 7), (6, 8), (6, 9), (6, 10),
             (7, 7), (7, 8), (7, 9), (8, 8), (8, 9)]
GROUP_A = [(8, 8), (8, 9)]
GROUP_B = [c for c in CELLS_T50 if c not in GROUP_A]
# Route 3 at T = 50 (k74/kakeya-r3-50pA-check.json and k74/kakeya-r3-50pB-check.json).
ROUTE3_T50_CANONICAL = {
    (3, 9): 0, (3, 10): 132, (3, 11): 1373, (4, 7): 1, (4, 8): 36, (4, 9): 1203, (4, 10): 15817,
    (4, 11): 74538, (5, 5): 135, (5, 6): 1275, (5, 7): 6772, (5, 8): 28361, (5, 9): 108891,
    (5, 10): 335275, (5, 11): 755469, (6, 6): 1976, (6, 7): 21430, (6, 8): 151524,
    (6, 9): 625570, (6, 10): 1655790, (7, 7): 156601, (7, 8): 809536, (7, 9): 2506240,
    (8, 8): 2742430, (8, 9): 6954351}
# Route 4 at T = 50, group A (k73/kakeya-r4-50pA-check.json, job kakeya-t50-r4a-v1, Blade).
ROUTE4_GROUP_A = {"units": 232, "hits_total": 0, "unions": 1894,
                  "canonical": {(8, 8): 2742430, (8, 9): 6954351},
                  "tarball_sha256":
                  "fa83a9eae50d6c3f394092da4d098185fa41043622b63b747dea8d183e8ac1b3"}
ZERO_KEYS = ("hits_total", "hits_allowed", "hits_literal_fail", "literal_not_almost",
             "horizontal_mismatch", "out_of_range", "survivor_without_union")


def threshold(T):
    # k65/route48: some family of parallel planes has slice square sum >= ceil((31 T + 6 T (T-1))/31)
    # (31 plane directions in F_5^3; two distinct points share a plane in 6 of them)
    return int(math.ceil((31 * T + 6 * T * (T - 1)) / 31.0))


def cell_key(c):
    return "%d,%d" % c


def read_units():
    units = {}
    with tarfile.open(TARBALL, "r:gz") as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            parts = [p for p in m.name.replace("\\", "/").split("/") if p not in ("", ".")]
            if len(parts) >= 2 and parts[-2] == "units" and parts[-1].endswith(".json"):
                name = parts[-1][:-5]
                if name in units:
                    raise AssertionError("unit twice in archive: " + name)
                units[name] = json.loads(tf.extractfile(m).read().decode("utf-8"))
    return units


def find_cells(obj, out):
    """Collect complete {"a,b": {"canonical": ...}} cells anywhere inside a check file."""
    if isinstance(obj, dict):
        keys = [k for k in obj if isinstance(k, str) and "," in k]
        hit = {k: v for k, v in obj.items() if k in keys and isinstance(v, dict)
               and "canonical" in v}
        if hit and len(hit) == len(keys):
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


def load(path):
    with open(path) as fh:
        return json.load(fh)


class TestK77(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.units = read_units()
        cls.check = load(CHECK)
        cls.controls = load(CONTROLS)
        cls.result = load(RESULT)

    def test_tarball_hash(self):
        with open(TARBALL, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        self.assertEqual(digest, SHA)
        self.assertEqual(self.check["tarball_sha256"], SHA)

    def test_threshold_and_cells(self):
        self.assertEqual(threshold(50), 525)
        self.assertEqual(threshold(49), 505)
        self.assertEqual(self.controls["thr_q5_T50"], 525)
        self.assertEqual([tuple(c) for c in self.controls["cells_q5_T50"]], CELLS_T50)
        self.assertEqual(self.check["T"], 50)
        self.assertEqual(self.check["route"], 4)
        self.assertEqual({int(k): v for k, v in self.check["reps_count"].items()}, REPS)
        self.assertEqual(sorted(ROUTE3_T50_CANONICAL), sorted(CELLS_T50))
        self.assertEqual(len(CELLS_T50), 25)

    def test_every_group_b_unit_once(self):
        want = {"%d-%d-%d" % (a, b, i) for a, b in GROUP_B for i in range(REPS[a])}
        self.assertEqual(len(want), 417)
        self.assertEqual(set(self.units), want)
        for name, u in self.units.items():
            a, b, i = (int(x) for x in name.split("-"))
            self.assertEqual((u["a"], u["b"], u["rep_index"]), (a, b, i), name)

    def test_every_unit_clean(self):
        for name, u in self.units.items():
            self.assertEqual(u["T"], 50, name)
            self.assertEqual(u["thr"], 525, name)
            self.assertEqual(u["status"], "done", name)
            self.assertEqual(u["kind"], "unit", name)
            self.assertIs(u["pruned"], True, name)
            self.assertEqual(u["runner"], "k72/route4", name)
            self.assertEqual(u["hits"], [], name)
            for k in ZERO_KEYS:
                self.assertEqual(u.get(k, 0), 0, (name, k))

    def test_cell_sums_match_check_file(self):
        by = {}
        for u in self.units.values():
            c = by.setdefault((u["a"], u["b"]), {"canonical": 0, "survivors": 0, "unions": 0,
                                                 "n": 0})
            c["canonical"] += u["canonical"]
            c["survivors"] += u["survivors"]
            c["unions"] += u["unions"]
            c["n"] += 1
        cells = self.check["cells"]
        for cell in GROUP_B:
            v = cells[cell_key(cell)]
            self.assertTrue(v["complete"], cell)
            self.assertEqual(v["reps_done"], REPS[cell[0]], cell)
            self.assertEqual(by[cell]["n"], REPS[cell[0]], cell)
            for k in ("canonical", "survivors", "unions"):
                self.assertEqual(by[cell][k], v[k], (cell, k))
            self.assertEqual(v["hits_total"], 0, cell)
        for cell in GROUP_A:
            self.assertFalse(cells[cell_key(cell)]["complete"], cell)
        t = self.check["totals"]
        self.assertEqual(t["units_done"], 417)
        self.assertEqual(t["units_total"], 649)
        self.assertEqual(t["cells_complete"], 23)
        self.assertEqual(t["hits_total"], 0)
        self.assertEqual(t["hits_allowed"], 0)
        self.assertEqual(t["unions"], sum(u["unions"] for u in self.units.values()))
        self.assertEqual(t["canonical"], sum(u["canonical"] for u in self.units.values()))
        self.assertEqual(self.check["unit_files"], 417)
        self.assertEqual(self.check["partial_files"], 0)
        self.assertEqual(self.check["hits"], [])
        self.assertTrue(self.check["units_pruned_all"])

    def test_controls_passed_and_not_vacuous(self):
        c = self.controls
        self.assertTrue(c["ok"])
        self.assertEqual(c["errors"], {})
        named = {k: v for k, v in c.items() if isinstance(v, dict) and "expect" in v}
        self.assertEqual(len(named), 12)
        positive = 0
        for k, v in named.items():
            self.assertTrue(v["ok"], k)
            if v["expect"] in ("brute", "some"):
                self.assertGreater(v["hits_allowed"], 0, k)
                positive += 1
            if v["expect"] == "brute":
                self.assertTrue(v["closure_equals_brute"], k)
            if v["expect"] == "none":
                self.assertEqual(v["hits_total"], 0, k)
        self.assertGreaterEqual(positive, 7)
        self.assertTrue(self.check["controls_ok"])
        self.assertEqual(len(self.check["controls_pruned"]), 12)
        self.assertTrue(all(self.check["controls_pruned"].values()))

    def test_route4_group_b_equals_route3(self):
        cells = self.check["cells"]
        for cell in GROUP_B:
            self.assertEqual(cells[cell_key(cell)]["canonical"], ROUTE3_T50_CANONICAL[cell], cell)

    def test_two_programs_cover_all_649_units(self):
        r4 = dict(ROUTE4_GROUP_A["canonical"])
        for cell in GROUP_B:
            r4[cell] = self.check["cells"][cell_key(cell)]["canonical"]
        self.assertEqual(sorted(r4), sorted(CELLS_T50))
        self.assertEqual(r4, ROUTE3_T50_CANONICAL)
        self.assertEqual(sum(r4.values()), 16954726)
        self.assertEqual(sum(REPS[a] for a, b in CELLS_T50), 649)
        self.assertEqual(ROUTE4_GROUP_A["units"] + len(self.units), 649)
        self.assertEqual(sum(REPS[a] for a, b in GROUP_A), ROUTE4_GROUP_A["units"])

    def test_result_file_agrees(self):
        r = self.result
        self.assertEqual(r["statement"], "K(5,3) >= 51")
        self.assertEqual(r["T"], 50)
        self.assertEqual(r["thr"], 525)
        self.assertEqual(r["bounds"], {"lower": 51, "upper": 53})
        self.assertEqual(r["canonical_total"], 16954726)
        got = {tuple(int(x) for x in k.split(",")): v for k, v in r["canonical_by_cell"].items()}
        self.assertEqual(got, ROUTE3_T50_CANONICAL)
        self.assertEqual(r["route4"]["units"], 649)
        self.assertEqual(r["route3"]["units"], 649)
        self.assertEqual(r["route4"]["hits"], 0)
        self.assertEqual(r["route3"]["hits"], 0)
        self.assertEqual(r["route4"]["unions"], ROUTE4_GROUP_A["unions"]
                         + self.check["totals"]["unions"])
        sizes = r["route4"]["unions_by_size"]
        self.assertEqual(sum(sizes.values()), r["route4"]["unions"])

    def test_k73_k74_files_when_present(self):
        a4 = os.path.join(ROOT, "k73", "kakeya-r4-50pA-check.json")
        r3 = [os.path.join(ROOT, "k74", "kakeya-r3-50p%s-check.json" % x) for x in "AB"]
        if not (os.path.exists(a4) and all(os.path.exists(f) for f in r3)):
            self.skipTest("k73/ and k74/ check files are not beside k77/ in this checkout")
        c = load(a4)
        self.assertEqual(c["T"], 50)
        self.assertEqual(c["route"], 4)
        self.assertEqual(c["unit_files"], ROUTE4_GROUP_A["units"])
        self.assertEqual(c["totals"]["hits_total"], 0)
        self.assertEqual(c["tarball_sha256"], ROUTE4_GROUP_A["tarball_sha256"])
        for cell, n in ROUTE4_GROUP_A["canonical"].items():
            v = c["cells"][cell_key(cell)]
            self.assertTrue(v["complete"], cell)
            self.assertEqual(v["canonical"], n, cell)
        found = {}
        for f in r3:
            d = load(f)
            self.assertEqual(d["T"], 50)
            self.assertEqual(d["totals"]["hits_total"], 0)
            find_cells(d, found)
        for cell in CELLS_T50:
            self.assertIn(cell, found)
            self.assertIn(ROUTE3_T50_CANONICAL[cell], found[cell], cell)


if __name__ == "__main__":
    unittest.main()
