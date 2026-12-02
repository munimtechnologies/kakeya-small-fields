# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 gate batch h6-v1 (independent program, par53 via batch54, six worker processes).

Run 20261202T140843Z.  The companion of h5-v1: of the (8,9) orbits that no batch among
h1-h4 finished, h5 runs every other one starting with the first and h6 runs the rest, in
a 505 s unit window (hard stop 520 s, both shortened by any setup time over 5 s).  Units
not finished in the window are reported as partial or not run, never counted.  Every
finished unit is compared orbit by orbit with the main program's stored units.

After its own batch this test reads h5-v1.json (same run, if it exists and has no errors)
and summarizes cell (8,9) over h1-h6: orbits finished, orbits left, the independent sum
against the main program's cell total, mismatches and sets found.  The summary
(OUT/status89-v1.json) and its Markdown page (OUT/STATUS89.md, locate55.render) are
written before anything is asserted; test_k52_status89.py recomputes both before they are
committed.

Predictions (written before the run): h6 finishes every orbit of its plan (70%); h5 and h6
together leave no (8,9) orbit unfinished (60%); if the cell is complete, the independent
sum equals the main total 62589159 / 6954351 (97%); nothing found (97%).

Asserts what test_k52_h5.py asserts, for h6; writes OUT/h6-v1.json first."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import locate55 as L  # noqa: E402

OUT = os.environ.get("K52_OUT") or L.GATE_OUT
LABEL = "h6-v1"
PART = 1


class TestK52H6(unittest.TestCase):
    def test_h6(self):
        rep, summary = L.run_part(LABEL, PART, OUT, extra_labels=("h5-v1",))
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        if summary is not None:
            with open(os.path.join(OUT, "status89-v1.json"), "w") as fh:
                json.dump(summary, fh, indent=1)
            with open(os.path.join(OUT, "STATUS89.md"), "w", newline="\n") as fh:
                fh.write(L.render(summary))
        L.check_batch(self, rep)


if __name__ == "__main__":
    unittest.main()
