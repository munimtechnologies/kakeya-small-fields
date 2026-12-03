# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored re-check of the four k59 batch reports (xa-v1, xb-v1, xc-v1, xd-v1; run on the
publish gate on 2026-12-02 by test_k59_a/b/c/d.py with the main program k50/exact50.py).

Checks that together they cover all 16 kept cells completely (every AGL(2,5) orbit of first
slices, 276 in all) with no partial, unrun or failed unit; that the controls passed; that the
reports were made by the committed x59.py and exact50.py (sha256); that every cell's
second-slice counts equal k50-k52's; that the per-orbit (admissible second slices,
translation classes) multiset of every cell equals k58's (an orbit invariant, so the two
programs' different representatives can still be compared one orbit at a time); and that the
recorded outcome is what k59/RESULT.md states: in no kept cell does exact50 complete any first
and second slice to an almost Kakeya set of at most 45 points.  Also re-derives the threshold
429 and the kept cells with x59's brute force over all slice profiles."""
import hashlib
import json
import os
import sys
import unittest
from collections import Counter

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import x59 as X  # noqa: E402

LABELS = ("xa-v1", "xb-v1", "xc-v1", "xd-v1")
K58_LABELS = ("ka-v1", "kb-v1", "kc-v1")


def sha_variants(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    return {hashlib.sha256(raw).hexdigest(),
            hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(),
            hashlib.sha256(raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()}


def load(label):
    with open(os.path.join(_HERE, "results", label + ".json")) as fh:
        return json.load(fh)


def load_k58(label):
    path = os.path.join(os.path.dirname(_HERE), "k58", "results", label + ".json")
    with open(path) as fh:
        return json.load(fh)


class TestK59Stored(unittest.TestCase):
    def test_reports(self):
        reps = [load(lab) for lab in LABELS]
        x59 = sha_variants(os.path.join(_HERE, "x59.py"))
        e50 = sha_variants(os.path.join(os.path.dirname(_HERE), "k50", "exact50.py"))
        units = {}
        for r in reps:
            self.assertEqual(r["errors"], {}, r["label"])
            self.assertEqual(r["unit_errors"], [], r["label"])
            self.assertEqual(r["partial"], [], r["label"])
            self.assertEqual(r["not_run"], [], r["label"])
            self.assertEqual((r["q"], r["m"], r["T"]), (5, 2, 45), r["label"])
            self.assertEqual(r["runner"], "k59/x59")
            self.assertIn(r["x59_sha256"], x59, r["label"])
            self.assertIn(r["exact50_sha256"], e50, r["label"])
            for a, n in r["orbit_reps"].items():
                self.assertEqual(n, X.BURNSIDE[int(a)], r["label"])
            chk = r["check"]
            self.assertTrue(chk["orbit_counts_ok"], r["label"])
            self.assertEqual(chk["found_total"], 0, r["label"])
            self.assertEqual(chk["known_mismatch"], [], r["label"])
            self.assertEqual(chk["k58_signature_mismatch"], [], r["label"])
            self.assertTrue(chk["found_literal_ok"], r["label"])
            self.assertEqual(r["found_examples"], [], r["label"])
            for lab in K58_LABELS:
                self.assertNotIn("error", r["k58_reports"][lab], r["label"])
                self.assertEqual(r["k58_reports"][lab]["leaves_total"], 0, r["label"])
            for u in r["units"]:
                key = (u["a"], u["b"], u["rep_index"])
                self.assertNotIn(key, units, "unit run twice: %r" % (key,))
                self.assertEqual(u["status"], "done", key)
                self.assertEqual(u["found"], 0, key)
                self.assertEqual(u["found_examples"], [], key)
                self.assertEqual(len(u["A"]), u["a"], key)
                units[key] = u
        # controls ran in xa-v1 and passed
        self.assertTrue(reps[0]["controls_ok"], reps[0].get("controls"))
        c = reps[0]["controls"]
        self.assertEqual(c["errors"], {})
        self.assertTrue(c["double_count_ok"])
        self.assertTrue(c["cells_ok"])
        self.assertTrue(c["search_ok"])
        self.assertTrue(c["checker_ok"])
        self.assertEqual(c["cells"]["thr"], 429)
        self.assertEqual([tuple(x) for x in c["cells"]["kept"]], X.KEPT)
        self.assertEqual(c["search"]["q3_m2_T11"]["best_found"], None)
        self.assertEqual(c["search"]["q3_m2_T12"]["best_found"], 12)
        self.assertEqual(c["search"]["q5_m1_T14"]["best_found"], None)
        self.assertEqual(c["search"]["q5_m1_T15"]["best_found"], 15)
        self.assertEqual(c["dvir"]["rest_budget27"], 27)
        self.assertIsNone(c["dvir"]["rest_budget26"])
        self.assertTrue(c["dvir"]["almost_literal"])
        self.assertFalse(c["dvir"]["kakeya_literal"])
        # every kept cell complete: all orbits, nothing else
        cells = sorted({(a, b) for a, b, _ in units})
        self.assertEqual(cells, X.KEPT)
        sig58 = X.k58_signatures([load_k58(lab) for lab in K58_LABELS])
        total_b = total_c = 0
        for a, b in X.KEPT:
            idx = sorted(i for (x, y, i) in units if (x, y) == (a, b))
            self.assertEqual(idx, list(range(X.BURNSIDE[a])), (a, b))
            mine = [units[(a, b, i)] for i in idx]
            bs = sum(u["b_sets"] for u in mine)
            cs = sum(u["canonical"] for u in mine)
            self.assertEqual((bs, cs), X.KNOWN[(a, b)], (a, b))
            sig59 = Counter((u["b_sets"], u["canonical"]) for u in mine)
            key = "%d,%d" % (a, b)
            self.assertIn(key, sig58)
            self.assertEqual(sig59, sig58[key], (a, b))
            self.assertEqual(sum(sig58[key].values()), X.BURNSIDE[a], (a, b))
            total_b += bs
            total_c += cs
        self.assertEqual(len(units), 276)
        self.assertEqual((total_b, total_c), (10379413, 1303690))

    def test_threshold_and_cells(self):
        self.assertEqual(X.double_count(5, 3, 45), 13275)
        self.assertEqual(31 * 45 + 6 * 45 * 44, 13275)
        bf = X.cells_by_brute_force(5, 2, 45)
        self.assertEqual(bf["thr"], 429)
        self.assertEqual(bf["kept"], X.KEPT)
        self.assertEqual(bf["dropped"], sorted(X.DROPPED))
        self.assertEqual(sorted(X.cells_exact50_loop(5, 2, 45)), bf["cells_all"])
        # the next floor (k60): a 46-point Kakeya set forces a family with square sum >= 447
        self.assertEqual(X.double_count(5, 3, 46), 13846)
        self.assertEqual(-(-13846 // 31), 447)


if __name__ == "__main__":
    unittest.main()
