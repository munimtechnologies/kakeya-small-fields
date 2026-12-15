# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Unit tests of k79/route7.py.

TestFacts is self-contained (standard library only) and always runs: it re-checks, without
route 7's code, the facts the positional cut rests on.  TestRoute7 needs k71/kak71.py and the
older modules it imports (present in the sealed jobs, which fetch them with boot.py); where they
are missing, as in a checkout holding only k79/, it is skipped and says why."""
import itertools
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

try:
    import route7  # noqa: E402
    HAVE_ROUTE7, WHY = True, ""
except Exception as exc:  # kak71 or its older modules are not beside k79/
    route7, HAVE_ROUTE7, WHY = None, False, "route7 needs k71/kak71.py: %r" % (exc,)


def has_midpoint(S, q):
    return any((r - 2 * m + p) % q == 0 for p, m, r in itertools.permutations(S))


def profiles(q, n, a, b, T, thr):
    """kak71.admissible_profiles written again."""
    out = []
    for p in itertools.combinations_with_replacement(range(b, n + 1), q - 2):
        if sum(p) == T - a - b and a * a + b * b + sum(s * s for s in p) >= thr:
            out.append(p)
    return out


def thr53(T):
    return -(-(31 * T + 6 * T * (T - 1)) // 31)


def thr_plane(T):
    """F_5^2: 6 families of parallel lines, 1 through each direction."""
    return -(-(6 * T + T * (T - 1)) // 6)


def allowed_again(profs, b):
    out = set()
    for p in profs:
        if b in p:
            rest = list(p)
            rest.remove(b)
            for perm in itertools.permutations(rest):
                out.add((b,) + perm)
        else:
            out.update(itertools.permutations(p))
    return sorted(out)


def dom(v, ws):
    return any(all(x <= y for x, y in zip(v, w)) for w in ws)


class TestFacts(unittest.TestCase):
    def test_every_triple_of_f5_has_a_midpoint(self):
        triples = list(itertools.combinations(range(5), 3))
        self.assertEqual(len(triples), 10)
        self.assertTrue(all(has_midpoint(S, 5) for S in triples))

    def test_not_true_in_f7(self):
        self.assertFalse(all(has_midpoint(S, 7) for S in itertools.combinations(range(7), 3)))

    def test_thresholds(self):
        self.assertEqual([thr53(t) for t in (50, 51, 52, 53)], [525, 545, 566, 587])
        self.assertEqual(thr_plane(19), 76)

    def test_profiles_99_t52(self):
        self.assertEqual(profiles(5, 25, 9, 9, 52, 566), [(9, 9, 16), (9, 10, 15)])
        self.assertEqual(allowed_again([(9, 9, 16), (9, 10, 15)], 9),
                         [(9, 9, 16), (9, 10, 15), (9, 15, 10), (9, 16, 9)])

    def test_plane_cell_33_t19_bites(self):
        profs = profiles(5, 5, 3, 3, 19, 76)
        self.assertEqual(profs, [(3, 5, 5)])
        self.assertEqual(allowed_again(profs, 3), [(3, 5, 5)])

    def test_positional_implies_sorted(self):
        profs = [(9, 9, 16), (9, 10, 15)]
        allowed = allowed_again(profs, 9)
        for v in itertools.product(range(9, 18), repeat=3):
            if dom(v, allowed):
                self.assertTrue(dom(sorted(v), profs), v)


@unittest.skipUnless(HAVE_ROUTE7, WHY or "route7 not importable")
class TestRoute7(unittest.TestCase):
    def test_midpoint(self):
        self.assertEqual(route7.midpoint_check(5), (True, 10))
        self.assertFalse(route7.midpoint_check(7)[0])

    def test_profiles_and_allowed(self):
        thr = route7.K.threshold(5, 3, 52)
        self.assertEqual(thr, 566)
        self.assertEqual(route7.P.admissible_profiles(5, 25, 9, 9, 52, thr),
                         [(9, 9, 16), (9, 10, 15)])
        self.assertEqual(route7.allowed_vectors(5, 25, 9, 9, 52, thr),
                         allowed_again([(9, 9, 16), (9, 10, 15)], 9))

    def test_a_less_than_b_is_route3(self):
        thr = route7.K.threshold(5, 3, 52)
        profs = route7.P.admissible_profiles(5, 25, 8, 9, 52, thr)
        perms = sorted({tuple(x) for p in profs for x in itertools.permutations(p)})
        self.assertEqual(route7.allowed_vectors(5, 25, 8, 9, 52, thr), perms)

    def test_dominated_pos(self):
        allowed = route7.allowed_vectors(5, 25, 9, 9, 52, route7.K.threshold(5, 3, 52))
        self.assertTrue(route7.dominated_pos([9, 9, 16], allowed))
        self.assertTrue(route7.dominated_pos([9, 16, 9], allowed))
        self.assertFalse(route7.dominated_pos([16, 9, 9], allowed))
        self.assertFalse(route7.dominated_pos([10, 9, 15], allowed))
        self.assertTrue(route7.P.dominated(sorted([16, 9, 9]), [(9, 9, 16), (9, 10, 15)]))

    def test_installed(self):
        route7.install7(True)
        self.assertIs(route7.K.leaves, route7.leaves7)
        self.assertIs(route7.H._work, route7._work7)
        self.assertIsNot(route7.ORIG_WORK, route7._work7)


if __name__ == "__main__":
    unittest.main()
