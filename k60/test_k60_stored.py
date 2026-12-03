# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored re-check of the first seven k60 batch reports (ya-v1 to yg-v1), run on the publish
gate on 2026-12-03 by test_k60_a.py to test_k60_g.py with the committed kak60.py.

yg-v1 (cell (8,8), orbits 29-57) finished and wrote its report, but the publish pass hit its
20-minute limit before committing test_k60_g.py, so that report is committed here with this
check instead.  This is a PROGRESS check, not the final one: it asserts what the seven reports
show and nothing more.

Checks: every report was made by the committed kak60.py, kak58.py and indep52.py (sha256);
no errors; the controls in ya-v1 passed (positive controls F_3^2 at 7 and F_3^3 at 13 found
Kakeya sets, negatives found none, literal cross-checks clean); every finished unit found no
leaf at all (no almost Kakeya set with at most 46 points), hence no hit; 17 of the 18 kept
cells are complete with the k50-k52 counts; in cell (8,8) orbits 0-57 except 26 are done
(26 timed out in yf-v1) and 58-115 are still to run."""
import hashlib
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import known60 as KN  # noqa: E402

LABELS = ("ya-v1", "yb-v1", "yc-v1", "yd-v1", "ye-v1", "yf-v1", "yg-v1")
ROOT = os.path.dirname(_HERE)


def sha_variants(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(raw).hexdigest(), hashlib.sha256(lf).hexdigest(),
            hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()}


def load(label):
    with open(os.path.join(_HERE, "results", label + ".json")) as fh:
        return json.load(fh)


class TestK60Stored(unittest.TestCase):
    def test_reports(self):
        reps = [load(lab) for lab in LABELS]
        s60 = sha_variants(os.path.join(_HERE, "kak60.py"))
        s58 = sha_variants(os.path.join(ROOT, "k58", "kak58.py"))
        s52 = sha_variants(os.path.join(ROOT, "k52", "indep52.py"))
        units, partial = {}, set()
        for r in reps:
            lab = r["label"]
            self.assertEqual(r["errors"], {}, lab)
            self.assertEqual(r["unit_errors"], [], lab)
            self.assertEqual(r["not_run"], [], lab)
            self.assertEqual(r["runner"], "k60/kak60", lab)
            self.assertEqual((r["q"], r["m"], r["T"], r["thr"]), (5, 2, 46, 447), lab)
            self.assertIn(r["kak60_sha256"], s60, lab)
            self.assertIn(r["kak58_sha256"], s58, lab)
            self.assertIn(r["indep52_sha256"], s52, lab)
            self.assertEqual([tuple(c) for c in r["cells_kept"]], KN.KEPT, lab)
            self.assertEqual(r["group_order"], 12000, lab)
            for a, n in r["orbit_reps"].items():
                self.assertEqual(n, KN.REPS[int(a)], lab)
            chk = r["check"]
            self.assertEqual(chk["count_mismatch"], [], lab)
            self.assertEqual(chk["hits_total"], 0, lab)
            self.assertEqual(chk["leaves_total"], 0, lab)
            self.assertEqual(chk["below_T1_total"], 0, lab)
            self.assertEqual(chk["at_T1_in_k58_cells"], 0, lab)
            self.assertEqual(r["hits"], [], lab)
            for p in r["partial"]:
                partial.add(tuple(p))
            for u in r["units"]:
                key = (u["a"], u["b"], u["rep_index"])
                self.assertNotIn(key, units, "unit run twice: %r" % (key,))
                self.assertEqual(u["status"], "done", key)
                for f in ("leaves", "below_T1", "at_T1", "at_T", "hits_total",
                          "caseB_slices_checked", "literal_mismatch", "plus_one_mismatch"):
                    self.assertEqual(u[f], 0, (key, f))
                self.assertEqual(u["hits"], [], key)
                self.assertEqual(len(u["rep"]), u["a"], key)
                units[key] = u
        # controls (ya-v1)
        ya = reps[0]
        self.assertTrue(ya["controls_ok"])
        c = ya["controls"]
        self.assertTrue(c["literal_F5_3_all"])
        self.assertFalse(c["literal_F5_3_minus_plane"])
        for name in ("F3_2_T7", "F3_3_T13"):
            self.assertTrue(c[name]["complete"], name)
            self.assertGreater(c[name]["hits_total"], 0, name)
            self.assertGreater(c[name]["hits_profile_pass"], 0, name)
            for h in c[name]["hit_examples"]:
                self.assertTrue(h["literal_kakeya"], name)
        for name in ("F3_2_T6", "F3_3_T12", "F5_2_T16"):
            self.assertTrue(c[name]["complete"], name)
            self.assertEqual(c[name]["hits_total"], 0, name)
        # coverage
        self.assertEqual(partial, {(8, 8, 26)})
        self.assertNotIn((8, 8, 26), units)
        for a, b in KN.KEPT:
            idx = sorted(i for (x, y, i) in units if (x, y) == (a, b))
            if (a, b) == (8, 8):
                self.assertEqual(idx, [i for i in range(58) if i != 26])
                continue
            self.assertEqual(idx, list(range(KN.REPS[a])), (a, b))
            bs = sum(units[(a, b, i)]["b_sets"] for i in idx)
            cs = sum(units[(a, b, i)]["canonical"] for i in idx)
            self.assertEqual((bs, cs), KN.KNOWN[(a, b)], (a, b))
        self.assertEqual(len(units), 276 + 27 + 57)
        b88 = sum(u["b_sets"] for k, u in units.items() if k[:2] == (8, 8))
        self.assertEqual(b88, 5560944 + 5375136)
        self.assertLess(b88, KN.KNOWN[(8, 8)][0])

    def test_threshold(self):
        self.assertEqual(31 * 46 + 6 * 46 * 45, 13846)
        self.assertEqual(-(-13846 // 31), 447)
        # the most even 46-point profile cannot reach it
        self.assertEqual(4 * 81 + 100, 424)


if __name__ == "__main__":
    unittest.main()
