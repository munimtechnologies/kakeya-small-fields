# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k45 run indep-v2 (indep2.py + indep.py; no code shared with exact.py).
  F_3^3 at T = 12 (must find a 12-point set and finish) and T = 11 (must finish, none);
  F_4^3 at T = 23 (the open half of the F_4^3 question: is there a set below 24?) and then
  at T = 24 with the time left (method check: should meet a 24-point set).
OUT/indep-v2.json is written before any assertion.  The commit claims only the F_3^3 method
checks and that every reported set passes its literal line-by-line test."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import indep2  # noqa: E402

OUT = os.environ.get("K45_OUT") or r"E:\MV2-Pursuit\work\20261129T204013Z-mathematics\gate-out\k45"


class TestK45Indep2(unittest.TestCase):
    def test_indep2(self):
        T0 = time.time()
        out = {"label": "indep-v2",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "runs": {}, "errors": {}}
        plan = (("q3_T12", 3, 12, 60), ("q3_T11", 3, 11, 60), ("q4_T23", 4, 23, 380),
                ("q4_T24", 4, 24, None))
        for key, q, T, cap in plan:
            if cap is None:
                cap = min(120.0, max(10.0, 540.0 - (time.time() - T0)))
            try:
                out["runs"][key] = indep2.smallest2(q, T, max_seconds=cap)
            except Exception:
                out["errors"][key] = traceback.format_exc()[-2500:]
            out["seconds_total"] = round(time.time() - T0, 1)
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "indep-v2.json"), "w") as fh:
                json.dump(out, fh, indent=1)
        self.assertEqual(out["errors"], {})
        r12, r11 = out["runs"]["q3_T12"], out["runs"]["q3_T11"]
        self.assertTrue(r12["complete"])
        self.assertEqual(r12["minimum"], 12)
        self.assertTrue(r11["complete"])
        self.assertIsNone(r11["best_found"])
        for key, r in out["runs"].items():
            if r.get("best_found") is not None:
                self.assertEqual(r["literal_size"], r["best_found"], key)
                self.assertTrue(r["literal_ok"], key)


if __name__ == "__main__":
    unittest.main()
