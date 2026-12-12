# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Unit tests of k75/route6.py.

TestCrossRatio is self-contained (standard library only) and always runs: it re-checks, without
route 6's code, the two facts route 6 rests on.  TestRoute6 needs k72/route4.py and the older
modules it imports (present in the sealed jobs, which fetch them with boot.py); where they are
missing, as in a checkout holding only k75/, it is skipped and says why."""
import itertools
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

try:
    import route6  # noqa: E402
    HAVE_ROUTE6, WHY = True, ""
except Exception as exc:  # route4 or its older modules are not beside k75/
    route6, HAVE_ROUTE6, WHY = None, False, "route6 needs k72/route4.py: %r" % (exc,)


def some_ordering_hits_two(S, q):
    """True if some ordering (p, q1, r) of the 3-set S of F_q has (r - p)/(q1 - p) = 2."""
    for p, q1, r in itertools.permutations(S):
        if (r - p - 2 * (q1 - p)) % q == 0:
            return True
    return False


def allowed_from_profiles(profiles, b):
    """Route 6's allowed per-position vectors for a cell with a = b (q = 5), written again."""
    out = set()
    for p in profiles:
        if b in p:
            rest = list(p)
            rest.remove(b)
            for perm in itertools.permutations(rest):
                out.add((b,) + perm)
        else:
            out.update(itertools.permutations(p))
    return sorted(out)


class TestCrossRatio(unittest.TestCase):
    def test_every_triple_of_f5(self):
        triples = list(itertools.combinations(range(5), 3))
        self.assertEqual(len(triples), 10)
        self.assertTrue(all(some_ordering_hits_two(S, 5) for S in triples))

    def test_not_true_in_f7(self):
        # the fact is special to F_5, so the check is not vacuous
        self.assertFalse(all(some_ordering_hits_two(S, 7)
                             for S in itertools.combinations(range(7), 3)))

    def test_affine_map_sends_triple_to_012(self):
        for S in itertools.combinations(range(5), 3):
            found = False
            for p, q1, r in itertools.permutations(S):
                inv = pow((q1 - p) % 5, 3, 5)
                img = tuple(((t - p) * inv) % 5 for t in (p, q1, r))
                if img == (0, 1, 2):
                    found = True
            self.assertTrue(found, S)

    def test_allowed_vectors_99_t52(self):
        self.assertEqual(allowed_from_profiles([(9, 9, 16), (9, 10, 15)], 9),
                         [(9, 9, 16), (9, 10, 15), (9, 15, 10), (9, 16, 9)])


@unittest.skipUnless(HAVE_ROUTE6, WHY or "route6 not importable")
class TestRoute6(unittest.TestCase):
    def test_lambda(self):
        ok, n = route6.lambda_check(5)
        self.assertTrue(ok)
        self.assertEqual(n, 10)

    def test_lambda_fails_for_q7(self):
        ok, _ = route6.lambda_check(7)
        self.assertFalse(ok)

    def test_thresholds(self):
        self.assertEqual(route6.R.threshold(5, 3, 52), 566)
        self.assertEqual(route6.R.threshold(5, 3, 51), 545)

    def test_profiles_99_t52(self):
        self.assertEqual(route6.ORIG["profiles_for"](5, 2, 9, 9, 52), [(9, 9, 16), (9, 10, 15)])
        self.assertEqual(route6.allowed_vectors(5, 2, 9, 9, 52),
                         [(9, 9, 16), (9, 10, 15), (9, 15, 10), (9, 16, 9)])
        self.assertEqual(route6.allowed_vectors(5, 2, 9, 9, 52),
                         allowed_from_profiles(route6.ORIG["profiles_for"](5, 2, 9, 9, 52), 9))

    def test_a_less_than_b_is_route4(self):
        profs = route6.ORIG["profiles_for"](5, 2, 8, 9, 52)
        perms = sorted({tuple(x) for p in profs for x in itertools.permutations(p)})
        self.assertEqual(route6.allowed_vectors(5, 2, 8, 9, 52), perms)

    def test_cut_is_stronger_only_by_position(self):
        allowed = route6.allowed_vectors(5, 2, 9, 9, 52)
        profs = route6.ORIG["profiles_for"](5, 2, 9, 9, 52)
        route6.set_mode(True)
        self.assertTrue(route6.admissible6([9, 9, 16], allowed))
        self.assertTrue(route6.admissible6([9, 16, 9], allowed))
        self.assertFalse(route6.admissible6([16, 9, 9], allowed))
        self.assertFalse(route6.admissible6([10, 9, 15], allowed))
        self.assertTrue(route6.ORIG["admissible"]([16, 9, 9], profs))
        for v in itertools.product(range(9, 18), repeat=3):
            if route6.admissible6(list(v), allowed):
                self.assertTrue(route6.ORIG["admissible"](list(v), profs))

    def test_installed(self):
        route6.install6(True)
        self.assertIs(route6.P4.profiles_for, route6.profiles_for6)
        self.assertIs(route6.P4.admissible, route6.admissible6)
        self.assertIs(route6.P4.work4, route6.work6)
        self.assertIs(route6.E.best_rest, route6.P4.best_rest4)


if __name__ == "__main__":
    unittest.main()
