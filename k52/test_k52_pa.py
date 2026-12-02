# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 gate batch pa-v1: the independent program on the small-slice cells (k50 part a).

Run 20261202T204623Z.  The F_5^3 question (is there an almost Kakeya set with at most 44
points?) splits into cells (a, b) = (smallest slice, second smallest slice).  Up to now the
independent program indep52.py (unchanged, run through par53.gate_run, unchanged) has covered
the nine cells with a = 6, 7, 8 and agrees with the main program everywhere.  The eleven cells
with a <= 5 -- (3,9), (3,10), (4,7)-(4,10), (5,5)-(5,9) -- were searched only by the main
program (k50 run exact-a-v1, 124.8 s, nothing found).  This batch runs all of them with the
independent program and compares, cell by cell, the number of orbit representatives (and
Burnside's count), the number of admissible second slices and of their translation classes
with the main program's stored cell totals (k50/results/exact-a-v1.json), and requires that
nothing is found.  It also checks that the cells of part a and the nine cells of k51/k52
together are exactly indep52.cell_sizes(5, 25, 44), the complete list of cases.

Predictions (written before the run): the batch finishes every unit inside the window (85%);
all eleven cells equal the main program's counts (93%); nothing found (98%).

Writes OUT/pa-v1.json before asserting."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import indep52 as I  # noqa: E402
import par53 as P  # noqa: E402

OUT = os.environ.get("K52_OUT") or os.path.join(
    r"E:\MV2-Pursuit\work", "20261202T204623Z-mathematics", "gate-out", "k52")
LABEL = "pa-v1"
PART_A = [(3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10),
          (5, 5), (5, 6), (5, 7), (5, 8), (5, 9)]
K52_CELLS = [(6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8), (7, 9), (8, 8), (8, 9)]
MAIN = os.path.join(os.path.dirname(_HERE), "k50", "results", "exact-a-v1.json")


def compare(rep, main):
    """Cell-by-cell comparison with the main program's stored part-a cells."""
    mcells = {(c["a"], c["b"]): c for c in main["main"]["stats"]["cells"]}
    mreps = main["main"]["stats"]["reps"]
    rows = []
    for a, b in PART_A:
        mine = rep.get("cells", {}).get("%d,%d" % (a, b))
        m = mcells.get((a, b))
        row = {"cell": [a, b], "indep": mine, "main": m, "equal": False}
        if mine is not None and m is not None:
            row["equal"] = (mine["complete"] and m.get("done") is True
                            and mine["reps_total"] == m["reps_total"]
                            and mine["b_sets"] == m["b_sets"]
                            and mine["canonical"] == m["canonical"]
                            and mine["found"] == 0)
        rows.append(row)
    return {"rows": rows,
            "main_cells": sorted(mcells),
            "main_reps": {k: (v["count"] if isinstance(v, dict) else v)
                          for k, v in mreps.items()},
            "main_statement": main["main"].get("statement"),
            "main_complete": main["main"].get("complete"),
            "all_equal": all(r["equal"] for r in rows)}


class TestK52PartA(unittest.TestCase):
    def test_part_a(self):
        plan = [(a, b, None) for a, b in PART_A]
        rep = P.gate_run(LABEL, plan, unit_seconds=420.0, stop_seconds=450.0)
        extra = {}
        try:
            geo = I.Geometry(5, 2)
            group = geo.affine_group()
            extra["burnside"] = {str(k): I.burnside_orbits(geo.n, k, group) for k in (3, 4, 5)}
            extra["cell_sizes_all"] = [list(c) for c in I.cell_sizes(5, geo.n, 44)]
        except Exception as exc:  # recorded, then asserted below
            extra["error"] = repr(exc)
        try:
            with open(MAIN, "r", encoding="utf-8") as fh:
                main = json.load(fh)
            extra["comparison"] = compare(rep, main)
        except Exception as exc:
            extra["comparison_error"] = repr(exc)
        rep["check"] = extra
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)

        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertTrue(rep["controls_ok"])
        self.assertEqual(rep["group_order"], 12000)
        self.assertEqual(rep["partial"], [])
        self.assertEqual(rep["not_run"], [])
        self.assertNotIn("error", extra)
        self.assertNotIn("comparison_error", extra)
        # orbit representatives: own enumeration = Burnside = main program
        cmp_ = extra["comparison"]
        for k in ("3", "4", "5"):
            self.assertEqual(rep["orbit_reps"][k], extra["burnside"][k], k)
            self.assertEqual(rep["orbit_reps"][k], cmp_["main_reps"][k], k)
        # the case list is complete: part a + the nine k51/k52 cells = every cell
        self.assertEqual(sorted(tuple(c) for c in extra["cell_sizes_all"]),
                         sorted(PART_A + K52_CELLS))
        self.assertEqual([tuple(c) for c in cmp_["main_cells"]], sorted(PART_A))
        self.assertTrue(cmp_["main_complete"])
        for row in cmp_["rows"]:
            self.assertTrue(row["equal"], row["cell"])
        self.assertTrue(cmp_["all_equal"])
        for u in rep["units"]:
            self.assertEqual(u["found"], [], (u["a"], u["b"], u["rep_index"]))


if __name__ == "__main__":
    unittest.main()
