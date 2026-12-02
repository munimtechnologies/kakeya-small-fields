# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored re-check of the three k58 batch reports (ka-v1, kb-v1, kc-v1; run on the publish
gate 2026-12-02 by test_k58_a/b/c.py).  Checks that together they cover all 16 kept cells
completely with no partial, unrun or failed unit, that the controls passed, that every cell's
second-slice counts equal k50-k52's, that the reports were made by the committed kak58.py and
indep52.py (sha256), and that their recorded outcome is what k58/RESULT.md states: no leaf
(no union of non-horizontal lines with at most 45 points) in any kept cell, hence no Kakeya
hit.  Re-derives the threshold 429 and the kept cells with kak58's own functions."""
import hashlib
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import kak58 as K  # noqa: E402
import known58 as KN  # noqa: E402

LABELS = ("ka-v1", "kb-v1", "kc-v1")
BURNSIDE = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58}


def sha_variants(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    return {hashlib.sha256(raw).hexdigest(),
            hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(),
            hashlib.sha256(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()}


def load(label):
    with open(os.path.join(_HERE, "results", label + ".json")) as fh:
        return json.load(fh)


class TestK58Stored(unittest.TestCase):
    def test_reports(self):
        reps = [load(lab) for lab in LABELS]
        kak = sha_variants(os.path.join(_HERE, "kak58.py"))
        ind = sha_variants(os.path.join(os.path.dirname(_HERE), "k52", "indep52.py"))
        cells = {}
        for r in reps:
            self.assertEqual(r["errors"], {}, r["label"])
            self.assertEqual(r["unit_errors"], [], r["label"])
            self.assertEqual(r["partial"], [], r["label"])
            self.assertEqual(r["not_run"], [], r["label"])
            self.assertEqual(r["T"], 45)
            self.assertEqual(r["thr"], 429)
            self.assertEqual(r["group_order"], 12000)
            self.assertIn(r["kak58_sha256"], kak, r["label"])
            self.assertIn(r["indep52_sha256"], ind, r["label"])
            self.assertEqual([tuple(c) for c in r["cells_kept"]], KN.KEPT)
            for key, c in r["cells"].items():
                self.assertNotIn(key, cells, "cell searched twice")
                cells[key] = c
            for u in r["units"]:
                self.assertEqual(u["status"], "done")
                self.assertEqual(u["leaves"], 0)
                self.assertEqual(u["below_T"], 0)
                self.assertEqual(u["kakeya"], [])
            self.assertEqual(r["kakeya_hits"], [])
            self.assertEqual(r["check"]["count_mismatch"], [])
            self.assertEqual(r["check"]["incomplete_cells"], [])
        self.assertTrue(reps[0]["controls_ok"])
        c = reps[0]["controls"]
        self.assertEqual(c["F3_3_T12_all"]["kakeya"], 0)
        self.assertGreater(c["F3_3_T13_all"]["kakeya"], 0)
        self.assertGreater(c["F5_2_T17_all"]["kakeya"], 0)
        self.assertEqual(c["F5_2_T15_all"]["kakeya"], 0)
        self.assertEqual(sorted(tuple(map(int, k.split(","))) for k in cells), sorted(KN.KEPT))
        total_b = total_c = 0
        for key, cell in cells.items():
            ab = (cell["a"], cell["b"])
            self.assertTrue(cell["complete"], key)
            self.assertEqual(cell["reps_total"], BURNSIDE[cell["a"]], key)
            self.assertEqual(cell["reps_done"], BURNSIDE[cell["a"]], key)
            self.assertEqual((cell["b_sets"], cell["canonical"]), KN.KNOWN[ab], key)
            self.assertEqual(cell["leaves"], 0, key)
            self.assertEqual(cell["kakeya"], 0, key)
            total_b += cell["b_sets"]
            total_c += cell["canonical"]
        self.assertEqual((total_b, total_c), (10379413, 1303690))

    def test_threshold_and_cells(self):
        self.assertEqual(K.threshold(5, 3, 45), 429)
        self.assertEqual(31 * 45 + 6 * 45 * 44, 13275)
        self.assertEqual(K.cells58(5, 2, 45, 429), KN.KEPT)
        for a, b in KN.DROPPED:
            self.assertLess(K.max_square_sum(5, a, b, 45), 429)
        for a, b in KN.KEPT:
            self.assertGreaterEqual(K.max_square_sum(5, a, b, 45), 429)


if __name__ == "__main__":
    unittest.main()
