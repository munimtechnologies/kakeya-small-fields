# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k60 gate batch yn-v1: cell (8,8), orbits 87-115 of 116, of the 46-point Kakeya question in
F_5^3.  No controls (they ran in ya-v1).  Batch limits 500/515 s passed to the committed
kak60.gate_run, as in ym-v1.

Predictions (2026-12-03, before the run): at least 24 of the 29 units finish (70%); no leaf at
all (92%); the publish pass may hit its 20-minute limit during this entry (50%), in which case
the report is still written and gets committed by a stored check next run.
Writes gate-out/k60/yn-v1.json in run 20261203T050529Z's folder before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
os.environ["K60_OUT"] = os.path.join(r"E:\MV2-Pursuit\work", "20261203T050529Z-mathematics",
                                     "gate-out", "k60")

import known60 as KN  # noqa: E402

PLAN = [(8, 8, list(range(87, 116)))]
_ORIG = KN.K.gate_run


def _gate_run_longer(label, plan, controls=True):
    return _ORIG(label, plan, controls=controls, unit_seconds=500.0, stop_seconds=515.0)


class TestK60N(unittest.TestCase):
    def test_batch_n(self):
        KN.K.gate_run = _gate_run_longer
        try:
            rep = KN.run_batch("yn-v1", PLAN, controls=False)
        finally:
            KN.K.gate_run = _ORIG
        KN.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
