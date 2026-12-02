# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k58 gate batch kc-v1: cell (7,8) of the 45-point Kakeya question in F_5^3, the heaviest
surviving cell (only the profile 7, 8, 8, 8, 14 can reach the threshold 429 there).
See kak58.py for the reduction.

Predictions (written 2026-12-02 before the first run): at least 30 of the 58 units finish
(50%); all 58 (25%).  Writes gate-out/k58/kc-v1.json before asserting.  Asserts integrity
only, not the answer."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known58 as KN  # noqa: E402

PLAN = [(7, 8, None)]


class TestK58C(unittest.TestCase):
    def test_batch_c(self):
        rep = KN.run_batch("kc-v1", PLAN, controls=False)
        KN.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
