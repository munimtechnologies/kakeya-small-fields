# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k58 gate batch ka-v1: controls, then the thirteen cheapest cells of the 45-point Kakeya
question in F_5^3 ((3,9) to (5,9), (6,6), (6,7)).  See kak58.py for the reduction.

Predictions (written 2026-12-02 before the first run): controls pass (75%); every unit of
these cells finishes (80%); the second-slice counts equal k50-k52's (95%, given the run
works at all); no leaf below 45 points (97%); no Kakeya leaf in these cells (80%).
Writes gate-out/k58/ka-v1.json before asserting.  Asserts integrity only, not the answer."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known58 as KN  # noqa: E402

PLAN = [(a, b, None) for a, b in KN.KEPT if a <= 5 or (a, b) in ((6, 6), (6, 7))]


class TestK58A(unittest.TestCase):
    def test_batch_a(self):
        rep = KN.run_batch("ka-v1", PLAN, controls=True)
        KN.assert_integrity(self, rep, controls=True)


if __name__ == "__main__":
    unittest.main()
