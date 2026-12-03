# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k60 gate batch yc-v1: cell (7,8), orbit representatives 0-28, of the 46-point Kakeya
question in F_5^3.  No controls.

Predictions (2026-12-02, before the run): at least 20 of 29 units finish (65%); all 29 finish
(45%; k58 at 45 points needed 700 CPU-seconds for all 58 orbits); counts equal k50-k52's for
every finished orbit (95%); no 45-point leaf (93%); no Kakeya hit (85%).
Writes gate-out/k60/yc-v1.json before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known60 as KN  # noqa: E402

PLAN = [(7, 8, list(range(0, 29)))]


class TestK60C(unittest.TestCase):
    def test_batch_c(self):
        rep = KN.run_batch("yc-v1", PLAN, controls=False)
        KN.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
