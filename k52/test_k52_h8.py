# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 gate batch h8-v1 (independent program, par53 via batch54, six worker processes).

Run 20261202T182143Z.  The companion of h7-v1: of the (8,9) orbits that no batch among
h1-h6 finished, h7 runs every other one starting with the first and h8 runs the rest (the
split is computed from h1-h6 only, so it is the same whichever runs first), in a 505 s
unit window (hard stop 520 s, both shortened by any setup time over 5 s).  Units not
finished in the window are reported as partial or not run, never counted.  Every finished
unit is compared orbit by orbit with the main program.  If nothing is left, the report says
so and the test fails, so nothing is committed.

Asserts what test_k52_h5.py asserts (locate55.check_batch); writes OUT/h8-v1.json first."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import locate56 as M  # noqa: E402

OUT = os.environ.get("K52_OUT") or M.GATE_OUT
LABEL = "h8-v1"
PART = 1


class TestK52H8(unittest.TestCase):
    def test_h8(self):
        rep = M.run_part7(LABEL, PART)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        M.L.check_batch(self, rep)


if __name__ == "__main__":
    unittest.main()
