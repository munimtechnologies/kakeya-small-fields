# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k46 independent check, part 1: method checks, then F_3^4 at T = 22 for smallest slice 3-5.
Asserts only the method checks (known values 6 in F_3^2 and 12 in F_3^3, found at the true
value and absent one below; every orbit list accounts for all subsets) and that every set
the search reports passes the line-by-line check.  The F_3^4 outcome is recorded, not
asserted.  Writes OUT/indep-1-v1.json before asserting."""
import json
import os
import sys
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import indep  # noqa: E402

OUT = os.environ.get("K46_OUT") or r"E:\MV2-Pursuit\work\20261129T212937Z-mathematics\gate-out\k46"


class TestK46Indep1(unittest.TestCase):
    def test_part1(self):
        rep = {"label": "indep-1-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "checks": {}, "main": None, "errors": {}}
        for key, m, T in (("m1_T6", 1, 6), ("m1_T5", 1, 5), ("m2_T12", 2, 12), ("m2_T11", 2, 11)):
            try:
                rep["checks"][key] = indep.search(m, T, max_seconds=60.0)
            except Exception:
                rep["errors"][key] = traceback.format_exc()
        try:
            rep["main"] = indep.search(3, 22, a_values=[3, 4, 5], max_seconds=480.0)
        except Exception:
            rep["errors"]["main"] = traceback.format_exc()
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "indep-1-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        c = rep["checks"]
        for key, size in (("m1_T6", 6), ("m2_T12", 12)):
            self.assertTrue(c[key]["complete"], key)
            self.assertTrue(c[key]["found"], key)
            self.assertEqual(c[key]["size"], size, key)
            self.assertTrue(c[key]["literal_ok"], key)
        for key in ("m1_T5", "m2_T11"):
            self.assertTrue(c[key]["complete"], key)
            self.assertFalse(c[key]["found"], key)
        for r in list(c.values()) + [rep["main"]]:
            for a, o in r["stats"]["orbits"].items():
                self.assertEqual(o["covered"], o["expected"], a)
                self.assertEqual(o["sizes_sum"], o["expected"], a)
        self.assertEqual(rep["main"]["stats"]["GL_order"], 11232)
        if rep["main"]["found"]:
            self.assertTrue(rep["main"]["literal_ok"])


if __name__ == "__main__":
    unittest.main()
