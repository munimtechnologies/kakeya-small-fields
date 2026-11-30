# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51 gate run g5-v1 (parallel, par51): continue the exact F_5^3 search (is Dvir's 45 the
minimum?).  Runs the controls, all 27 units of cell (6,6) (summed counts must equal k50's
11856 / 1976), then the units of cell (7,9) that g2/g4 did not finish (41-57) and cell (8,8)
representatives 47-77 (g2/g3 finished 0-46, 78).  Asserts only method facts; writes
OUT/g5-v1.json first."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import par51 as P  # noqa: E402

OUT = os.environ.get("K51_OUT") or r"E:\MV2-Pursuit\work\20261130T202446Z-mathematics\gate-out\k51"
LABEL = "g5-v1"
PLAN = [(7, 9, list(range(41, 58))), (8, 8, list(range(47, 78)))]


class TestK51G5(unittest.TestCase):
    def test_g5(self):
        rep = P.gate_run(LABEL, PLAN, unit_seconds=420.0, stop_seconds=450.0)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertTrue(rep["controls_ok"], rep["controls"])
        r = rep["reproduction"]["6,6"]
        self.assertEqual(r["units"], 27)
        self.assertEqual((r["b_sets"], r["canonical"]), (r["k50_b_sets"], r["k50_canonical"]))
        self.assertEqual(r["found"], 0)
        for u in rep["units"] + rep["partial"]:
            for f in u.get("found", []):
                self.assertTrue(f["literal_ok"], u["rep"])
                self.assertEqual(f["size"], f["claimed"], u["rep"])
                self.assertGreaterEqual(f["size"], 39, u["rep"])


if __name__ == "__main__":
    unittest.main()
