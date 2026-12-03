# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k61 gate batch za-v1: controls plus the 15 kept cells (3,9) to (6,8) and (7,7), searched
with the main program k50/exact50.py at 46 points (budget 46 - a - b).

Predictions (written 2026-12-03 before the first run): controls_ok true (65%; first run of
x61's sweeps); all units finish (80%); per-orbit signatures equal kak60's in every cell (95%);
nothing found (90%; kak60 found no leaf in any of these cells).
Writes gate-out/k61/za-v1.json before asserting; asserts integrity only."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import run61 as R  # noqa: E402

PLAN = [(a, b, None) for a, b in ((3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5),
                                  (5, 6), (5, 7), (5, 8), (5, 9), (6, 6), (6, 7), (6, 8),
                                  (7, 7))]


class TestK61A(unittest.TestCase):
    def test_batch_a(self):
        rep = R.run_batch("za-v1", PLAN, controls=True)
        R.assert_integrity(self, rep, controls=True)


if __name__ == "__main__":
    unittest.main()
