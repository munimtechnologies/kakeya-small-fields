# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k34c: the listing and classification of every 28-point Kakeya set of F_4^3 is complete.

Checks the committed snapshots in k34c/results/ (copied from the progress files of sessions
c-run-1 .. c-run-10 and p2-run-1 .. p2-run-4):
* phase 1 (enum-q4-T29.json): nothing left to do; every finished item ran to the end; for every
  starting configuration (r, S0) of classify.initial_todo(4, 6) the finished prefixes cover its
  whole search tree (indep.tree_covered); no leaf went below 28;
* the sets file holds exactly n_sets distinct sets, each with 28 points and each Kakeya by
  k34b's independent checker;
* phase 2 (classes-q4.json): every listed set was classified, into 5 classes whose member counts
  add up to the number of sets; for each class orbit size x stabiliser order = |AGammaL(3, 4)|
  = 23,224,320; the stabiliser orders are 2, 4, 4, 6, 576 (576 = the Kopparty-Saraf-Sudan class)
  and the orbits add up to 27,135,360 labelled 28-point Kakeya sets;
* the fourth, independent check (stabcheck.json, a sample) found the same 5 stabiliser orders."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import classify  # noqa: E402
import indep  # noqa: E402

RESULTS = os.path.join(_HERE, "results")
FALLBACK = r"E:\MV2-Pursuit\work\20261128T130947Z-mathematics\gate-out\k34c"


def load(name):
    for d in (RESULTS, FALLBACK):
        p = os.path.join(d, name)
        if os.path.exists(p):
            with open(p) as fh:
                return json.load(fh)
    raise FileNotFoundError(name)


class TestK34cComplete(unittest.TestCase):
    def test_phase1_complete(self):
        st = load("enum-q4-T29.json")
        self.assertEqual((st["q"], st["T"], st["rmax"]), (4, 29, 6))
        self.assertEqual(st["todo"], [])
        self.assertTrue(st["complete"])
        for rec in st["finished"]:
            self.assertIs(rec.get("complete"), True, (rec["r"], rec["S0"], rec["prefix"]))
            if rec.get("leaf_min") is not None:
                self.assertGreaterEqual(rec["leaf_min"], 28)
        groups = {}
        for rec in st["finished"]:
            groups.setdefault((rec["r"], tuple(rec["S0"])), []).append(tuple(rec["prefix"]))
        todo0, _g = classify.initial_todo(4, 6)
        for it in todo0:
            key = (it["r"], tuple(it["S0"]))
            self.assertIn(key, groups)
            self.assertTrue(indep.tree_covered(groups[key], it["r"]), key)
        self.assertEqual(st["n_sets"], 5427)

    def test_sets(self):
        st = load("enum-q4-T29.json")
        sf = load("sets-q4-T29.json")
        sets = [int(h, 16) for h in sf["sets"]]
        self.assertEqual(len(sets), len(set(sets)))
        self.assertEqual(len(sets), st["n_sets"])
        self.assertEqual(sf["count"], st["n_sets"])
        for m in sets:
            self.assertEqual(bin(m).count("1"), 28)
            self.assertTrue(indep.kakeya_ok(classify.mask_points(m, 4), 4), "%016x" % m)

    def test_classes(self):
        st = load("enum-q4-T29.json")
        cl = load("classes-q4.json")
        self.assertTrue(cl["all_input_done"])
        self.assertEqual(cl["n_input"], st["n_sets"])
        self.assertEqual(cl["n_done"], st["n_sets"])
        self.assertEqual(cl["n_classes"], 5)
        self.assertEqual(cl["group_order"], 23224320)
        cs = cl["classes"]
        self.assertEqual(len(cs), 5)
        self.assertEqual(sum(c["members_listed"] for c in cs), st["n_sets"])
        for c in cs:
            self.assertTrue(c["kakeya"])
            self.assertEqual(c["orbit_size"] * c["stabiliser_order"], 23224320)
            fm = int(c["first_member"], 16)
            self.assertEqual(bin(fm).count("1"), 28)
            self.assertTrue(indep.kakeya_ok(classify.mask_points(fm, 4), 4))
        self.assertEqual(sorted(c["stabiliser_order"] for c in cs), [2, 4, 4, 6, 576])
        self.assertEqual(sum(c["orbit_size"] for c in cs), 27135360)
        sc = load("stabcheck.json")
        self.assertEqual(sorted(c["stabiliser_order"] for c in sc["classes"]), [2, 4, 4, 6, 576])


if __name__ == "__main__":
    unittest.main()
