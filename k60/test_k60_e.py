# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k60 gate batch ye-v1: cell (6,9), all 27 orbit representatives, of the 46-point Kakeya
question in F_5^3.  This cell was dropped at 45 points and is new here; it holds the
Case B profile (6,9,9,9,12) (a 45-point almost Kakeya set plus one point in the 12-slice).
No controls.

Predictions (2026-12-02, before the run): at least 18 of 27 units finish (60%); all 27 finish
(40%; 625,570 translation classes of second slices, budget 31 with every later slice >= 9);
counts equal k50-k52's for every finished orbit (95%); 45-point leaves DO exist here (80%:
the almost Kakeya sets of this cell); some of them have profile (6,9,9,9,12) (55%); no Kakeya
hit of any kind (80%).  Writes gate-out/k60/ye-v1.json before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known60 as KN  # noqa: E402

PLAN = [(6, 9, None)]


class TestK60E(unittest.TestCase):
    def test_batch_e(self):
        rep = KN.run_batch("ye-v1", PLAN, controls=False)
        KN.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
