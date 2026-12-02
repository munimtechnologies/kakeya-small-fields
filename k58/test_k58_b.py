# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k58 gate batch kb-v1: cells (6,8) and (7,7) of the 45-point Kakeya question in F_5^3.
See kak58.py for the reduction.

Predictions (written 2026-12-02 before the first run): at least 60 of the 85 units finish
(60%); all 85 (35%); counts of finished cells equal k52's (95%, given the run works).
Writes gate-out/k58/kb-v1.json before asserting.  Asserts integrity only, not the answer."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known58 as KN  # noqa: E402

PLAN = [(6, 8, None), (7, 7, None)]


class TestK58B(unittest.TestCase):
    def test_batch_b(self):
        rep = KN.run_batch("kb-v1", PLAN, controls=False)
        KN.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
