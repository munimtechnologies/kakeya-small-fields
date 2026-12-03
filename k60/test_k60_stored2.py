# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored re-check of all nine k60 batch reports (ya-v1 .. yg-v1, ym-v1, yn-v1): the first
program, kak60.py, has now run every orbit of every one of the 18 slice-size cells that a
46-point Kakeya set in F_5^3 would have to occupy.

ym-v1 (cell (8,8), orbit 26 and orbits 58-86) and yn-v1 ((8,8), orbits 87-115) ran on the
publish gate on 2026-12-03 (test_k60_m.py, test_k60_n.py, both committed); their reports are
committed here with this check.

What the nine reports show, asserted here independently of their own summary flags:
- every report was made by the committed kak60.py, kak58.py and indep52.py (sha256, any line
  ending); no errors, nothing not run; the controls in ya-v1 passed;
- all 18 cells are complete: every orbit of first slices ran once (orbit 26 of (8,8) timed
  out in yf-v1 and finished in ym-v1), and the summed (b_sets, canonical) counts of every
  cell equal the k50-k52 counts, including (21939440, 2742430) for (8,8);
- the enumeration found no leaf at all (not even an almost Kakeya set with at most 46
  points) in 418 of the 419 units; the one exception is orbit 89 of cell (8,8), where it
  found 16 leaves, all with exactly 46 points, none with slice square sum >= 447 (the
  threshold a 46-point Kakeya set must reach in that frame), and none passing the fast
  horizontal-direction test; no leaf has 45 or fewer points, and there is no hit anywhere.

This is a stored check of what the reports say, not a search.  It establishes the FIRST
program's half of the argument only; the second program (k61/x61.py) is still running on cell
(8,8), and no claim about 47 is made until it agrees."""
import hashlib
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_HERE)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

LABELS = ("ya-v1", "yb-v1", "yc-v1", "yd-v1", "ye-v1", "yf-v1", "yg-v1", "ym-v1", "yn-v1")
KEPT = [(3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7), (5, 8),
        (5, 9), (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8), (8, 8)]
REPS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}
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
LEAF_UNIT = (8, 8, 89)
LEAF_COUNT = 16
ZERO_FIELDS = ("below_T1", "at_T1", "hits_total", "hits_profile_pass", "hits_literal_fail",
               "caseA_kakeya", "caseA_profile_pass", "caseB_slices_checked", "caseB_kakeya",
               "caseB_profile_pass", "u_kakeya", "profile_pass", "literal_mismatch",
               "literal_not_almost", "plus_one_mismatch")


def sha_variants(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(raw).hexdigest(), hashlib.sha256(lf).hexdigest(),
            hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest()}


def load(label):
    with open(os.path.join(_HERE, "results", label + ".json")) as fh:
        return json.load(fh)


class TestK60Stored2(unittest.TestCase):
    def test_all_eighteen_cells(self):
        reps = [load(lab) for lab in LABELS]
        s60 = sha_variants(os.path.join(_HERE, "kak60.py"))
        s58 = sha_variants(os.path.join(ROOT, "k58", "kak58.py"))
        s52 = sha_variants(os.path.join(ROOT, "k52", "indep52.py"))
        units, partial = {}, set()
        for r in reps:
            lab = r["label"]
            self.assertIn(lab, LABELS)
            self.assertEqual(r["errors"], {}, lab)
            self.assertEqual(r["unit_errors"], [], lab)
            self.assertEqual(r["not_run"], [], lab)
            self.assertEqual(r["runner"], "k60/kak60", lab)
            self.assertEqual((r["q"], r["m"], r["T"], r["thr"]), (5, 2, 46, 447), lab)
            self.assertIn(r["kak60_sha256"], s60, lab)
            self.assertIn(r["kak58_sha256"], s58, lab)
            self.assertIn(r["indep52_sha256"], s52, lab)
            self.assertEqual([tuple(c) for c in r["cells_kept"]], KEPT, lab)
            self.assertEqual(r["group_order"], 12000, lab)
            for a, n in r["orbit_reps"].items():
                self.assertEqual(n, REPS[int(a)], lab)
            chk = r["check"]
            self.assertNotIn("error", chk, lab)
            self.assertEqual(chk["count_mismatch"], [], lab)
            self.assertEqual(chk["hits_total"], 0, lab)
            self.assertEqual(chk["below_T1_total"], 0, lab)
            self.assertEqual(chk["at_T1_total"], 0, lab)
            self.assertEqual(chk["leaves_total"], LEAF_COUNT if lab == "yn-v1" else 0, lab)
            self.assertEqual(r["hits"], [], lab)
            for p in r["partial"]:
                partial.add(tuple(p))
            for u in r["units"]:
                key = (u["a"], u["b"], u["rep_index"])
                self.assertNotIn(key, units, "unit run twice: %r" % (key,))
                self.assertEqual(u["status"], "done", key)
                self.assertEqual(len(u["rep"]), u["a"], key)
                self.assertEqual(u["hits"], [], key)
                for f in ZERO_FIELDS:
                    self.assertEqual(u[f], 0, (key, f))
                if key == LEAF_UNIT:
                    self.assertEqual(u["leaves"], LEAF_COUNT, key)
                    self.assertEqual(u["at_T"], LEAF_COUNT, key)
                    self.assertEqual(u["by_total"], {"46": LEAF_COUNT}, key)
                else:
                    self.assertEqual(u["leaves"], 0, key)
                    self.assertEqual(u["at_T"], 0, key)
                    self.assertEqual(u["by_total"], {}, key)
                units[key] = u
        # controls (ya-v1)
        ya = reps[0]
        self.assertEqual(ya["label"], "ya-v1")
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
        # coverage: every orbit of every kept cell ran once; the one partial unit ran later
        self.assertEqual(partial, {(8, 8, 26)})
        self.assertIn((8, 8, 26), units)
        for a, b in KEPT:
            idx = sorted(i for (x, y, i) in units if (x, y) == (a, b))
            self.assertEqual(idx, list(range(REPS[a])), (a, b))
            bs = sum(units[(a, b, i)]["b_sets"] for i in idx)
            cs = sum(units[(a, b, i)]["canonical"] for i in idx)
            self.assertEqual((bs, cs), KNOWN[(a, b)], (a, b))
        self.assertEqual(len(units), 276 + 27 + 116)
        self.assertEqual(sum(u["leaves"] for u in units.values()), LEAF_COUNT)
        self.assertEqual(sum(u["at_T"] for u in units.values()), LEAF_COUNT)
        self.assertEqual(sum(u["profile_pass"] for u in units.values()), 0)
        # the leaf orbit's invariants, for pairing with the second program's orbit
        lu = units[LEAF_UNIT]
        self.assertEqual((lu["b_sets"], lu["canonical"]), (184208, 23026))
        self.assertEqual(lu["rep"], [0, 1, 2, 5, 6, 7, 15, 17])
        self.assertEqual(sum(1 for u in units.values()
                             if (u["b_sets"], u["canonical"]) == (184208, 23026)), 1)

    def test_threshold_and_profiles(self):
        self.assertEqual(31 * 46 + 6 * 46 * 45, 13846)
        self.assertEqual(-(-13846 // 31), 447)
        # in cell (8,8) the three later slices hold 30 points, each at least 8: only the
        # profile (8,8,8,8,14) reaches 447
        passing = []
        for c in range(8, 31):
            for d in range(c, 31):
                e = 30 - c - d
                if e < d:
                    continue
                sq = 64 + 64 + c * c + d * d + e * e
                if sq >= 447:
                    passing.append((8, 8, c, d, e))
        self.assertEqual(passing, [(8, 8, 8, 8, 14)])


if __name__ == "__main__":
    unittest.main()
