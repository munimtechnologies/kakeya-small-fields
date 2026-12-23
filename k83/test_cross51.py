# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""The k83 cross-lineage test as a unittest: both independent searches for a 51-point Kakeya
set in F_5^3 cover the same 916 units with no hit and equal canonical counts (cross51.py)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross51  # noqa: E402


class Cross51(unittest.TestCase):
    def test_parser(self):
        line = ("2026-12-23T19:26:30Z unit 9,9 #1 done 37s b_sets=653967 canonical=72663 "
                "leaves=0 k=0/0/0/0/0/0/0 hits=0 allowed=0")
        m = cross51.UNIT.search(line)
        self.assertEqual(m.groups(), ("9", "9", "1", "72663", "0"))
        line = ("2026-12-15T07:24:53Z unit 9,9 #1 done 1365s canonical=72663 survivors=0 "
                "unions=0 k3=0 k4=0 hits=0 allowed=0 cuts=111236350 pruned=True")
        self.assertEqual(cross51.UNIT.search(line).groups(), ("9", "9", "1", "72663", "0"))

    def test_both_lineages_agree(self):
        rep = cross51.run()
        for x in ("X1", "X2", "X3", "X4", "X5"):
            self.assertTrue(rep[x], "%s failed: %r" % (x, dict((k, rep[k]) for k in (
                "units_A", "units_B", "only_A", "only_B", "n_canonical_diffs", "bad_cells",
                "summary_hits", "units_with_hits"))))
        self.assertEqual(rep["units_A"], 916)
        self.assertEqual(rep["canonical_total_A"], rep["canonical_total_B"])


if __name__ == "__main__":
    unittest.main()
