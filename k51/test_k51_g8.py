# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51 gate run g8-v1 (parallel, par52 split runner, K = 1).

1. Controls; cell (6,6) cut into K = 2 sub-units (merged counts must equal k50's 11856 / 1976).
2. Cell (6,9) representatives 0-10 again, as stored per-unit results.  k50's exact-b run
   finished them in 2026-11-30 but stored only a cell total, and that total also holds the
   partial counts of representative 11 (the run timed out inside it; see k52/RESULT.md).  With
   per-unit counts the independent program's p1 run (k52/results/p1-v1.json) can be compared
   orbit by orbit on all 27 orbits of cell (6,9).
3. The last open cell (8,9): representatives 14-16 and 18-40 (g6 and g7 finished 0-13 and 17).

The (6,9) comparison reads only stored outputs of indep52 (p1-v1.json) and uses indep52's
orbit keys (smallest bit mask in the AGL(2,5)-orbit, a program-independent invariant).
Asserts method facts and that every finished (6,9) unit equals the independent program's
count for its orbit.  Writes OUT/g8-v1.json first."""
import json
import os
import sys
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
_K52 = os.path.join(_ROOT, "k52")
for _p in (_HERE, _K52):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import par52 as P  # noqa: E402

OUT = os.environ.get("K51_OUT") or r"E:\MV2-Pursuit\work\20261201T081849Z-mathematics\gate-out\k51"
LABEL = "g8-v1"
PLAN = [(6, 9, list(range(11)), 1), (8, 9, [14, 15, 16] + list(range(18, 41)), 1)]


def load(path):
    with open(path) as fh:
        return json.load(fh)


def compare_69(rep):
    import indep52 as I
    geo = I.Geometry(5, 2)
    group = geo.affine_group()
    p1 = load(os.path.join(_K52, "results", "p1-v1.json"))
    ind = {u["orbit_key"]: (u["b_sets"], u["canonical"]) for u in p1["units"]
           if (u["a"], u["b"]) == (6, 9) and u["status"] == "done"}
    g1 = load(os.path.join(_HERE, "results", "g1-v1.json"))
    mine = [u for u in rep["units"] if (u["a"], u["b"]) == (6, 9)]
    rows, mism = [], []
    for u in mine:
        k = I.orbit_key(I.main_mask_to_rep(geo, u["A"]), group)
        row = {"rep": u["rep"], "orbit_key": k, "main": [u["b_sets"], u["canonical"]],
               "indep": list(ind[k]) if k in ind else None}
        rows.append(row)
        if row["indep"] != row["main"]:
            mism.append(row)
    out = {"indep_orbits": len(ind), "main_units_0_10": len(mine), "rows": rows,
           "mismatches": mism}
    reps_done = sorted(u["rep"] for u in mine)
    g1_69 = [u for u in g1["units"] if (u["a"], u["b"]) == (6, 9)]
    out["g1_reps"] = sorted(u["rep"] for u in g1_69)
    if reps_done == list(range(11)) and out["g1_reps"] == list(range(11, 27)):
        tot = [sum(u["b_sets"] for u in mine + g1_69), sum(u["canonical"] for u in mine + g1_69)]
        out["main_total_per_unit"] = tot
        out["indep_total"] = [p1["cells"]["6,9"]["b_sets"], p1["cells"]["6,9"]["canonical"]]
        out["totals_equal"] = tot == out["indep_total"]
        keys = {r["orbit_key"] for r in rows}
        for u in g1_69:
            keys.add(I.orbit_key(I.main_mask_to_rep(geo, u["A"]), group))
        out["distinct_orbits_main"] = len(keys)
    return out


class TestK51G8(unittest.TestCase):
    def test_g8(self):
        rep = P.gate_run(LABEL, PLAN, unit_seconds=460.0, stop_seconds=490.0)
        try:
            rep["vs_indep_69"] = compare_69(rep)
        except Exception:
            rep["errors"]["vs_indep_69"] = traceback.format_exc()[-2500:]
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertEqual(rep["inconsistent"], [])
        self.assertTrue(rep["controls_ok"], rep["controls"])
        r = rep["reproduction"]["6,6"]
        self.assertEqual(r["units"], 27)
        self.assertEqual((r["b_sets"], r["canonical"]), (r["k50_b_sets"], r["k50_canonical"]))
        self.assertEqual(r["found"], 0)
        for f in rep["sub_found"]:
            self.assertTrue(f["literal_ok"])
            self.assertEqual(f["size"], f["claimed"])
            self.assertGreaterEqual(f["size"], 39)
        v = rep["vs_indep_69"]
        self.assertEqual(v["mismatches"], [])
        if "totals_equal" in v:
            self.assertTrue(v["totals_equal"])
            self.assertEqual(v["distinct_orbits_main"], 27)


if __name__ == "__main__":
    unittest.main()
