# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored re-check of k61 batches zc-v1 (cell (7,8), all 58 orbits) and zd-v1 (cell (6,9),
all 27 orbits), made on the publish gate on 2026-12-03 by test_k61_c.py and test_k61_d.py
with the committed k61/x61.py.  With za-v1 (15 cells, test_k61_stored.py) the second program
now covers 17 of the 18 cells a 46-point Kakeya set in F_5^3 would have to occupy.

Re-checks, independently of the flags inside the reports:
- both were made by the committed x61.py, x59.py and exact50.py (sha256, any line ending);
- no errors, nothing partial or not run;
- each cell is complete: every orbit of first slices ran once, and the summed
  (b_sets, canonical) counts equal the k50-k52 counts;
- per cell, the multiset of per-orbit (b_sets, canonical) pairs equals the one in the stored
  kak60 reports, recomputed here from the unit lists;
- best_rest never completed a first and second slice to an almost Kakeya set of at most 46
  points: found = 0 in every unit (recorded by the run, asserted here because this is a
  stored check of what the reports say).

Cell (8,8) is NOT covered by this check; it is the second program's last open cell."""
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

KNOWN = {(6, 9): (5630130, 625570), (7, 8): (6476288, 809536)}
REPS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}
BATCHES = {"zc-v1": (7, 8), "zd-v1": (6, 9)}
K60_LABELS = ("ya-v1", "yb-v1", "yc-v1", "yd-v1", "ye-v1", "yf-v1", "yg-v1", "ym-v1", "yn-v1")


def sha_variants(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(raw).hexdigest(), hashlib.sha256(lf).hexdigest(),
            hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()}


def load(path):
    with open(path) as fh:
        return json.load(fh)


class TestK61Stored2(unittest.TestCase):
    def setUp(self):
        self.k60 = {}
        for lab in K60_LABELS:
            for u in load(os.path.join(ROOT, "k60", "results", lab + ".json"))["units"]:
                if u["status"] == "done":
                    self.k60.setdefault((u["a"], u["b"]), []).append(
                        (u["b_sets"], u["canonical"]))

    def check_batch(self, label, cell):
        r = load(os.path.join(_HERE, "results", label + ".json"))
        a, b = cell
        self.assertEqual(r["label"], label)
        self.assertEqual(r["runner"], "k61/x61")
        self.assertEqual((r["q"], r["m"], r["T"]), (5, 2, 46))
        self.assertEqual(r["plan"], [[a, b, None]])
        self.assertIn(r["x61_sha256"], sha_variants(os.path.join(_HERE, "x61.py")))
        self.assertIn(r["x59_sha256"], sha_variants(os.path.join(ROOT, "k59", "x59.py")))
        self.assertIn(r["exact50_sha256"],
                      sha_variants(os.path.join(ROOT, "k50", "exact50.py")))
        self.assertEqual(r["errors"], {})
        self.assertEqual(r["unit_errors"], [])
        self.assertEqual(r["partial"], [])
        self.assertEqual(r["not_run"], [])
        self.assertEqual(r["orbit_reps"], {str(a): REPS[a]})
        units = {}
        for u in r["units"]:
            key = (u["a"], u["b"], u["rep_index"])
            self.assertNotIn(key, units, key)
            self.assertEqual((u["a"], u["b"]), cell, key)
            self.assertEqual(u["status"], "done", key)
            self.assertEqual(u["found"], 0, key)
            self.assertIsNone(u["best"], key)
            self.assertEqual(u["found_examples"], [], key)
            self.assertEqual(len(u["A"]), a, key)
            units[key] = u
        self.assertEqual(sorted(i for (_, _, i) in units), list(range(REPS[a])))
        self.assertEqual(r["found_examples"], [])
        self.assertEqual(r["check"]["found_total"], 0)
        self.assertEqual(r["check"]["known_mismatch"], [])
        self.assertEqual(r["check"]["k60_signature_mismatch"], [])
        sig = [(u["b_sets"], u["canonical"]) for u in units.values()]
        self.assertEqual((sum(s[0] for s in sig), sum(s[1] for s in sig)), KNOWN[cell])
        self.assertEqual(len(self.k60[cell]), REPS[a], cell)
        self.assertEqual(Counter(sig), Counter(self.k60[cell]), cell)
        return r

    def test_zc_cell_7_8(self):
        self.check_batch("zc-v1", (7, 8))

    def test_zd_cell_6_9(self):
        self.check_batch("zd-v1", (6, 9))

    def test_seventeen_cells_covered(self):
        za = load(os.path.join(_HERE, "results", "za-v1.json"))
        cells = {(u["a"], u["b"]) for u in za["units"]}
        self.assertEqual(len(cells), 15)
        self.assertNotIn((6, 9), cells)
        self.assertNotIn((7, 8), cells)
        self.assertNotIn((8, 8), cells)
        self.assertEqual(len(za["units"]), 276 - 58)


if __name__ == "__main__":
    unittest.main()
