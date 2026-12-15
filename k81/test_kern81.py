# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Unit tests of k81.

TestReference always runs (standard library only): the plain-Python search of kern81 on
instances worked out by hand.  TestKernel needs a C compiler (it builds kak81.c): the C search
against the plain-Python search on random instances; skipped, with the reason, where no
compiler is found.  TestRoute7c needs k79/route7.py and the older modules it imports (present
in the sealed jobs): leaves7c against route7.leaves7 and kak71.leaves71 on every canonical pair
of small cases; skipped where they are missing."""
import os
import random
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import kern81 as C8  # noqa: E402

LIB = C8.load()
WHY_LIB = "no C kernel: %s" % (C8.info()["error"],)

try:
    import route7c  # noqa: E402
    HAVE_ROUTE, WHY_ROUTE = True, ""
except Exception as exc:  # k79/route7.py or its older modules are not beside k81/
    route7c, HAVE_ROUTE, WHY_ROUTE = None, False, "route7c needs k79/route7.py: %r" % (exc,)

FAR = time.time() + 10 * 365 * 86400.0


def hand():
    """Two directions, one upper slice.  Direction 0 may add point 0 or point 1, direction 1
    must add point 0."""
    n, nt = 2, 1
    opts = [[(1,), (2,)], [(1,)]]
    return n, nt, opts


def random_instance(rng):
    n = rng.randint(2, 8)
    nt = rng.randint(1, 3)
    opts = []
    for _ in range(n):
        opts.append([tuple(1 << rng.randrange(n) for _ in range(nt))
                     for _ in range(rng.randint(1, 3))])
    b = rng.randint(0, 3)
    budget = rng.randint(nt * b, nt * b + n + 2)
    if rng.random() < 0.3:
        profiles = [tuple([n + 5] * nt)]
    else:
        profiles = sorted({tuple(sorted(rng.randint(b, n + 1) for _ in range(nt)))
                           for _ in range(rng.randint(1, 4))})
    allowed = None
    if rng.random() < 0.5:
        allowed = sorted({tuple(rng.randint(b, n + 1) for _ in range(nt))
                          for _ in range(rng.randint(1, 5))})
    return n, nt, b, budget, opts, profiles, allowed


class TestReference(unittest.TestCase):
    def test_prep_by_hand(self):
        n, nt, opts = hand()
        order, pos, U, scan = C8.prep(n, nt, opts)
        self.assertEqual(order, [1, 0])
        self.assertEqual(pos, [1, 0])
        self.assertEqual(U, [[3, 1]])
        self.assertEqual(scan, [[1, 0]])

    def test_search_by_hand(self):
        n, nt, opts = hand()
        order, pos, U, scan = C8.prep(n, nt, opts)
        # budget 1: direction 1 adds point 0, direction 0 then reuses it: one leaf, 3 nodes
        self.assertEqual(C8.dfs_py(n, nt, 1, 1, opts, order, pos, U, scan, [(1,)], None),
                         ([(1,)], 3, 0, 0))
        # budget 0: the root already needs one point
        self.assertEqual(C8.dfs_py(n, nt, 1, 0, opts, order, pos, U, scan, [(1,)], None),
                         ([], 1, 0, 0))
        # no profile allows a slice of one point: one profile cut at the root
        self.assertEqual(C8.dfs_py(n, nt, 0, 5, opts, order, pos, U, scan, [(0,)], None),
                         ([], 1, 1, 0))
        # the positional list allows nothing: one positional cut at the root
        self.assertEqual(C8.dfs_py(n, nt, 0, 5, opts, order, pos, U, scan, [(9,)], [(0,)]),
                         ([], 1, 0, 1))

    def test_random_instances_are_small(self):
        rng = random.Random(81)
        worst = 0
        for _ in range(50):
            n, nt, b, budget, opts, profiles, allowed = random_instance(rng)
            order, pos, U, scan = C8.prep(n, nt, opts)
            worst = max(worst, C8.dfs_py(n, nt, b, budget, opts, order, pos, U, scan,
                                         profiles, allowed)[1])
        self.assertLess(worst, 200000)


@unittest.skipUnless(LIB is not None, WHY_LIB)
class TestKernel(unittest.TestCase):
    def both(self, inst):
        n, nt, b, budget, opts, profiles, allowed = inst
        order, pos, U, scan = C8.prep(n, nt, opts)
        py = C8.dfs_py(n, nt, b, budget, opts, order, pos, U, scan, profiles, allowed)
        c = C8.run(n, nt, b, budget, opts, order, pos, U, scan, profiles, allowed, 0, FAR)
        return py, c

    def test_hand(self):
        n, nt, opts = hand()
        py, c = self.both((n, nt, 1, 1, opts, [(1,)], None))
        self.assertEqual(c, (0, 3, 0, 0, [(1,)]))
        self.assertEqual(py, ([(1,)], 3, 0, 0))

    def test_random_instances(self):
        rng = random.Random(2026)
        leaves = cuts = pos_cuts = 0
        for case in range(400):
            inst = random_instance(rng)
            py, c = self.both(inst)
            self.assertEqual(c[0], 0, case)
            self.assertEqual((c[4], c[1], c[2], c[3]), py, (case, inst))
            leaves += len(py[0])
            cuts += py[2]
            pos_cuts += py[3]
        self.assertGreater(leaves, 0)        # the instances exercise leaves and both cuts
        self.assertGreater(cuts, 0)
        self.assertGreater(pos_cuts, 0)

    def test_out_of_time(self):
        n, nt, opts = hand()
        order, pos, U, scan = C8.prep(n, nt, opts)
        # step 2048 is the first clock look: with 2047 steps already taken and an end in the
        # past, the search stops at its first node
        c = C8.run(n, nt, 1, 1, opts, order, pos, U, scan, [(1,)], None, 2047, 1.0)
        self.assertEqual(c, (1, 1, 0, 0, []))
        # one step earlier the clock is not looked at during these 3 nodes
        c = C8.run(n, nt, 1, 1, opts, order, pos, U, scan, [(1,)], None, 0, 1.0)
        self.assertEqual(c, (0, 3, 0, 0, [(1,)]))

    def test_sizes_not_supported(self):
        n, nt, opts = hand()
        order, pos, U, scan = C8.prep(n, nt, opts)
        many = [[(1,)] * (C8.MAXOPT + 1), [(1,)]]
        self.assertEqual(C8.run(n, nt, 1, 1, many, order, pos, U, scan, [(1,)], None, 0, FAR)[0],
                         3)


@unittest.skipUnless(HAVE_ROUTE and LIB is not None, WHY_ROUTE or WHY_LIB)
class TestRoute7c(unittest.TestCase):
    def test_installed(self):
        route7c.install7c(True)
        self.assertIs(route7c.K.leaves, route7c.leaves7c)
        self.assertIs(route7c.H._work, route7c._work7c)
        self.assertIsNot(route7c.R.ORIG_WORK, route7c._work7c)

    def check(self, q, m, T, positional):
        f0 = route7c.STATE8["py_fallbacks"]
        r = route7c.equiv_small(q, m, T, positional, seconds=600.0)
        self.assertTrue(r["complete"], r)
        self.assertEqual(r["mismatch"], 0, r)
        self.assertEqual(r["python_slow"], 0, r)
        self.assertGreater(r["compared"], 0, r)
        self.assertGreater(r["kernel_pairs"], 0, r)
        self.assertEqual(route7c.STATE8["py_fallbacks"], f0, route7c.STATE8)
        return r

    def test_plane_f5_at_19_route7(self):
        self.check(5, 1, 19, True)

    def test_plane_f5_at_19_route3(self):
        self.check(5, 1, 19, False)

    def test_plane_f5_at_17(self):
        self.check(5, 1, 17, True)

    def test_space_f3_at_13(self):
        self.check(3, 2, 13, True)

    def test_profiles_remembered(self):
        thr = route7c.K.threshold(5, 3, 52)
        self.assertEqual(route7c.profiles_for(5, 25, 9, 9, 52, thr),
                         route7c.P.admissible_profiles(5, 25, 9, 9, 52, thr))
        self.assertEqual(route7c.profiles_for(5, 25, 9, 9, 52, thr), [(9, 9, 16), (9, 10, 15)])


if __name__ == "__main__":
    unittest.main()
