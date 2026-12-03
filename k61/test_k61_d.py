# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k61 gate batch zd-v1: cell (6,9), all 27 orbits, searched with the main program
k50/exact50.py at 46 points (budget 46 - 6 - 9 = 31 for the remaining three slices).
No controls (they ran and passed in za-v1).

Predictions (2026-12-03, before the run): all 27 units finish inside the 450 s batch limit
(80%); per-orbit signatures equal kak60's (95%); nothing found (95%).
Writes gate-out/k61/zd-v1.json in run 20261203T050529Z's folder before asserting; asserts
integrity only, never the mathematical outcome."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
os.environ["K61_OUT"] = os.path.join(r"E:\MV2-Pursuit\work", "20261203T050529Z-mathematics",
                                     "gate-out", "k61")

import run61 as R  # noqa: E402

PLAN = [(6, 9, None)]


class TestK61D(unittest.TestCase):
    def test_batch_d(self):
        rep = R.run_batch("zd-v1", PLAN, controls=False)
        R.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
