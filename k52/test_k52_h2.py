# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 gate batch h2-v1 (independent program, par53 via batch54, six worker processes).

The main program (k50/k51) has finished every cell of the F_5^3 search with target 44.  This
batch runs the independent program indep52.py (unchanged) on its own orbits 58-115 of cell
(8,8), then orbits 58-115 of cell (8,9), in a 505 s unit window (hard stop 520 s); units not
finished inside the window are reported as partial or not run, never counted.  Every finished
unit is compared orbit by orbit with the main program's stored units (k51/results/).  h1-v1
runs orbits 0-57 of the same two cells.

Asserts method facts, that every finished unit matches a main-program orbit with identical
counts, and that any set found is a real almost Kakeya set (line-checked); writes
OUT/h2-v1.json first."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import batch54 as B  # noqa: E402

OUT = os.environ.get("K52_OUT") or r"E:\MV2-Pursuit\work\20261202T070523Z-mathematics\gate-out\k52"
LABEL = "h2-v1"
PLAN = [(8, 8, list(range(58, 116))), (8, 9, list(range(58, 116)))]


class TestK52H2(unittest.TestCase):
    def test_h2(self):
        rep = B.run_batch(LABEL, PLAN, unit_seconds=505.0, stop_seconds=520.0)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertEqual(rep["mode"], "parallel")
        self.assertTrue(rep["controls_ok"], rep["controls"])
        self.assertEqual(rep["group_order"], 12000)
        self.assertEqual(rep["orbit_reps"], {"8": 116})
        for u in rep["units"]:
            for f in u["found"]:
                self.assertTrue(f["literal_ok"])
                self.assertGreaterEqual(f["size"], 39)
        for cell, e in rep["vs_main"].items():
            self.assertEqual(e["main_orbits_loaded"], 116, cell)
            self.assertEqual(e["main_duplicates_disagree"], 0, cell)
            self.assertEqual(e["mismatches"], [], cell)
            self.assertEqual(e["unmatched"], [], cell)


if __name__ == "__main__":
    unittest.main()
