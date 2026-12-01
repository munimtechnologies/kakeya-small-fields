# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51 gate run g13-v1 (parallel, par52 split runner), one of the last two batches of the main
program.  Runs the controls; cell (6,6) with every unit cut into K = 2 sub-units (merged counts
must equal k50's 11856 / 1976); then the last open cell (8,9), representatives 84-87 and
108-115 as whole units (K = 1).  g6-g11 finished 0-70 and 88-107; g12 is filed for 71-83.
Main window 490 s (hard stop 515 s).  Units not finished inside the window are reported as
open, never counted.

If the main batch ends early, the time left (to 530 s, hard stop 540 s) goes to the
independent program (k52/fill53.py: indep52 via par53, unchanged) on cell (7,9), orbits 29-57
of its own numbering, compared orbit by orbit with the main program's stored (7,9) units.

Asserts only method facts (and that no compared orbit disagrees); writes OUT/g13-v1.json first."""
import json
import os
import sys
import time
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_K52 = os.path.join(os.path.dirname(_HERE), "k52")
for _p in (_HERE, _K52):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import par52 as P  # noqa: E402
import fill53 as F  # noqa: E402

OUT = os.environ.get("K51_OUT") or r"E:\MV2-Pursuit\work\20261201T232301Z-mathematics\gate-out\k51"
LABEL = "g13-v1"
PLAN = [(8, 9, [84, 85, 86, 87] + list(range(108, 116)), 1)]
FILL_PLAN = [(7, 9, list(range(29, 58)))]


class TestK51G13(unittest.TestCase):
    def test_g13(self):
        t0 = time.time()
        rep = P.gate_run(LABEL, PLAN, unit_seconds=490.0, stop_seconds=515.0)
        try:
            rep["k52_fill"] = F.run_fill(LABEL + "-k52", FILL_PLAN, t0 + 530.0, t0 + 540.0)
        except Exception as exc:  # recorded, never hides the main result
            rep["k52_fill"] = {"errors": {"fill": repr(exc)}}
        rep["total_seconds"] = round(time.time() - t0, 1)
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
        fill = rep["k52_fill"]
        if "skipped" not in fill:
            self.assertEqual(fill["errors"], {})
            self.assertEqual(fill["unit_errors"], [])
            self.assertTrue(fill["controls_ok"], fill["controls"])
            self.assertEqual(fill["group_order"], 12000)
            self.assertEqual(fill["orbit_reps"], {"7": 58})
            for u in fill["units"]:
                for f in u["found"]:
                    self.assertTrue(f["literal_ok"])
                    self.assertGreaterEqual(f["size"], 39)
            for cell, e in fill.get("vs_main", {}).items():
                self.assertEqual(e["mismatches"], [], cell)
                self.assertEqual(e["main_duplicates_disagree"], 0, cell)


if __name__ == "__main__":
    unittest.main()
