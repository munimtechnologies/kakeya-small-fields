# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k46 independent check, part 5: F_3^4 at T = 22, smallest slice of size 7, orbit
representatives 8-15; then a positive control: with the smallest slice fixed to
A = {0,1}^3 minus (1,1,1) (the smallest slice of tri-c-v1's 23-point set) the search at
T = 23 must find a set of at most 23 points that passes the line-by-line check.
Asserts only: no error, the orbit list accounts for all 7-subsets, the positive control,
and that any reported set passes the line-by-line check.  Writes OUT/indep-5-v1.json first."""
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


class TestK46Indep5(unittest.TestCase):
    def test_part5(self):
        rep = {"label": "indep-5-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "main": None, "control": None, "errors": {}}
        try:
            rep["main"] = indep.search(3, 22, a_values=[7], rep_range=[8, 16], max_seconds=420.0)
        except Exception:
            rep["errors"]["main"] = traceback.format_exc()
        try:
            pts, where, _, _ = indep.make_space(3)
            A = indep.mask_of(where[p] for p in pts if all(c in (0, 1) for c in p) and p != (1, 1, 1))
            rep["control"] = indep.search(3, 23, a_values=[7], extra_A=[A], max_seconds=150.0)
            rep["control"]["A"] = [list(pts[e]) for e in indep.elems_of(A)]
        except Exception:
            rep["errors"]["control"] = traceback.format_exc()
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "indep-5-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        for a, o in rep["main"]["stats"]["orbits"].items():
            self.assertEqual(o["covered"], o["expected"], a)
        if rep["main"]["found"]:
            self.assertTrue(rep["main"]["literal_ok"])
        ctl = rep["control"]
        self.assertTrue(ctl["found"])
        self.assertLessEqual(ctl["size"], 23)
        self.assertTrue(ctl["literal_ok"])


if __name__ == "__main__":
    unittest.main()
