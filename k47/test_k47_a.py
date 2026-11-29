# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k47 run ls-a-v1: local search in F_3^4 (m = 3) and F_3^5 (m = 4).
Asserts only method facts: no error; the product starts give valid line choices whose union is
no larger than the proved sizes (F_3^4: 23 and Dvir 24; F_3^5: 23 x Dvir = 46 and Dvir 48); each walk ends no
larger than its start; the best set's size by bookkeeping equals its literal point count and
it passes the plain line-by-line check.  Sizes reached are recorded, not asserted.
Writes OUT/ls-a-v1.json before asserting."""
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

EXPECT = {3: {"set23": 23, "dvir": 24}, 4: {"set23_x_dvir1": 46, "dvir": 48}}


class TestK47A(unittest.TestCase):
    def test_a(self):
        rep = {"label": "ls-a-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "runs": {}, "errors": {}}
        for m, secs, nr in ((3, 15.0, 4), (4, 40.0, 4)):
            try:
                rep["runs"][str(m)] = ls.run(m, secs, nr)
            except Exception:
                rep["errors"][str(m)] = traceback.format_exc()[-2500:]
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "ls-a-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        for m, exp in EXPECT.items():
            r = rep["runs"][str(m)]
            got = {w["start"]: w for w in r["walks"]}
            for name, size in exp.items():
                self.assertTrue(got[name]["start_valid"], name)
                self.assertLessEqual(got[name]["start_size"], size, name)
                self.assertLessEqual(got[name]["best"], size, name)
            self.assertEqual(r["best_size_literal"], r["best"])
            self.assertTrue(r["best_literal_ok"])


if __name__ == "__main__":
    unittest.main()
