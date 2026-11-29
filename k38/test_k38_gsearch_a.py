# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38 run gsearch-a: symmetric local search (gsearch.py) over F_q^3 for q = 3, 4, 5, 7, 8, 11.

Question: do Kakeya sets that are invariant under a group of affine maps beat the best sizes
known (q = 5: 53 and q = 13: 697 from AlphaEvolve, arXiv:2511.02864; q = 7: 129 and q = 11: 439
from the Station, arXiv:2608.23691; q = 8: our 174)? Controls: at q = 3 and q = 4 the exact
values 13 and 28 must be reached and never undercut, by any group; Dvir's bound must hold; for
even q the KSS start under KSS symmetries must rebuild the KSS set exactly. The best set of each
field is re-checked by verify3.py. About 6 minutes. Results: OUT/gsearch-a.json."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import gsearch_run  # noqa: E402

OUT = os.environ.get("K38_OUT") or r"E:\MV2-Pursuit\work\20261129T013401Z-mathematics\gate-out\k38"
PLAN = [
    {"q": 3, "budget": 4.0, "per_group": 0.4, "seed": 31, "trivial_runs": 1, "trivial_seconds": 2.0},
    {"q": 4, "budget": 7.0, "per_group": 0.5, "seed": 41, "trivial_runs": 1, "trivial_seconds": 3.0},
    {"q": 5, "budget": 22.0, "per_group": 1.0, "seed": 51, "trivial_runs": 1, "trivial_seconds": 6.0},
    {"q": 7, "budget": 105.0, "per_group": 1.5, "seed": 71, "trivial_runs": 2, "trivial_seconds": 15.0},
    {"q": 8, "budget": 115.0, "per_group": 1.5, "seed": 81},
    {"q": 11, "budget": 100.0, "per_group": 2.0, "seed": 111, "trivial_runs": 2,
     "trivial_seconds": 15.0},
]


class TestK38GSearchA(unittest.TestCase):
    def test_gsearch_a(self):
        out = gsearch_run.run_plan(PLAN, "gsearch-a", OUT)
        gsearch_run.check(self, out)
        for q in ("3", "4", "5", "7", "8", "11"):
            self.assertIn(q, out["fields"])


if __name__ == "__main__":
    unittest.main()
