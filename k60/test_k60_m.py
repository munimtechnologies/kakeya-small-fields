# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k60 gate batch ym-v1: cell (8,8), orbit 26 (timed out in yf-v1, where it started late) first,
then orbits 58-86 of 116, of the 46-point Kakeya question in F_5^3.  No controls (they ran in
ya-v1).  yj-v1 was filed for these orbits on 2026-12-03 but never ran: the publishing process
stopped after the second entry of that pass.

The batch limits are raised from 420/450 s to 500/515 s (still under the gate's 600 s per
entry) by passing unit_seconds/stop_seconds to the committed kak60.gate_run; nothing else in
kak60 or known60 changes.

Predictions (2026-12-03, before the run): orbit 26 finishes (85%); at least 25 of the 30 units
finish (75%); no leaf at all, as in every unit so far (92%).
Writes gate-out/k60/ym-v1.json in run 20261203T050529Z's folder before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
os.environ["K60_OUT"] = os.path.join(r"E:\MV2-Pursuit\work", "20261203T050529Z-mathematics",
                                     "gate-out", "k60")

import known60 as KN  # noqa: E402

PLAN = [(8, 8, [26] + list(range(58, 87)))]
_ORIG = KN.K.gate_run


def _gate_run_longer(label, plan, controls=True):
    return _ORIG(label, plan, controls=controls, unit_seconds=500.0, stop_seconds=515.0)


class TestK60M(unittest.TestCase):
    def test_batch_m(self):
        KN.K.gate_run = _gate_run_longer
        try:
            rep = KN.run_batch("ym-v1", PLAN, controls=False)
        finally:
            KN.K.gate_run = _ORIG
        KN.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
