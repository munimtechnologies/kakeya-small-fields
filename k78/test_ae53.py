# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Tests for k78/ae53.py part 1 (pure Python; part 2 needs the fetched k72 modules and is run
by the sealed job kakeya-ae53-v1, not here)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ae53  # noqa: E402


class TestAE53(unittest.TestCase):
    def test_selftest(self):
        self.assertTrue(ae53.selftest())

    def test_thresholds(self):
        self.assertEqual([ae53.threshold(t) for t in (50, 51, 52, 53)],
                         [525, 545, 566, 587])

    def test_set_is_kakeya_and_reduction_holds(self):
        res = ae53.part1(ae53.POINTS53, 53)
        self.assertEqual(res["n_points"], 53)
        self.assertTrue(res["distinct"])
        self.assertTrue(res["kakeya"], res["missing_directions"])
        self.assertTrue(res["ss_identity"])
        self.assertEqual(res["ss_total"], 31 * 53 + 6 * 53 * 52)
        self.assertGreaterEqual(res["qualifying"], 1)
        for c in res["classes"]:
            self.assertEqual(sum(c["sizes_by_t"]), 53)
            if c["qualifies"]:
                self.assertTrue(c["ab_ge_25"], c)
                self.assertTrue(c["pair_cover_all"], c)
                self.assertGreaterEqual(len(c["choices"]), 1)
        self.assertTrue(res["part1_ok"])

    def test_horizontal_class(self):
        res = ae53.part1(ae53.POINTS53, 53)
        z = [c for c in res["classes"] if c["normal"] == [0, 0, 1]][0]
        self.assertEqual(z["sizes_by_t"], [9, 12, 9, 13, 10])
        self.assertEqual(z["ss"], 575)
        self.assertFalse(z["qualifies"])


if __name__ == "__main__":
    unittest.main()
