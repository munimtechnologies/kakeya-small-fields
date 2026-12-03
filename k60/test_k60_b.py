# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k60 gate batch yb-v1: cells (6,8) and (7,7) of the 46-point Kakeya question in F_5^3
(27 + 58 orbits).  No controls (they run in ya-v1).

Predictions (2026-12-02, before the run): at least 60 of 85 units finish (70%); all 85 finish
(50%; k58 at 45 points took 37.6 s wall for the same cells, one more point of budget may
double or triple that); counts equal k50-k52's (95%); no 45-point leaf, agreeing with
k58/k59 (93%); no Kakeya hit (85%).  Writes gate-out/k60/yb-v1.json before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known60 as KN  # noqa: E402

PLAN = [(6, 8, None), (7, 7, None)]


class TestK60B(unittest.TestCase):
    def test_batch_b(self):
        rep = KN.run_batch("yb-v1", PLAN, controls=False)
        KN.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
