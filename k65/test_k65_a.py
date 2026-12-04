# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k65 route 2, first gate batch ra-v1: all seven controls plus a timed sample.

The sample runs whole cells with first slices of 3 to 6 points, cheapest first (by route 1's
times), until the 110 s deadline.  For every cell that both routes have finished, it records
two cross-checks against route 1's stored batch reports (kb-v1, kc-v1, kd-v1):
  * "canonical": the number of second slices up to translation; an invariant of the cell,
    so the two routes must agree exactly;
  * route 1's "leaves" and route 2's "survivors": route 1 found no leaf in any of these
    cells, so route 2 should find no (A, B) pair whose unions fit the budget.
The comparison is recorded, not asserted (the code goes in only if its own controls pass).
Asserts: no errors, every control ok, orbit counts 2/5/11/27, no hit failing its literal
check, out_of_range 0, survivor_without_union 0.  Writes gate-out/k65/ra-v1.json and
ra-v1-compare.json in run 20261204T203505Z's folder BEFORE asserting."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
WORK = r"E:\MV2-Pursuit\work"
OUT = os.path.join(WORK, "20261204T203505Z-mathematics", "gate-out", "k65")
ROUTE1 = [os.path.join(WORK, "20261204T122739Z-mathematics", "gate-out", "k64", "kb-v1.json"),
          os.path.join(WORK, "20261204T191130Z-mathematics", "gate-out", "k64", "kc-v1.json"),
          os.path.join(WORK, "20261204T191130Z-mathematics", "gate-out", "k64", "kd-v1.json")]

import route48 as R  # noqa: E402

PLAN = [(4, 7), (4, 8), (3, 9), (5, 5), (4, 9), (3, 10), (5, 6), (6, 6), (3, 11), (4, 10),
        (5, 7), (6, 7), (5, 8), (6, 8), (5, 9), (6, 9), (5, 10)]


def route1_cells():
    """Per cell: units done, canonical and leaves summed over route 1's done units."""
    seen, cells = set(), {}
    for p in ROUTE1:
        try:
            with open(p) as fh:
                rep = json.load(fh)
        except Exception:
            continue
        for u in rep.get("units", []):
            if u.get("status") != "done":
                continue
            key = (u["a"], u["b"], u["rep_index"])
            if key in seen:
                continue
            seen.add(key)
            c = cells.setdefault("%d,%d" % (u["a"], u["b"]),
                                 {"units": 0, "canonical": 0, "leaves": 0})
            c["units"] += 1
            c["canonical"] += u.get("canonical", 0)
            c["leaves"] += u.get("leaves", 0)
    for k, c in cells.items():
        a = int(k.split(",")[0])
        c["complete"] = c["units"] == R.ORBITS25[a]
    return cells


class TestK65A(unittest.TestCase):
    def test_a_controls_and_sample(self):
        self.assertEqual(sorted(PLAN), sorted(c for c in R.CELLS47 if c[0] <= 6))
        rep = R.gate_run("ra-v1", [(a, b, None) for a, b in PLAN], unit_seconds=110.0,
                         stop_seconds=130.0, control_seconds=90.0)
        cmp_ = {"route1_files": ROUTE1, "cells": {}}
        try:
            r1 = route1_cells()
            for key, c2 in rep.get("cells", {}).items():
                c1 = r1.get(key)
                row = {"route2_complete": c2["complete"], "route2_canonical": c2["canonical"],
                       "route2_survivors": c2["survivors"], "route2_unions": c2["unions"],
                       "route2_seconds": c2["seconds"]}
                if c1:
                    row.update({"route1_complete": c1["complete"],
                                "route1_canonical": c1["canonical"],
                                "route1_leaves": c1["leaves"]})
                    if c1["complete"] and c2["complete"]:
                        row["canonical_equal"] = c1["canonical"] == c2["canonical"]
                        row["both_empty"] = c1["leaves"] == 0 and c2["survivors"] == 0
                cmp_["cells"][key] = row
            both = [r for r in cmp_["cells"].values() if "canonical_equal" in r]
            cmp_["cells_compared"] = len(both)
            cmp_["canonical_all_equal"] = all(r["canonical_equal"] for r in both)
            cmp_["all_both_empty"] = all(r["both_empty"] for r in both)
        except Exception as exc:
            cmp_["error"] = repr(exc)
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "ra-v1.json"), "w") as fh:
                json.dump(rep, fh, indent=1)
            with open(os.path.join(OUT, "ra-v1-compare.json"), "w") as fh:
                json.dump(cmp_, fh, indent=1)
        except Exception:
            pass
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertEqual(rep.get("control_errors"), {})
        self.assertTrue(rep["controls_ok"])
        self.assertEqual(rep["orbit_reps"], {"3": 2, "4": 5, "5": 11, "6": 27})
        self.assertEqual(rep["totals"]["hits_literal_fail"], 0)
        self.assertEqual(rep["totals"]["out_of_range"], 0)
        self.assertEqual(rep["totals"]["survivor_without_union"], 0)


if __name__ == "__main__":
    unittest.main()
