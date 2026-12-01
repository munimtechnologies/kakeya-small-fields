# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-checks what k52/RESULT.md states about run i1-v1 from the stored output
k52/results/i1-v1.json, using only indep52.py (nothing from k50/k51):
  * no errors; the controls reached their proved minima (F_3^3: none with 11 points, one with
    12; F_5^2: none with 14, one with 15), each found set line-checked;
  * the affine group AGL(2,5) has 12000 elements, Burnside's lemma gives 27 / 58 / 116 orbits
    on 6- / 7- / 8-point subsets of F_5^2, and indep52's own orbit enumeration found as many;
  * cells (6,6) and (6,7) of F_5^3 (target 44) are complete, nothing was found, and their
    summed counts equal exact50's 11856 / 1976 and 150010 / 21430 exactly;
  * the per-orbit rows add up to those totals, there is one row per orbit, and each row's
    orbit key (smallest bit mask in the orbit) is recomputed here and matches."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import indep52 as I  # noqa: E402

EXACT50 = {"6,6": (11856, 1976), "6,7": (150010, 21430)}


class TestK52Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(_HERE, "results", "i1-v1.json")) as fh:
            cls.r = json.load(fh)
        cls.geo = I.Geometry(5, 2)
        cls.group = cls.geo.affine_group()

    def test_controls_and_orbits(self):
        r = self.r
        self.assertEqual(r["errors"], {})
        c = r["controls"]
        self.assertTrue(c["q3_m2_T11"]["complete"])
        self.assertIsNone(c["q3_m2_T11"]["best"])
        self.assertEqual(c["q3_m2_T12"]["best"], 12)
        self.assertTrue(c["q3_m2_T12"]["literal_ok"])
        self.assertTrue(c["q5_m1_T14"]["complete"])
        self.assertIsNone(c["q5_m1_T14"]["best"])
        self.assertEqual(c["q5_m1_T15"]["best"], 15)
        self.assertTrue(c["q5_m1_T15"]["literal_ok"])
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
                k = I.orbit_key(tuple(x["rep"]), self.group)
                self.assertEqual(k, x["orbit_key"], (key, x["rep"]))
                self.assertEqual(x["rep"][0], 0)
                self.assertEqual(len(x["rep"]), 6)
                keys.add(k)
            self.assertEqual(len(keys), 27, key)


if __name__ == "__main__":
    unittest.main()
