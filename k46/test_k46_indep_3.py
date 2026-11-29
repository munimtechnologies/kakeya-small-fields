# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k46 independent check, part 3: F_3^4 at T = 22, smallest slice of size 6, orbit
representatives 5-9.  Asserts only that the run raises no error, that the orbit list
accounts for all 6-subsets, and that any reported set passes the line-by-line check.
Writes OUT/indep-3-v1.json before asserting."""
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


class TestK46Indep3(unittest.TestCase):
    def test_part3(self):
        rep = {"label": "indep-3-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "main": None, "errors": {}}
        try:
            rep["main"] = indep.search(3, 22, a_values=[6], rep_range=[5, 10], max_seconds=540.0)
        except Exception:
            rep["errors"]["main"] = traceback.format_exc()
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "indep-3-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        for a, o in rep["main"]["stats"]["orbits"].items():
            self.assertEqual(o["covered"], o["expected"], a)
        if rep["main"]["found"]:
            self.assertTrue(rep["main"]["literal_ok"])


if __name__ == "__main__":
    unittest.main()
