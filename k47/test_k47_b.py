# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k47 run ls-b-v1: local search in F_3^6 (m = 5).
Asserts only method facts: no error; the product starts give valid line choices whose union is
no larger than the proved sizes (23 x Dvir(F_3^3) = 92, Dvir 96); each walk ends no larger than its start; the
best set's bookkept size equals its literal point count and it passes the plain line-by-line
check.  Sizes reached are recorded, not asserted.  Writes OUT/ls-b-v1.json before asserting."""
import json
import os
import sys
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import ls  # noqa: E402

OUT = os.environ.get("K47_OUT") or r"E:\MV2-Pursuit\work\20261129T212937Z-mathematics\gate-out\k47"

EXPECT = {"set23_x_dvir2": 92, "dvir": 96}


class TestK47B(unittest.TestCase):
    def test_b(self):
        rep = {"label": "ls-b-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "runs": {}, "errors": {}}
        try:
            rep["runs"]["5"] = ls.run(5, 90.0, 3)
        except Exception:
            rep["errors"]["5"] = traceback.format_exc()[-2500:]
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "ls-b-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        r = rep["runs"]["5"]
        got = {w["start"]: w for w in r["walks"]}
        for name, size in EXPECT.items():
            self.assertTrue(got[name]["start_valid"], name)
            self.assertLessEqual(got[name]["start_size"], size, name)
            self.assertLessEqual(got[name]["best"], size, name)
        self.assertEqual(r["best_size_literal"], r["best"])
        self.assertTrue(r["best_literal_ok"])


if __name__ == "__main__":
    unittest.main()
