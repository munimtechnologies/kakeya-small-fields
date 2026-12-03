# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k60 gate batch ya-v1: controls, then the thirteen cheapest cells of the 46-point Kakeya
question in F_5^3 ((3,9) to (5,9), (6,6), (6,7)).  See kak60.py for the reduction.

Predictions (written 2026-12-02 before the first run): controls pass, i.e. the method finds
13-point Kakeya sets in F_3^3 and 7-point ones in F_3^2 and nothing at 12, 6 or 16 in F_5^2,
with every literal cross-check clean (65%); every unit of these cells finishes (80%); the
second-slice counts equal k50-k52's (95%, given the run works); no leaf below 45 points (97%);
no 45-point leaf in these cells, agreeing with k58/k59 (93%); no Kakeya hit of any kind in
these cells (85%).  Writes gate-out/k60/ya-v1.json before asserting; asserts integrity only."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known60 as KN  # noqa: E402

PLAN = [(a, b, None) for a, b in KN.KEPT if a <= 5 or (a, b) in ((6, 6), (6, 7))]


class TestK60A(unittest.TestCase):
    def test_batch_a(self):
        rep = KN.run_batch("ya-v1", PLAN, controls=True)
        KN.assert_integrity(self, rep, controls=True)


if __name__ == "__main__":
    unittest.main()
