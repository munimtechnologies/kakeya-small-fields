# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51 gate run g6-v1 (parallel, par52 split runner).  Runs the controls; cell (6,6) with
every unit cut into K = 2 sub-units (merged counts must equal k50's 11856 / 1976); the first
representative of the last cell (8,9) cut into K = 6 sub-units (to measure what an (8,9) unit
costs); then cell (8,8) representatives 79-115 as whole units (K = 1).  Asserts only method
facts (including that the sub-units of every finished unit agree); writes OUT/g6-v1.json
first."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import par52 as P  # noqa: E402

OUT = os.environ.get("K51_OUT") or r"E:\MV2-Pursuit\work\20261130T202446Z-mathematics\gate-out\k51"
LABEL = "g6-v1"
PLAN = [(8, 9, [0], 6), (8, 8, list(range(79, 116)), 1)]


class TestK51G6(unittest.TestCase):
    def test_g6(self):
        rep = P.gate_run(LABEL, PLAN, unit_seconds=400.0, stop_seconds=430.0)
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


if __name__ == "__main__":
    unittest.main()
