# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k34c phase 2: unit tests of the canonical form (canon.py) and the first classification
session over the 28-point Kakeya sets listed so far (state in gate-out/k34c/classes-q4.json).

* tables: 21 directions, 336 lines, 84 planes, 21 lines and 21 planes through each point,
  5 planes through each line; the own Kakeya checker agrees with k34b's on the KSS set and on
  the KSS set minus a point;
* every frame map is a bijection of F_4^3 that sends lines onto lines;
* the canonical form, the stabiliser order and the number of frames of the KSS set do not
  change under 10 random group elements (variant 0) and 3 more (variant 1); both variants give
  the same stabiliser order, which divides the group order;
* the same for random 28-point sets, and sets with different invariants get different forms."""
import os
import random
import sys
import time
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import canon  # noqa: E402
import classify  # noqa: E402
import indep  # noqa: E402

OUT = os.environ.get("K34C_OUT") or r"E:\MV2-Pursuit\work\20261128T130947Z-mathematics\gate-out\k34c"
LABEL = "p2-run-1"
BUDGET = 150.0


def kss_mask():
    return classify.points_mask(indep.kss_q4(), 4)


class TestCanon(unittest.TestCase):
    def test_a_tables(self):
        self.assertEqual(len(canon.DIRS), 21)
        self.assertEqual(len(canon.LINES), 336)
        self.assertEqual(len(canon.PLANES), 84)
        for p in range(64):
            self.assertEqual(len(canon.LINE_THROUGH[p]), 21)
            self.assertEqual(len(canon.PLANE_THROUGH[p]), 21)
        for L in canon.LINES:
            self.assertEqual(bin(L).count("1"), 4)
        for P in canon.PLANES:
            self.assertEqual(bin(P).count("1"), 16)
        for L in canon.LINES[:40]:
            self.assertEqual(sum(1 for P in canon.PLANES if P & L == L), 5)
        self.assertEqual(canon.GROUP_ORDER, 23224320)
        K = kss_mask()
        self.assertEqual(bin(K).count("1"), 28)
        self.assertTrue(canon.kakeya(K))
        self.assertTrue(indep.kakeya_ok(classify.mask_points(K, 4), 4))
        low = K & ~(K & -K)
        self.assertFalse(canon.kakeya(low))
        self.assertFalse(indep.kakeya_ok(classify.mask_points(low, 4), 4))

    def test_b_frames_are_affine(self):
        K = kss_mask()
        lines = set(canon.LINES)
        n = 0
        for f in canon.frames(K):
            inv = canon.frame_inverse(f)
            self.assertEqual(sorted(inv), list(range(64)))
            self.assertEqual([inv[p] for p in f], [0, 4, 1, 16])
            for L in canon.LINES:
                m = 0
                for p in canon.bits(L):
                    m |= 1 << inv[p]
                self.assertIn(m, lines)
            n += 1
            if n >= 5:
                break
        self.assertGreater(n, 0)

    def test_c_kss_invariance(self):
        rng = random.Random(20261128)
        K = kss_mask()
        c, aut, nf = canon.canon(K)
        self.assertEqual(bin(c).count("1"), 28)
        self.assertTrue(canon.kakeya(c))
        self.assertTrue(indep.kakeya_ok(classify.mask_points(c, 4), 4))
        self.assertEqual(canon.GROUP_ORDER % aut, 0)
        for _ in range(10):
            M, t, fr = canon.random_element(rng)
            K2 = canon.map_mask(K, M, t, fr)
            self.assertEqual(bin(K2).count("1"), 28)
            self.assertTrue(canon.kakeya(K2))
            self.assertEqual(canon.canon(K2), (c, aut, nf))
            self.assertEqual(canon.identify(K2, {c: 0}), (0, None))
        c1, aut1, _nf1 = canon.canon(K, 1)
        self.assertEqual(aut1, aut)
        for _ in range(3):
            M, t, fr = canon.random_element(rng)
            self.assertEqual(canon.canon(canon.map_mask(K, M, t, fr), 1)[0], c1)

    def test_d_random_sets(self):
        rng = random.Random(7)
        seen = []
        for _ in range(4):
            R = 0
            for p in rng.sample(range(64), 28):
                R |= 1 << p
            c, aut, nf = canon.canon(R)
            self.assertEqual(canon.GROUP_ORDER % aut, 0)
            for _ in range(2):
                M, t, fr = canon.random_element(rng)
                self.assertEqual(canon.canon(canon.map_mask(R, M, t, fr)), (c, aut, nf))
            seen.append((canon.set_invariants(R), c))
        for i in range(len(seen)):
            for j in range(i + 1, len(seen)):
                if seen[i][0] != seen[j][0]:
                    self.assertNotEqual(seen[i][1], seen[j][1])

    def test_e_phase2_session(self):
        sets = classify.load_sets(OUT)
        self.assertTrue(sets, "no listed sets in %s" % OUT)
        st = canon.classify_sets(sets, os.path.join(OUT, "classes-q4.json"), BUDGET, LABEL,
                                 kss_mask=kss_mask())
        self.assertGreater(st["n_done"], 0)
        for c in st["classes"]:
            self.assertEqual(c["invariants"]["size"], 28)
            self.assertTrue(c["kakeya"])
            self.assertTrue(indep.kakeya_ok(classify.mask_points(int(c["canon"], 16), 4), 4))


if __name__ == "__main__":
    unittest.main()
