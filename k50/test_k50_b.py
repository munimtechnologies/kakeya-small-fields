# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k50 run exact-b-v1: is Dvir's 45-point almost Kakeya set smallest in F_5^3?
Part b: sets with at most 44 points whose smallest slice has exactly 6 points (300 s), then
a timed probe of smallest slice 7 (120 s) to measure how long the remaining parts take.
Same code as part a (exact50.py), whose controls are in test_k50_a.py.  Asserts only method
facts (no error; any set found is genuine, has the stated size and respects the Bukh-Chao
bound 39); completeness and outcome are recorded.  Writes OUT/exact-b-v1.json first."""
import json
import os
import sys
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import exact50  # noqa: E402

OUT = os.environ.get("K50_OUT") or r"E:\MV2-Pursuit\work\20261130T110915Z-mathematics\gate-out\k50"
LABEL = "exact-b-v1"
MADE = "AI agents working in MV2's name; not checked by a human mathematician"


class TestK50B(unittest.TestCase):
    def test_b(self):
        rep = {"label": LABEL, "made_with": MADE, "parts": {}, "errors": {}, "controls": {}}
        for T in (11, 12):
            try:
                r = exact50.search(3, 2, T, max_seconds=30.0)
                r.pop("points", None)
                rep["controls"]["q3_m2_T%d" % T] = r
            except Exception:
                rep["errors"]["q3_m2_T%d" % T] = traceback.format_exc()[-2500:]
        for key, avals, secs in (("a6", {6}, 300.0), ("a7_probe", {7}, 120.0)):
            try:
                rep["parts"][key] = exact50.search(5, 2, 44, a_values=avals, max_seconds=secs)
            except Exception:
                rep["errors"][key] = traceback.format_exc()[-2500:]
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        lo, hi = rep["controls"]["q3_m2_T11"], rep["controls"]["q3_m2_T12"]
        self.assertTrue(lo["complete"] and hi["complete"])
        self.assertIsNone(lo["best_found"])
        self.assertEqual(hi["minimum"], 12)
        self.assertTrue(hi["literal_ok"])
        for key, r in rep["parts"].items():
            if r["best_found"] is not None:
                self.assertEqual(r["literal_size"], r["best_found"], key)
                self.assertTrue(r["literal_ok"], key)
                self.assertGreaterEqual(r["best_found"], 39, key)


if __name__ == "__main__":
    unittest.main()
