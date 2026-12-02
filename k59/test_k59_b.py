# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k59 gate batch xb-v1: cells (6,8) and (7,7), searched with the main program
k50/exact50.py at 45 points.

Predictions (written 2026-12-02 before the first run): every unit finishes (85%); counts equal
k50-k52 and per-orbit signatures equal k58's (95%); nothing found (95%).
Writes gate-out/k59/xb-v1.json before asserting; asserts integrity only."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import run59 as R  # noqa: E402

PLAN = [(6, 8, None), (7, 7, None)]


class TestK59B(unittest.TestCase):
    def test_batch_b(self):
        rep = R.run_batch("xb-v1", PLAN, controls=False)
        R.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
