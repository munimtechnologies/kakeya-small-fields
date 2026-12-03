# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k60 gate batch yf-v1: cell (8,8), orbit representatives 0-28 of 116, of the 46-point
Kakeya question in F_5^3.  This cell was dropped at 45 points and is new here; it holds the
Case B profile (8,8,8,8,13).  No controls.

Predictions (2026-12-02, before the run): at least 15 of 29 units finish (55%); all 29 finish
(35%; 2,742,430 translation classes over the whole cell, budget 30 with every later slice
>= 8, the costliest cell of this search); counts equal k50-k52's for every finished orbit
(95%); 45-point leaves exist (80%); no Kakeya hit (80%).
Writes gate-out/k60/yf-v1.json before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known60 as KN  # noqa: E402

PLAN = [(8, 8, list(range(0, 29)))]


class TestK60F(unittest.TestCase):
    def test_batch_f(self):
        rep = KN.run_batch("yf-v1", PLAN, controls=False)
        KN.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
