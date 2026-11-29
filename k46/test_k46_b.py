# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k46 run tri-b-v1: part 2 of the F_3^4 search (T = 23, smallest slice of size 6).
OUT/tri-b-v1.json is written before any assertion.  The commit claims only that the run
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


class TestK46B(unittest.TestCase):
    def test_b(self):
        T0 = time.time()
        out = {"label": "tri-b-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "main": None, "errors": {}}
        try:
            out["main"] = tri.search(3, 23, a_values={6}, max_seconds=540.0)
        except Exception:
            out["errors"]["main"] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "tri-b-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        self.assertEqual(out["errors"], {})
        r = out["main"]
        if r.get("best_found") is not None:
            self.assertEqual(r["literal_size"], r["best_found"])
            self.assertTrue(r["literal_ok"])


if __name__ == "__main__":
    unittest.main()
