# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38: re-check the committed results of run ils-v2 (results/ils-v2.json) with verify3.py.

Every best set for q = 3, 4, 5, 7, 8 must be a Kakeya set of the stated size; nothing may be
below Dvir's bound C(q + 2, 3) or below the exact values K(3, 3) = 13 and K(3, 4) = 28; at q = 8
three of the five searches from random starts reached 174 points and none went lower; at
q = 16 the search from the Kopparty-Saraf-Sudan set kept 1216 points, and the two searches from
random starts stayed far above it. The verify3 summary of the 174-point set of ils-v1
(results/verify3-174.json) must say Kakeya, 174 points, no removable point."""
import json
import os
import sys
import unittest
from math import comb

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import verify3  # noqa: E402

RES = os.path.join(_HERE, "results")


def load(name):
    with open(os.path.join(RES, name)) as fh:
        return json.load(fh)


class TestK38ILS2Results(unittest.TestCase):
    def test_runs(self):
        d = load("ils-v2.json")
        self.assertEqual(d["label"], "ils-v2")
        n174 = 0
        for name, r in d["runs"].items():
            q = r["q"]
            self.assertGreaterEqual(r["best_size"], comb(q + 2, 3), name)
            self.assertTrue(r["kakeya_verify3"], name)
            if q <= 8:
                pts = [tuple(p) for p in r["best_points"]]
                self.assertEqual(len(set(pts)), r["best_size"], name)
                self.assertTrue(verify3.is_kakeya(verify3.GF(q), pts), name)
            if q == 3:
                self.assertGreaterEqual(r["best_size"], 13)
            if q == 4:
                self.assertGreaterEqual(r["best_size"], 28)
            if q == 8:
                self.assertGreaterEqual(r["best_size"], 174, name)
                n174 += r["best_size"] == 174
        self.assertEqual(n174, 3)
        self.assertEqual(d["best"]["8"]["size"], 174)
        self.assertEqual(d["best"]["5"]["size"], 53)
        self.assertEqual(d["best"]["7"]["size"], 131)
        self.assertEqual(d["runs"]["q16_kss_ils"]["best_size"], 1216)
        self.assertGreater(d["runs"]["q16_ils"]["best_size"], 1216)
        self.assertGreater(d["runs"]["q16_anneal"]["best_size"], 1216)

    def test_verify3_summary(self):
        s = load("verify3-174.json")
        r = s["report"]
        self.assertTrue(r["kakeya"])
        self.assertEqual(r["n_points"], 174)
        self.assertEqual(r["removable_points"], 0)
        self.assertEqual(r["lines_per_direction"], {"1": 71, "4": 1, "5": 1})


if __name__ == "__main__":
    unittest.main()
