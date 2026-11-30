# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51 gate run g3-v1 (parallel): continue the exact F_5^3 search (is Dvir's 45 the minimum?).
Runs, with par51's worker processes: the controls (F_3^3 minimum 12, F_5^2 minimum 15), all
27 units of cell (6,6) (their summed counts must equal k50's 11856 / 1976, so the parallel
runner is the same search), then the units g1/g2 did not finish in cell (7,8) and cell (8,8),
as far as the time allows.  Asserts only method facts; writes OUT/g3-v1.json first."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import par51 as P  # noqa: E402

OUT = os.environ.get("K51_OUT") or r"E:\MV2-Pursuit\work\20261130T162342Z-mathematics\gate-out\k51"
LABEL = "g3-v1"
DONE_78 = {0, 19, 38, 57, 18, 37, 56, 17, 36, 55}   # finished in g2-v1
DONE_88 = {0, 39, 78, 1, 40}                         # finished in g2-v1
PLAN = [(7, 8, [i for i in range(58) if i not in DONE_78]),
        (8, 8, [i for i in range(116) if i not in DONE_88])]


class TestK51G3(unittest.TestCase):
    def test_g3(self):
        rep = P.gate_run(LABEL, PLAN)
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
