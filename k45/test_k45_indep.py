# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k45 run indep-v1: the independent check (indep.py, no shared code with exact.py) of the
smallest almost Kakeya sets in F_3^3 (T = 12) and F_4^3 (T = 24).
Output OUT/indep-v1.json is written before any assertion; the commit claims only that every
set this check reports passes its own literal line-by-line test."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import indep  # noqa: E402

OUT = os.environ.get("K45_OUT") or r"E:\MV2-Pursuit\work\20261129T193319Z-mathematics\gate-out\k45"


class TestK45Indep(unittest.TestCase):
    def test_indep(self):
        T0 = time.time()
        out = {"label": "indep-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "runs": {}, "errors": {}}
        for q, T, cap in ((3, 12, 60), (4, 24, 330)):
            key = "q%d_m2" % q
            try:
                out["runs"][key] = indep.smallest(q, T, max_seconds=cap)
            except Exception:
                out["errors"][key] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "indep-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        self.assertEqual(out["errors"], {})
        for key, r in out["runs"].items():
            if r["best_found"] is not None:
                self.assertEqual(r["literal_size"], r["best_found"], key)
                self.assertTrue(r["literal_ok"], key)


if __name__ == "__main__":
    unittest.main()
