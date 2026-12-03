# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k62 gate batch ea-v1: every completion of orbit 89 of cell (8,8) at 46 points, with the
main program's primitives (k50/exact50.py), split into 4 parts, plus the controls described
in enum62.py.  See enum62.py for why this is the last piece the second program needs.

Predictions (2026-12-03, before the run; graded next run):
- all four parts and both controls finish inside the limits (80%);
- exactly one translation class has leaves (as x61 found), every leaf has 46 points (90%);
- no leaf is Kakeya and none has slice square sum >= 447 (93%);
- the number of distinct leaves equals kak60's 16 for this orbit (55%).
Writes gate-out/k62/ea-v1.json in run 20261203T193147Z's folder BEFORE asserting.  Asserts
integrity only (no errors, controls pass, counts match); whether a leaf is Kakeya is recorded,
never asserted."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261203T193147Z-mathematics", "gate-out", "k62")

import enum62 as G  # noqa: E402


class TestK62A(unittest.TestCase):
    def test_orbit89_all_completions(self):
        rep = G.gate_run("ea-v1", parts=4, unit_seconds=420.0, stop_seconds=450.0,
                         control_seconds=400.0)
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "ea-v1.json"), "w") as fh:
                json.dump(rep, fh, indent=1)
        except Exception:
            pass
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertTrue(rep["A_matches"], rep.get("A"))
        self.assertEqual(rep["orbit_reps"], 116)
        self.assertTrue(rep["controls_ok"], rep.get("controls"))
        s = rep["summary"]
        self.assertTrue(s["complete"], rep.get("parts"))
        self.assertTrue(s["counts_ok"], s)
        self.assertFalse(s["overflow"])
        self.assertTrue(s["almost_ok"])


if __name__ == "__main__":
    unittest.main()
