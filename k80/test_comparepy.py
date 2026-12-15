# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Unit tests of k80/comparepy.py (standard library only)."""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import comparepy as C  # noqa: E402


def _unit(folder, sub, i, seconds, canonical, hits=0):
    d = os.path.join(folder, sub)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "9-9-%d.json" % i), "w") as fh:
        json.dump({"seconds": seconds, "canonical": canonical, "hits_total": hits}, fh)


class TestCompare(unittest.TestCase):
    def test_reference_tables(self):
        self.assertEqual(sorted(C.REF_R4), list(range(4, 13)))
        self.assertEqual(sorted(C.REF_R3), [0, 1, 2])
        for s, c in list(C.REF_R4.values()) + list(C.REF_R3.values()):
            self.assertGreater(s, 0)
            self.assertGreater(c, 70000)

    def test_ratio_and_mismatch(self):
        ref = {4: (1000, 50), 5: (900, 60)}
        res = C.compare(ref, {4: {"seconds": 250, "canonical": 50},
                              5: {"seconds": 300, "canonical": 61}})
        self.assertEqual(res["paired"], 2)
        self.assertEqual(res["canonical_mismatches"], [5])
        self.assertAlmostEqual(res["median_ratio"], 3.5)
        self.assertEqual(res["hits_total"], 0)

    def test_partial_and_unreferenced(self):
        ref = {0: (100, 1)}
        res = C.compare(ref, {7: {"seconds": 5, "canonical": 9, "hits_total": 1}},
                        {0: {"seconds": 60}})
        st = {r["unit"]: r["status"] for r in res["rows"]}
        self.assertEqual(st, {0: "partial (capped)", 7: "done"})
        self.assertEqual(res["paired"], 0)
        self.assertIsNone(res["median_ratio"])
        self.assertEqual(res["hits_total"], 1)

    def test_main_end_to_end(self):
        with tempfile.TemporaryDirectory(prefix="k80-test-") as tmp:
            r4, r3 = os.path.join(tmp, "r4"), os.path.join(tmp, "r3")
            for i, (s, c) in C.REF_R4.items():
                _unit(r4, "units", i, s / 4.0, c)
            _unit(r3, "units", 1, 2479 / 4.0, 72663)
            _unit(r3, "partial", 0, 5000, None)
            out = os.path.join(tmp, "k80.json")
            C.main(["--r4", r4, "--r3", r3, "--pypy-json", os.path.join(tmp, "none.json"),
                    "--out", out])
            with open(out) as fh:
                res = json.load(fh)
            g = res["grades"]
            self.assertTrue(g["PY2_canonical_equal_on_all_paired"])
            self.assertTrue(g["PY3_median_ratio_ge_2"])
            self.assertTrue(g["PY4_median_ratio_ge_4"])
            self.assertTrue(g["PY5_no_hit"])
            self.assertEqual(g["paired_units"], 10)
            self.assertAlmostEqual(g["median_ratio_all_paired"], 4.0)

    def test_grade_fails_on_mismatch_or_slow(self):
        with tempfile.TemporaryDirectory(prefix="k80-test-") as tmp:
            r4, r3 = os.path.join(tmp, "r4"), os.path.join(tmp, "r3")
            _unit(r4, "units", 4, 1176, 1)          # wrong canonical, same speed
            os.makedirs(r3)
            out = os.path.join(tmp, "k80.json")
            C.main(["--r4", r4, "--r3", r3, "--pypy-json", "", "--out", out])
            with open(out) as fh:
                g = json.load(fh)["grades"]
            self.assertFalse(g["PY2_canonical_equal_on_all_paired"])
            self.assertFalse(g["PY3_median_ratio_ge_2"])


if __name__ == "__main__":
    unittest.main()
