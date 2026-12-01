# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 gate run p1-v1: the independently written program (indep52.py, run in parallel by
par53.py) over cells (6,6), (6,7), (7,7), (6,8), (6,9) and (7,8) of F_5^3 with target 44, as
far as the window allows, compared with the main program's stored results.

The main program's code is NOT imported.  Only its stored outputs are read
(k50/results/exact-b-v1.json, k51/results/g1-v1.json, g2-v1.json, g3-v1.json).  Each main unit's
first slice (an exact50 bit mask) is converted to this program's numbering and mapped to its
orbit key (the smallest bit mask in its AGL(2,5)-orbit).  For every orbit both programs
finished, the number of admissible second slices and of translation classes must be equal (both
are orbit invariants).  For every cell this program completes, the cell totals must equal the
main program's.  Asserts: no errors, controls at their proved minima, cells (6,6) and (6,7)
complete with exact50's 11856 / 1976 and 150010 / 21430, no set found, no per-orbit mismatch
and no total mismatch.  Writes OUT/p1-v1.json before asserting."""
import json
import os
import sys
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import indep52 as I  # noqa: E402
import par53 as P  # noqa: E402

OUT = os.environ.get("K52_OUT") or r"E:\MV2-Pursuit\work\20261201T003612Z-mathematics\gate-out\k52"
LABEL = "p1-v1"
PLAN = [(6, 6, None), (6, 7, None), (7, 7, None), (6, 8, None), (6, 9, None), (7, 8, None)]
EXACT50 = {"6,6": (11856, 1976), "6,7": (150010, 21430)}
MAIN_RUNS = ("g1-v1", "g2-v1", "g3-v1")
PER_UNIT_CELLS = {(6, 9): 16, (7, 7): 58, (7, 8): 58}  # cell -> orbits the main units cover


def load(path):
    with open(path) as fh:
        return json.load(fh)


def main_data(geo, group):
    k50 = load(os.path.join(_ROOT, "k50", "results", "exact-b-v1.json"))
    k50cells = {(c["a"], c["b"]): c for c in k50["parts"]["a6"]["stats"]["cells"]}
    per = {}
    for name in MAIN_RUNS:
        d = load(os.path.join(_ROOT, "k51", "results", name + ".json"))
        for u in d["units"]:
            cell = (u.get("a"), u.get("b"))
            if cell not in PER_UNIT_CELLS or "A" not in u:
                continue
            if "status" in u and u["status"] != "done":
                continue
            key = I.orbit_key(I.main_mask_to_rep(geo, u["A"]), group)
            per.setdefault(cell, {}).setdefault(key, set()).add((u["b_sets"], u["canonical"]))
    return k50cells, per


def main_total(cell, k50cells, per):
    c = k50cells.get(cell)
    if cell in ((6, 6), (6, 7), (6, 8)):
        return (c["b_sets"], c["canonical"]) if c and c["done"] else None
    pm = per.get(cell, {})
    if len(pm) != PER_UNIT_CELLS[cell] or any(len(v) != 1 for v in pm.values()):
        return None
    bs = sum(next(iter(v))[0] for v in pm.values())
    cs = sum(next(iter(v))[1] for v in pm.values())
    if cell == (6, 9):
        if not c or c["reps_done"] != 11:
            return None
        bs += c["b_sets"]
        cs += c["canonical"]
    return (bs, cs)


def compare(rep):
    geo = I.Geometry(5, 2)
    group = geo.affine_group()
    k50cells, per = main_data(geo, group)
    out = {"main_orbits_loaded": {"%d,%d" % k: len(v) for k, v in per.items()}}
    for key, cell in rep["cells"].items():
        ab = (cell["a"], cell["b"])
        mine = [u for u in rep["units"] if (u["a"], u["b"]) == ab]
        pm = per.get(ab, {})
        mism, matched = [], 0
        for u in mine:
            vals = pm.get(u["orbit_key"])
            if vals is None:
                continue
            matched += 1
            if vals != {(u["b_sets"], u["canonical"])}:
                mism.append({"rep_index": u["rep_index"], "orbit_key": u["orbit_key"],
                             "indep": [u["b_sets"], u["canonical"]],
                             "main": sorted(list(v) for v in vals)})
        mt = main_total(ab, k50cells, per)
        e = {"indep_done": len(mine), "matched_orbits": matched, "mismatches": mism,
             "indep_complete": cell["complete"],
             "indep_total": [cell["b_sets"], cell["canonical"]],
             "main_total": list(mt) if mt else None}
        e["totals_equal"] = ((list(mt) == e["indep_total"]) if (mt and cell["complete"])
                             else None)
        out[key] = e
    return out


class TestK52P1(unittest.TestCase):
    def test_p1(self):
        rep = P.gate_run(LABEL, PLAN, unit_seconds=400.0, stop_seconds=430.0)
        try:
            rep["vs_main"] = compare(rep)
        except Exception:
            rep["errors"]["vs_main"] = traceback.format_exc()[-2500:]
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertTrue(rep["controls_ok"], rep["controls"])
        self.assertEqual(rep["group_order"], 12000)
        self.assertEqual(rep["orbit_reps"], {"6": 27, "7": 58})
        for key, want in EXACT50.items():
            c = rep["cells"][key]
            self.assertTrue(c["complete"], key)
            self.assertEqual((c["b_sets"], c["canonical"]), want, key)
        for u in rep["units"]:
            for f in u["found"]:
                self.assertTrue(f["literal_ok"])
                self.assertGreaterEqual(f["size"], 39)
        self.assertEqual(sum(c["found"] for c in rep["cells"].values()), 0)
        for key, e in rep["vs_main"].items():
            if key == "main_orbits_loaded":
                continue
            self.assertEqual(e["mismatches"], [], key)
            self.assertIsNot(e["totals_equal"], False, key)


if __name__ == "__main__":
    unittest.main()
