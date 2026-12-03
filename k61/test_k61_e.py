# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k61 gate batch ze-v1: cell (8,8), orbits 0-57 of 116, searched with the main program
k50/exact50.py at 46 points (budget 46 - 8 - 8 = 30 for the remaining three slices).

This is the second program's last open cell.  kak60 has finished all 116 orbits of (8,8)
(ym-v1, yn-v1): it found 16 almost Kakeya sets with exactly 46 points, all in one orbit
(its orbit 89, invariants (184208, 23026)), none with slice square sum >= 447 and none
Kakeya.  So x61 is expected to report found > 0 in exactly one orbit of this cell, the one
with the same invariants, and 0 everywhere else.  Whatever it finds is recorded, never
asserted; only the integrity checks of run61.assert_integrity are asserted.

The batch limits are raised from 420/450 s to 500/515 s (under the gate's 600 s per entry)
by wrapping the committed x61.gate_run; nothing in x61 or run61 changes.

Predictions (2026-12-03, before the run): all 58 units finish inside the limit (65%);
per-orbit signatures are a subset of kak60's (95%); found > 0 in at most one orbit (90%).
Writes gate-out/k61/ze-v1.json in run 20261203T103730Z's folder before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
os.environ["K61_OUT"] = os.path.join(r"E:\MV2-Pursuit\work", "20261203T103730Z-mathematics",
                                     "gate-out", "k61")

import run61 as R  # noqa: E402

PLAN = [(8, 8, list(range(58)))]
_ORIG = R.X.gate_run


def _gate_run_longer(label, plan, controls=True, k60_reports=(), **kw):
    kw.setdefault("unit_seconds", 500.0)
    kw.setdefault("stop_seconds", 515.0)
    return _ORIG(label, plan, controls=controls, k60_reports=k60_reports, **kw)


class TestK61E(unittest.TestCase):
    def test_batch_e(self):
        R.X.gate_run = _gate_run_longer
        try:
            rep = R.run_batch("ze-v1", PLAN, controls=False)
        finally:
            R.X.gate_run = _ORIG
        R.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
