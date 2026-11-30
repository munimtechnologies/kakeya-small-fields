# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k48 run lsq-b-v1: local search for almost Kakeya sets in F_7^3 (Dvir: 112 points), with the
plane F_7^2 as a control (proved minimum q (q + 1) / 2 = 28).
Asserts only method facts (see test_k48_a.py).  Sizes reached in F_7^3 are recorded, not
asserted.  Writes OUT/lsq-b-v1.json before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import common48  # noqa: E402
import lsq  # noqa: E402

OUT = os.environ.get("K48_OUT") or r"E:\MV2-Pursuit\work\20261130T004335Z-mathematics\gate-out\k48"


class TestK48B(unittest.TestCase):
    def test_b(self):
        rep = common48.run_cases("lsq-b-v1", [(7, 1, 5.0, 1), (7, 2, 85.0, 4)], OUT, lsq)
        self.assertEqual(rep["errors"], {})
        common48.check_case(self, rep["runs"]["q7_m1"], proved_floor=28)
        common48.check_case(self, rep["runs"]["q7_m2"])


if __name__ == "__main__":
    unittest.main()
