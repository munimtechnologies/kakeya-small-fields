# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored-result check for k52 batch pa-v1 (the eleven small-slice cells of F_5^3).

Standard library only; runs no search.  Reads k52/results/pa-v1.json (written by
test_k52_pa.py on the publish gate) and the main program's k50/results/exact-a-v1.json, and
re-checks: the report is complete and error-free, the controls passed, indep52.py is the same
program (sha256) that produced batches h1-h6, the orbit counts 2 / 5 / 11 equal Burnside's
count and the main program's, every one of the eleven cells is complete with the same number
of admissible second slices and translation classes as the main program, the per-unit counts
add up to the cell totals, no unit found a set, and the eleven cells plus the nine k51/k52
cells are exactly the full case list the program computed."""
import json
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(_HERE, "results", "pa-v1.json")
MAIN = os.path.join(os.path.dirname(_HERE), "k50", "results", "exact-a-v1.json")
INDEP52_SHA256 = "47cb3efb5339d2930719979013793774ff152e0771ec3ceaa5397da6fe63d587"
PART_A = [(3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10),
          (5, 5), (5, 6), (5, 7), (5, 8), (5, 9)]
K52_CELLS = [(6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8), (7, 9), (8, 8), (8, 9)]
REPS = {3: 2, 4: 5, 5: 11}


def _load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


class TestK52PartAStored(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rep = _load(REPORT)
        cls.main = _load(MAIN)

    def test_report_clean(self):
        r = self.rep
        self.assertEqual(r["label"], "pa-v1")
        self.assertEqual(r["errors"], {})
        self.assertEqual(r["unit_errors"], [])
        self.assertEqual(r["partial"], [])
        self.assertEqual(r["not_run"], [])
        self.assertTrue(r["controls_ok"])
        self.assertEqual(r["group_order"], 12000)
        self.assertEqual(r["indep52_sha256"], INDEP52_SHA256)
        self.assertNotIn("error", r["check"])
        self.assertNotIn("comparison_error", r["check"])

    def test_orbits(self):
        r = self.rep
        for a, n in REPS.items():
            self.assertEqual(r["orbit_reps"][str(a)], n)
            self.assertEqual(r["check"]["burnside"][str(a)], n)
            self.assertEqual(self.main["main"]["stats"]["reps"][str(a)]["count"], n)

    def test_case_list_complete(self):
        allc = sorted(tuple(c) for c in self.rep["check"]["cell_sizes_all"])
        self.assertEqual(allc, sorted(PART_A + K52_CELLS))
        self.assertEqual(len(allc), 20)

    def test_cells_equal_main(self):
        mcells = {(c["a"], c["b"]): c for c in self.main["main"]["stats"]["cells"]}
        self.assertEqual(sorted(mcells), sorted(PART_A))
        self.assertTrue(self.main["main"]["complete"])
        self.assertIsNone(self.main["main"]["best_found"])
        units = self.rep["units"]
        for a, b in PART_A:
            c = self.rep["cells"]["%d,%d" % (a, b)]
            m = mcells[(a, b)]
            self.assertTrue(c["complete"], (a, b))
            self.assertTrue(m["done"], (a, b))
            self.assertEqual(c["reps_total"], REPS[a])
            self.assertEqual(c["reps_done"], REPS[a])
            self.assertEqual(m["reps_total"], REPS[a])
            self.assertEqual(c["b_sets"], m["b_sets"], (a, b))
            self.assertEqual(c["canonical"], m["canonical"], (a, b))
            self.assertEqual(c["found"], 0, (a, b))
            mine = [u for u in units if (u["a"], u["b"]) == (a, b)]
            self.assertEqual(sorted(u["rep_index"] for u in mine), list(range(REPS[a])))
            self.assertEqual(sum(u["b_sets"] for u in mine), c["b_sets"])
            self.assertEqual(sum(u["canonical"] for u in mine), c["canonical"])
            for u in mine:
                self.assertEqual(u["status"], "done")
                self.assertEqual(u["found"], [])
                self.assertLessEqual(u["canonical"], u["b_sets"])
        self.assertTrue(self.rep["check"]["comparison"]["all_equal"])

    def test_totals(self):
        cells = [self.rep["cells"]["%d,%d" % c] for c in PART_A]
        self.assertEqual(sum(c["b_sets"] for c in cells), 1432860)
        self.assertEqual(sum(c["canonical"] for c in cells), 162623)


if __name__ == "__main__":
    unittest.main()
