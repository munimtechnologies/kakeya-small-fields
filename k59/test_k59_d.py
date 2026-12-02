# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k59 gate batch xd-v1: cell (7,8), orbit representatives 29-57 (exact50's order), searched
with the main program k50/exact50.py at 45 points.

Predictions (written 2026-12-02 before the first run): all 29 units finish (75%); their
per-orbit signatures are a sub-multiset of k58's (95%); nothing found (95%).
Writes gate-out/k59/xd-v1.json before asserting; asserts integrity only."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import run59 as R  # noqa: E402

PLAN = [(7, 8, list(range(29, 58)))]


class TestK59D(unittest.TestCase):
    def test_batch_d(self):
        rep = R.run_batch("xd-v1", PLAN, controls=False)
        R.assert_integrity(self, rep, controls=False)


if __name__ == "__main__":
    unittest.main()
