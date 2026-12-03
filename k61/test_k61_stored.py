# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored re-check of k61 batch za-v1 (second program for the 46-point Kakeya question in
F_5^3), made on the publish gate on 2026-12-03 by test_k61_a.py with the committed k61/x61.py.

The batch passed its gate test and test_k61_a.py was committed (b803946), but the report itself
was written outside the repo; it is committed here as k61/results/za-v1.json with this check.

Re-checks, independently of the flags inside the report:
- it was made by the committed x61.py, x59.py and exact50.py (sha256, any line ending);
- no errors, nothing partial or not run; controls passed (x59 controls, the 46-point cells and
  threshold 447 by brute force, the F_3^3 / F_5^2 sweeps, the Dvir budget control);
- the 15 cells it planned are complete: every orbit of first slices was run once, and the
  summed (b_sets, canonical) counts equal the k50-k52 counts;
- per cell, the multiset of per-orbit (b_sets, canonical) pairs equals the one in the stored
  k60 reports (ya-v1 .. yg-v1), recomputed here from the unit lists;
- nothing with at most 46 points was found in any unit (recorded, and asserted here because
  this is a stored check of what the report says, not a search)."""
import hashlib
import json
import os
import sys
import unittest
from collections import Counter

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_HERE)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

KNOWN = {
    (3, 9): (0, 0), (3, 10): (1256, 132),
    (4, 7): (7, 1), (4, 8): (288, 36), (4, 9): (10827, 1203), (4, 10): (157890, 15817),
    (5, 5): (631, 135), (5, 6): (7650, 1275), (5, 7): (47404, 6772),
    (5, 8): (226888, 28361), (5, 9): (980019, 108891),
    (6, 6): (11856, 1976), (6, 7): (150010, 21430), (6, 8): (1212192, 151524),
    (6, 9): (5630130, 625570),
    (7, 7): (1096207, 156601), (7, 8): (6476288, 809536),
    (8, 8): (21939440, 2742430),
}
REPS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}
ZA_CELLS = [(3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7), (5, 8),
            (5, 9), (6, 6), (6, 7), (6, 8), (7, 7)]
K60_LABELS = ("ya-v1", "yb-v1", "yc-v1", "yd-v1", "ye-v1", "yf-v1", "yg-v1")


def sha_variants(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(raw).hexdigest(), hashlib.sha256(lf).hexdigest(),
            hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()}


def load(path):
    with open(path) as fh:
        return json.load(fh)


class TestK61Stored(unittest.TestCase):
    def setUp(self):
        self.za = load(os.path.join(_HERE, "results", "za-v1.json"))

    def test_provenance_and_controls(self):
        r = self.za
        self.assertEqual(r["label"], "za-v1")
        self.assertEqual(r["runner"], "k61/x61")
        self.assertEqual((r["q"], r["m"], r["T"]), (5, 2, 46))
        self.assertIn(r["x61_sha256"], sha_variants(os.path.join(_HERE, "x61.py")))
        self.assertIn(r["x59_sha256"], sha_variants(os.path.join(ROOT, "k59", "x59.py")))
        self.assertIn(r["exact50_sha256"],
                      sha_variants(os.path.join(ROOT, "k50", "exact50.py")))
        self.assertEqual(r["errors"], {})
        self.assertEqual(r["unit_errors"], [])
        self.assertEqual(r["partial"], [])
        self.assertEqual(r["not_run"], [])
        self.assertTrue(r["controls_ok"])
        c = r["controls"]
        for k in ("x59_controls_ok", "cells46_ok", "cells_F3_3_ok", "sweeps_ok", "dvir_ok"):
            self.assertTrue(c[k], k)
        self.assertEqual(c["cells46"]["thr"], 447)
        self.assertEqual(c["cells46"]["double_count"], 13846)
        kept = sorted(tuple(x) for x in c["cells46"]["kept"])
        self.assertEqual(kept, sorted(KNOWN))
        sw = c["sweeps"]
        self.assertEqual(sw["F3_3_all_T11"]["found"], 0)
        self.assertEqual(sw["F3_3_all_T12"]["best"], 12)
        self.assertEqual(sw["F5_2_all_T14"]["found"], 0)
        self.assertEqual(sw["F5_2_all_T15"]["best"], 15)
        self.assertGreater(sw["F3_3_kept_T13"]["found"], 0)
        self.assertEqual(sw["F3_3_kept_T12"]["found"], 0)
        self.assertEqual(c["dvir_budget28"], 27)

    def test_cells_counts_and_signatures(self):
        r = self.za
        for a, n in r["orbit_reps"].items():
            self.assertEqual(n, REPS[int(a)])
        units = {}
        for u in r["units"]:
            key = (u["a"], u["b"], u["rep_index"])
            self.assertNotIn(key, units, key)
            self.assertEqual(u["status"], "done", key)
            self.assertEqual(u["found"], 0, key)
            self.assertEqual(u["found_examples"], [], key)
            self.assertEqual(len(u["A"]), u["a"], key)
            units[key] = u
        self.assertEqual(r["found_examples"], [])
        self.assertEqual(r["check"]["found_total"], 0)
        k60 = {}
        for lab in K60_LABELS:
            for u in load(os.path.join(ROOT, "k60", "results", lab + ".json"))["units"]:
                k60.setdefault((u["a"], u["b"]), []).append((u["b_sets"], u["canonical"]))
        cells_seen = sorted({k[:2] for k in units})
        self.assertEqual(cells_seen, sorted(ZA_CELLS))
        for a, b in ZA_CELLS:
            idx = sorted(i for (x, y, i) in units if (x, y) == (a, b))
            self.assertEqual(idx, list(range(REPS[a])), (a, b))
            sig = [(units[(a, b, i)]["b_sets"], units[(a, b, i)]["canonical"]) for i in idx]
            self.assertEqual((sum(s[0] for s in sig), sum(s[1] for s in sig)), KNOWN[(a, b)],
                             (a, b))
            self.assertEqual(Counter(sig), Counter(k60[(a, b)]), (a, b))
        self.assertEqual(len(units), 2 * 2 + 5 * 4 + 11 * 5 + 27 * 3 + 58)


if __name__ == "__main__":
    unittest.main()
