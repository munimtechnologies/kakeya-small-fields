# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k60 gate batch yd-v1: cell (7,8), orbit representatives 29-57, of the 46-point Kakeya
question in F_5^3.  No controls.

Predictions (2026-12-02, before the run): at least 20 of 29 units finish (65%); all 29 finish
(45%); counts equal k50-k52's for every finished orbit (95%); no 45-point leaf (93%); no
Kakeya hit (85%).  Writes gate-out/k60/yd-v1.json before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known60 as KN  # noqa: E402

PLAN = [(7, 8, list(range(29, 58)))]


class TestK60D(unittest.TestCase):
    def test_batch_d(self):
        rep = KN.run_batch("yd-v1", PLAN, controls=False)
        KN.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
