# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Tests of k82 (route 4's best_rest4 search in C).

Always run (standard library only):
  T1  best_py returns None exactly when no choice of one candidate line per direction has a
      final vector max(|U_t|, b) with sum <= budget whose sorted form is dominated by a profile
      (plain brute force over all choices, small spaces)
  T2  a result of best_py is genuine: total = sum of slice sizes, masks = union of the chosen
      lines, every chosen x is a candidate of its direction
Run when the C kernel builds (Linux jobs; skipped elsewhere):
  T4  best_c == best_py exactly (result, nodes, cuts) on random instances incl. F_5^2
  T5  out of time: status 1 at the first clock look; T6  sizes not supported: status 3
Run when k72/route4.py and its modules are importable (sealed jobs; skipped elsewhere):
  T3  best_py == route4.best_rest4 (result, clock ticks, cuts) on random F_5^2 instances
  T7  route4c.best_rest4c == route4's original best_rest4 on the same instances"""
import itertools
import os
import random
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import kern82 as K  # noqa: E402


class Space:
    """Same layout as k50/exact50.Space: x = sum co[j] q^j."""

    def __init__(self, q, m):
        self.q, self.m = q, m
        N = q ** m
        self.N = N
        self.co = [tuple((x // q ** j) % q for j in range(m)) for x in range(N)]
        idx = {c: i for i, c in enumerate(self.co)}
        co = self.co
        self.add = [[idx[tuple((a + b) % q for a, b in zip(co[x], co[y]))] for y in range(N)]
                    for x in range(N)]
        self.smul = [[idx[tuple((s * a) % q for a in co[x])] for x in range(N)]
                     for s in range(q)]


def threshold(q, d, T):
    nf = (q ** d - 1) // (q - 1)
    per = (q ** (d - 1) - 1) // (q - 1)
    tot = nf * T + per * T * (T - 1)
    return -(-tot // nf)


def profiles_for(q, m, a, b, T):
    n = q ** m
    nt = q - 2
    rest = T - a - b
    thr = threshold(q, m + 1, T)
    out = []
    for p in itertools.combinations_with_replacement(range(b, n + 1), nt):
        if sum(p) == rest and a * a + b * b + sum(s * s for s in p) >= thr:
            out.append(p)
    return out


def candidates(sp, A_els, B):
    q, N = sp.q, sp.N
    ts = list(range(2, q))
    cand = []
    for u in range(N):
        lst = []
        for x in A_els:
            if (B >> sp.add[x][u]) & 1:
                lst.append((x, tuple(1 << sp.add[x][sp.smul[t][u]] for t in ts)))
        if not lst:
            return None
        cand.append(lst)
    return cand


def random_instance(rng, sp, a, b, profile_kind):
    """(A_els, B, cand, budget, profiles) or None when some direction has no candidate."""
    N = sp.N
    A_els = sorted([0] + rng.sample(range(1, N), a - 1))
    B = 1 | sum(1 << y for y in rng.sample(range(1, N), b - 1))
    cand = candidates(sp, A_els, B)
    if cand is None:
        return None
    nt = sp.q - 2
    if profile_kind == "formula":
        lo = a + b + nt * b
        T = rng.randint(lo, lo + min(nt * (N - b), 8))
        profiles = profiles_for(sp.q, sp.m, a, b, T)
        budget = T - a - b
    else:
        budget = rng.randint(nt * b, min(nt * N, nt * b + 8))
        profiles = []
        for _ in range(rng.randint(1, 4)):
            profiles.append(tuple(sorted(rng.randint(b, N) for _ in range(nt))))
    return A_els, B, cand, budget, profiles


def popcount(x):
    return bin(x).count("1")


def brute_exists(nt, b, budget, cand, profiles):
    for choice in itertools.product(*cand):
        masks = [0] * nt
        for _x, pts in choice:
            for i in range(nt):
                masks[i] |= pts[i]
        vec = [max(popcount(Mk), b) for Mk in masks]
        if sum(vec) <= budget and K.admissible(vec, profiles):
            return True
    return False


def instances(seed, specs, count):
    rng = random.Random(seed)
    out = []
    tries = 0
    while len(out) < count and tries < count * 50:
        tries += 1
        q, m, amax = rng.choice(specs)
        sp = Space(q, m)
        a = rng.randint(2, amax)
        b = rng.randint(a, min(sp.N, a + 3))
        kind = rng.choice(["formula", "random"])
        inst = random_instance(rng, sp, a, b, kind)
        if inst is None:
            continue
        out.append((sp, a, b) + inst)
    return out


def _route4():
    try:
        root = os.path.dirname(HERE)
        for p in (os.path.join(root, "k72"),):
            if p not in sys.path:
                sys.path.insert(0, p)
        import route4  # noqa: F401
        return route4
    except Exception:
        return None


class TestPython(unittest.TestCase):
    def test_t1_none_iff_no_admissible_choice(self):
        checked = 0
        for sp, a, b, A_els, B, cand, budget, profiles in instances(
                82001, [(5, 1, 4), (3, 2, 4), (3, 1, 3)], 400):
            size = 1
            for c in cand:
                size *= len(c)
            if size > 20000:
                continue
            res, _nodes, _cuts = K.best_py(sp.N, sp.q - 2, b, budget, cand, profiles)
            want = brute_exists(sp.q - 2, b, budget, cand, profiles)
            self.assertEqual(res is not None, want, (A_els, B, budget, profiles))
            checked += 1
        self.assertGreater(checked, 100)

    def test_t2_result_is_genuine(self):
        seen = 0
        for sp, a, b, A_els, B, cand, budget, profiles in instances(
                82002, [(5, 1, 4), (3, 2, 5), (5, 2, 9)], 150):
            nt = sp.q - 2
            res, _nodes, _cuts = K.best_py(sp.N, nt, b, budget, cand, profiles)
            if res is None:
                continue
            seen += 1
            tot, choice, masks = res
            self.assertEqual(tot, sum(popcount(Mk) for Mk in masks))
            self.assertLessEqual(tot, budget)
            got = [0] * nt
            for u in range(sp.N):
                pts = dict(cand[u]).get(choice[u])
                self.assertIsNotNone(pts)
                for i in range(nt):
                    got[i] |= pts[i]
            self.assertEqual(got, masks)
        self.assertGreater(seen, 5)


@unittest.skipIf(K.load() is None, "C kernel not available here: %s" % (K.info()["error"],))
class TestKernel(unittest.TestCase):
    def test_t4_c_equals_python(self):
        n = 0
        for sp, a, b, A_els, B, cand, budget, profiles in instances(
                82004, [(5, 1, 4), (3, 2, 5), (5, 2, 9), (5, 2, 12)], 300):
            nt = sp.q - 2
            want = K.best_py(sp.N, nt, b, budget, cand, profiles)
            st, res, nodes, cuts = K.best_c(sp.N, nt, b, budget, cand, profiles)
            self.assertEqual(st, 0)
            self.assertEqual((res, nodes, cuts), want, (A_els, B, budget))
            n += 1
        self.assertGreater(n, 200)

    def test_t5_out_of_time(self):
        sp = Space(5, 2)
        cand = candidates(sp, [0, 1, 2, 5, 6, 7], (1 << 25) - 1)
        st, res, nodes, _cuts = K.best_c(sp.N, 3, 6, 40, cand, [(10, 12, 12)],
                                         nodes0=1023, t_end=0.0)
        self.assertEqual((st, res, nodes), (1, None, 1))

    def test_t6_sizes_not_supported(self):
        cand = [[(0, (1, 1, 1))]] * 33
        st, res, nodes, cuts = K.best_c(33, 3, 1, 10, cand, [(3, 3, 3)])
        self.assertEqual((st, res, nodes, cuts), (3, None, 0, 0))


R4 = _route4()


@unittest.skipIf(R4 is None, "k72/route4.py and its modules are not importable here")
class TestRoute4(unittest.TestCase):
    def _real(self, seed, count):
        E = R4.E
        sp = E.Space(5, 2)
        rng = random.Random(seed)
        out = []
        cells = [(9, 9), (8, 9), (8, 8), (7, 10), (7, 9), (6, 11), (5, 12), (4, 12)]
        while len(out) < count:
            a, b = rng.choice(cells)
            A_els = sorted([0] + rng.sample(range(1, 25), a - 1))
            B = 1 | sum(1 << y for y in rng.sample(range(1, 25), b - 1))
            T = rng.randint(50, 53)
            budget = T - a - b
            if budget < 3 * b:
                continue
            out.append((sp, A_els, B, budget, b))
        return out

    def test_t3_python_equals_route4(self):
        E = R4.E
        for sp, A_els, B, budget, b in self._real(82003, 120):
            cl = E.Clock(float("inf"))
            c0 = R4.STATE["cuts"]
            orig = getattr(R4, "_K82_ORIG_BEST", None) or R4.best_rest4
            want = orig(sp, A_els, B, budget, b, cl)
            wcuts = R4.STATE["cuts"] - c0
            a = len(A_els)
            profiles = R4.profiles_for(5, 2, a, b, budget + a + b)
            cand = candidates(sp, A_els, B)
            if not profiles or cand is None:
                self.assertIsNone(want)
                continue
            got = K.best_py(25, 3, b, budget, cand, profiles)
            self.assertEqual(got, (want, cl.nodes, wcuts))

    @unittest.skipIf(K.load() is None, "C kernel not available here")
    def test_t7_route4c_equals_route4(self):
        import route4c as RC
        E = R4.E
        for sp, A_els, B, budget, b in self._real(82007, 120):
            c1, c2 = E.Clock(float("inf")), E.Clock(float("inf"))
            s0 = R4.STATE["cuts"]
            want = RC.ORIG_BEST(sp, A_els, B, budget, b, c1)
            s1 = R4.STATE["cuts"]
            got = RC.best_rest4c(sp, A_els, B, budget, b, c2)
            s2 = R4.STATE["cuts"]
            self.assertEqual((got, c2.nodes, s2 - s1), (want, c1.nodes, s1 - s0))


if __name__ == "__main__":
    unittest.main()
