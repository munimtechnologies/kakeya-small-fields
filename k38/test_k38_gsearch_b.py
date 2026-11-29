# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38 run gsearch-b: symmetric local search (gsearch.py) over F_q^3 for q = 13 and q = 16.

At q = 16 the unrestricted search of run ils-v2 stayed far above the Kopparty-Saraf-Sudan set
(1730 against 1216 points). Here the search is restricted to sets invariant under groups of
affine maps (KSS scalings, Frobenius, shears, coordinate swaps, diagonal tori), which shrinks
the search from 273 free line choices to a few dozen. Does any symmetric set beat 1216? At
q = 13 the reference is AlphaEvolve's 697 (arXiv:2511.02864). Controls: KSS symmetries from the
KSS start must rebuild the 1216-point set; Dvir's bound must hold; the best set of each field
is re-checked by verify3.py. About 7 minutes. Results: OUT/gsearch-b.json."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import gsearch_run  # noqa: E402

OUT = os.environ.get("K38_OUT") or r"E:\MV2-Pursuit\work\20261129T013401Z-mathematics\gate-out\k38"
PLAN = [
    {"q": 13, "budget": 85.0, "per_group": 2.5, "seed": 131, "trivial_runs": 1,
     "trivial_seconds": 20.0},
    {"q": 16, "budget": 290.0, "per_group": 2.5, "seed": 161},
]


class TestK38GSearchB(unittest.TestCase):
    def test_gsearch_b(self):
        out = gsearch_run.run_plan(PLAN, "gsearch-b", OUT)
        gsearch_run.check(self, out)
        for q in ("13", "16"):
            self.assertIn(q, out["fields"])
        self.assertLessEqual(out["fields"]["16"]["best_low"], 1216)


if __name__ == "__main__":
    unittest.main()
