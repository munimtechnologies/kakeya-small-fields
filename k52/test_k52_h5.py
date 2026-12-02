# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 gate batch h5-v1 (independent program, par53 via batch54, six worker processes).

Run 20261202T140843Z.  After h1-h4 the independent program indep52.py (unchanged) has
finished part of cell (8,9) of the F_5^3 search with target 44 (all of it equal to the main
program so far).  This test locates the unchanged program, the main program's (8,9) units
(k51 g6-g13) and the h1-h4 reports (locate55.build_tree), lists the (8,9) orbits that no
batch has finished, and runs every other one of them starting with the first (h6-v1 runs
the rest) in a 505 s unit window (hard stop 520 s, both shortened by any setup time over
5 s).  Units not finished in the window are reported as partial or not run, never counted.
Every finished unit is compared orbit by orbit with the main program's stored units.

Predictions (written before the run): h5 finishes every orbit of its plan (70%); no orbit
mismatches (97%); nothing found (97%).

Asserts that the program and main results were found and indep52.py is the program that
produced h1-h4, method facts, that every finished unit matches a main-program orbit with
identical counts, and that any set found is a real almost Kakeya set (line-checked);
writes OUT/h5-v1.json first."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import locate55 as L  # noqa: E402

OUT = os.environ.get("K52_OUT") or L.GATE_OUT
LABEL = "h5-v1"
PART = 0


class TestK52H5(unittest.TestCase):
    def test_h5(self):
        rep, _ = L.run_part(LABEL, PART, OUT)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        L.check_batch(self, rep)


if __name__ == "__main__":
    unittest.main()
