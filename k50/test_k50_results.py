# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-checks what k50/RESULT.md states from the stored gate outputs
k50/results/exact-a-v1.json and k50/results/exact-b-v1.json:
  * part a is complete: every cell (a, b) with a <= 5 that a set of at most 44 points could
    use (a + 4 b <= 44, a b >= 25, b >= a) was searched over all representatives, no set
    was found, and the controls hit their proved minima;
  * part b (smallest slice 6) is incomplete: cells (6,6), (6,7), (6,8) complete with no set,
    cell (6,9) finished 11 of 27 representatives; the probe of smallest slice 7 is incomplete;
    no set was found anywhere."""
import json
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    with open(os.path.join(_HERE, "results", name)) as fh:
        return json.load(fh)


def cells_needed(a, q=5, N=25, T=44):
    out = []
    b = max(a, -(-N // a))
    while a + (q - 1) * b <= T:
        out.append((a, b))
        b += 1
    return out


class TestK50Results(unittest.TestCase):
    def test_part_a(self):
        r = load("exact-a-v1.json")
        self.assertEqual(r["errors"], {})
        main = r["main"]
        self.assertEqual((main["q"], main["m"], main["T"]), (5, 2, 44))
        self.assertEqual(main["a_values"], [1, 2, 3, 4, 5])
        self.assertTrue(main["complete"])
        self.assertIsNone(main["best_found"])
        self.assertEqual(main["stats"]["found_sequence"], [])
        need = []
        for a in range(1, 6):
            need += cells_needed(a)
        got = [(c["a"], c["b"]) for c in main["stats"]["cells"]]
        self.assertEqual(got, need)
        for c in main["stats"]["cells"]:
            self.assertTrue(c["done"])
            self.assertEqual(c["reps_done"], c["reps_total"])
        for q, m, mn in ((3, 1, 6), (3, 2, 12), (5, 1, 15), (7, 1, 28)):
            lo = r["controls"]["q%d_m%d_T%d" % (q, m, mn - 1)]
            hi = r["controls"]["q%d_m%d_T%d" % (q, m, mn)]
            self.assertTrue(lo["complete"] and lo["best_found"] is None)
            self.assertEqual(hi["minimum"], mn)
            self.assertTrue(hi["literal_ok"])
        for e in r["enum_checks"]:
            self.assertTrue(e["same"])
        self.assertEqual(r["dvir_rest"]["rest"], 27)

    def test_part_b(self):
        r = load("exact-b-v1.json")
        self.assertEqual(r["errors"], {})
        a6 = r["parts"]["a6"]
        self.assertFalse(a6["complete"])
        self.assertIsNone(a6["best_found"])
        cells = {(c["a"], c["b"]): c for c in a6["stats"]["cells"]}
        self.assertEqual(sorted(cells), [(6, 6), (6, 7), (6, 8), (6, 9)])
        self.assertEqual(cells_needed(6), [(6, 6), (6, 7), (6, 8), (6, 9)])
        for b in (6, 7, 8):
            self.assertTrue(cells[(6, b)]["done"])
            self.assertEqual(cells[(6, b)]["reps_done"], 27)
        self.assertEqual(cells[(6, 9)]["reps_done"], 11)
        self.assertFalse(cells[(6, 9)]["done"])
        p7 = r["parts"]["a7_probe"]
        self.assertFalse(p7["complete"])
        self.assertIsNone(p7["best_found"])
        self.assertEqual(cells_needed(7), [(7, 7), (7, 8), (7, 9)])
        self.assertEqual(cells_needed(8), [(8, 8), (8, 9)])


if __name__ == "__main__":
    unittest.main()
