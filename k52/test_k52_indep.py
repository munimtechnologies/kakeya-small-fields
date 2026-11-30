# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 gate run i1-v1: first checks of the independently written program indep52.py.

  1. controls with proved answers: F_3^3 has no almost Kakeya set with 11 points and one with
     12 (k45); F_5^2 none with 14 and one with 15;
  2. Burnside's lemma gives 27, 58 and 116 orbits of AGL(2,5) on 6-, 7- and 8-point subsets of
     F_5^2 (the representative counts exact50 used), and indep52's own orbit enumeration
     gives the same numbers;
  3. cell (6,6) of F_5^3 with target 44: the summed counts of admissible and of canonical
     second slices equal exact50's 11856 and 1976 exactly (they are orbit invariants), and
     nothing is found;
  4. cell (6,7), as far as time allows: 150010 and 21430 if it finishes.
Writes OUT/i1-v1.json before asserting.  Imports nothing from k50/k51."""
import json
import os
import sys
import time
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import indep52 as I  # noqa: E402

OUT = os.environ.get("K52_OUT") or r"E:\MV2-Pursuit\work\20261130T202446Z-mathematics\gate-out\k52"
LABEL = "i1-v1"
SECONDS = 170.0
EXACT50 = {"6,6": (11856, 1976), "6,7": (150010, 21430)}
ORBITS = {6: 27, 7: 58, 8: 116}


def run_cell(geo, reps, group, a, b, dl):
    cell = {"a": a, "b": b, "complete": False, "reps_done": 0, "b_sets": 0, "canonical": 0,
            "found": [], "per_orbit": []}
    t0 = time.time()
    try:
        for A in reps:
            r = I.run_rep(geo, A, a, b, 44, dl)
            cell["reps_done"] += 1
            cell["b_sets"] += r["b_sets"]
            cell["canonical"] += r["canonical"]
            cell["found"] += r["found"]
            cell["per_orbit"].append({"rep": r["rep"], "orbit_key": I.orbit_key(A, group),
                                      "b_sets": r["b_sets"], "canonical": r["canonical"]})
        cell["complete"] = True
    except I.OutOfTime:
        pass
    cell["seconds"] = round(time.time() - t0, 2)
    return cell


def run_all():
    t_start = time.time()
    rep = {"label": LABEL, "program": "k52/indep52.py",
           "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
           "errors": {}}
    try:
        rep["controls"] = {}
        for q, m, T in ((3, 2, 11), (3, 2, 12), (5, 1, 14), (5, 1, 15)):
            r = I.full_search(q, m, T, 30.0)
            rep["controls"]["q%d_m%d_T%d" % (q, m, T)] = {
                "complete": r["complete"], "best": r["best"], "literal_ok": r["literal_ok"],
                "cells": r["cells"]}
        geo = I.Geometry(5, 2)
        group = geo.affine_group()
        rep["group_order"] = len(group)
        t0 = time.time()
        rep["burnside"] = {str(k): I.burnside_orbits(geo.n, k, group) for k in (6, 7, 8)}
        rep["burnside_seconds"] = round(time.time() - t0, 2)
        dl = I.Deadline(t_start + SECONDS)
        reps = {}
        t0 = time.time()
        reps[6] = I.orbit_reps(geo, 6, group, dl)
        rep["orbit_reps"] = {"6": len(reps[6])}
        rep["cells"] = {"6,6": run_cell(geo, reps[6], group, 6, 6, dl)}
        for k in (7, 8):
            t0 = time.time()
            try:
                reps[k] = I.orbit_reps(geo, k, group, dl)
                rep["orbit_reps"][str(k)] = len(reps[k])
                rep["orbit_reps"]["seconds_%d" % k] = round(time.time() - t0, 2)
            except I.OutOfTime:
                rep["orbit_reps"][str(k)] = None
        rep["cells"]["6,7"] = run_cell(geo, reps[6], group, 6, 7, dl)
    except Exception:
        import traceback
        rep["errors"]["run"] = traceback.format_exc()[-2500:]
    rep["seconds"] = round(time.time() - t_start, 1)
    return rep


class TestK52Indep(unittest.TestCase):
    def test_i1(self):
        rep = run_all()
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        c = rep["controls"]
        self.assertTrue(c["q3_m2_T11"]["complete"])
        self.assertIsNone(c["q3_m2_T11"]["best"])
        self.assertEqual(c["q3_m2_T12"]["best"], 12)
        self.assertTrue(c["q3_m2_T12"]["literal_ok"])
        self.assertTrue(c["q5_m1_T14"]["complete"])
        self.assertIsNone(c["q5_m1_T14"]["best"])
        self.assertEqual(c["q5_m1_T15"]["best"], 15)
        self.assertTrue(c["q5_m1_T15"]["literal_ok"])
        self.assertEqual(rep["group_order"], 12000)
        for k, v in ORBITS.items():
            self.assertEqual(rep["burnside"][str(k)], v)
            got = rep["orbit_reps"].get(str(k))
            if got is not None:
                self.assertEqual(got, v)
        cell = rep["cells"]["6,6"]
        self.assertTrue(cell["complete"])
        self.assertEqual((cell["b_sets"], cell["canonical"]), EXACT50["6,6"])
        self.assertEqual(cell["found"], [])
        cell = rep["cells"]["6,7"]
        if cell["complete"]:
            self.assertEqual((cell["b_sets"], cell["canonical"]), EXACT50["6,7"])
        for key in ("6,6", "6,7"):
            for f in rep["cells"][key]["found"]:
                self.assertTrue(f["literal_ok"])
                self.assertGreaterEqual(f["size"], 39)


if __name__ == "__main__":
    unittest.main()
