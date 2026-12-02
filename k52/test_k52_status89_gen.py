# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Cell (8,9) status over every k52 batch found among h1-h8 (run 20261202T182143Z).

Runs no batch.  locate56.status_all locates the unchanged program, the main program's (8,9)
units (k51 g6-g13) and every valid k52 report among h1-h8 (h1-h6 are required), and
recomputes the cell summary orbit by orbit (locate55.summarize with batch54.compare_main).
It writes OUT/status89-v2.json, OUT/STATUS89-v2.md (locate56.render2) and
OUT/status89-gen-check.json before asserting anything, so a later commit can carry them
after a stored check.

Asserts: the program and all of h1-h6 were found, one indep52 sha256 behind every report,
the main program's 116 orbits loaded, zero orbit mismatches, zero unmatched orbits, no
row-check failures and no disagreeing duplicates, orbits done + remaining = 116 with one
distinct orbit key per finished orbit, and equal cell totals when all 116 are finished.
It does not assert that the cell is complete."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import locate56 as M  # noqa: E402

OUT = os.environ.get("K52_OUT") or M.GATE_OUT


class TestK52Status89Gen(unittest.TestCase):
    def test_status89_gen(self):
        s, loc = M.status_all()
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "status89-gen-check.json"), "w") as fh:
            json.dump({"locator": loc, "summary_made": s is not None}, fh, indent=1)
        if s is not None:
            with open(os.path.join(OUT, "status89-v2.json"), "w") as fh:
                json.dump(s, fh, indent=1)
            with open(os.path.join(OUT, "STATUS89-v2.md"), "w", newline="\n") as fh:
                fh.write(M.render2(s))

        self.assertTrue(loc["required_ok"], loc["missing"])
        self.assertTrue(loc["have_all_earlier"], loc["reports_found"])
        self.assertEqual(len(loc["indep52_sha256_recorded"]), 1)
        self.assertIsNotNone(s)
        self.assertEqual(s["main_orbits_loaded"], 116)
        self.assertEqual(s["mismatches"], 0)
        self.assertEqual(s["unmatched"], 0)
        self.assertEqual(s["row_checks_failed"], 0)
        self.assertEqual(s["duplicate_disagreements"], [])
        self.assertEqual(s["orbits_done"] + len(s["remaining"]), 116)
        self.assertEqual(s["distinct_orbit_keys"], s["orbits_done"])
        if s["complete"]:
            self.assertTrue(s["totals_equal"], (s["indep_sum_over_done"],
                                                s["main_cell_total"]))
            self.assertEqual(s["distinct_orbit_keys"], 116)


if __name__ == "__main__":
    unittest.main()
