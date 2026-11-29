# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k46 run tri-c-v1: part 3 of the F_3^4 search (T = 23, smallest slice of size 7; sizes 8
and up cannot reach 23 points since all three slices would have at least 8).
OUT/tri-c-v1.json is written before any assertion.  The commit claims only that the run
raised no error and that every reported set passes the literal line-by-line check."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import tri  # noqa: E402

OUT = os.environ.get("K46_OUT") or r"E:\MV2-Pursuit\work\20261129T204013Z-mathematics\gate-out\k46"


class TestK46C(unittest.TestCase):
    def test_c(self):
        T0 = time.time()
        out = {"label": "tri-c-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "main": None, "errors": {}}
        try:
            out["main"] = tri.search(3, 23, a_values={7}, max_seconds=540.0)
        except Exception:
            out["errors"]["main"] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "tri-c-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        self.assertEqual(out["errors"], {})
        r = out["main"]
        if r.get("best_found") is not None:
            self.assertEqual(r["literal_size"], r["best_found"])
            self.assertTrue(r["literal_ok"])


if __name__ == "__main__":
    unittest.main()
