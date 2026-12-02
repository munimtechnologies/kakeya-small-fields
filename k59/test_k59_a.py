# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k59 gate batch xa-v1: controls, then the thirteen cheapest kept cells ((3,9) to (5,9),
(6,6), (6,7)), searched with the main program k50/exact50.py at 45 points.

Predictions (written 2026-12-02 before the first run): controls pass (85%); every unit
finishes (90%); counts equal k50-k52 and the per-orbit signatures equal k58's (95%, given the
run works); nothing with at most 45 points is found in these cells (95%); wall time under
150 s (60%).  Writes gate-out/k59/xa-v1.json before asserting; asserts integrity only."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import run59 as R  # noqa: E402
import x59 as X  # noqa: E402

PLAN = [(a, b, None) for a, b in X.KEPT if a <= 5 or (a, b) in ((6, 6), (6, 7))]


class TestK59A(unittest.TestCase):
    def test_batch_a(self):
        rep = R.run_batch("xa-v1", PLAN, controls=True)
        R.assert_integrity(self, rep, controls=True)


if __name__ == "__main__":
    unittest.main()
