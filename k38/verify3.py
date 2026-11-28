# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38: a third, independently written Kakeya checker for F_q^3, q in {2, 3, 4, 5, 7, 8, 16}.

It shares no code with ils38.py or kcheck38.py and is written in a different way:
* the field is built from coefficient lists: GF(p) is arithmetic mod p, and GF(2^k) is
  F_2[x]/(f) with f = x^2 + x + 1, x^3 + x + 1 or x^4 + x + 1, multiplied by polynomial
  convolution and reduced from the top degree down; every field axiom (associativity,
  commutativity, distributivity, no zero divisors, inverses) is then checked exhaustively;
* an element of GF(2^k) is coded by the integer sum c_i 2^i of its coefficients (so x = 2 and,
  in GF(8), x^2 = 4 and x + 1 = 3), the coding used by the other k38 programs;
* directions are found, not listed: every non-zero vector is scaled so its first non-zero
  coordinate is 1, and the distinct results are the q^2 + q + 1 directions;
* for each direction it collects every full line of the set (not just the first), so it also
  finds which points can be removed: a point is removable exactly when every direction keeps a
  line that avoids it.
"""
import random

MODULI = {4: [1, 1, 1], 8: [1, 1, 0, 1], 16: [1, 1, 0, 0, 1]}  # low degree first
PRIMES = (2, 3, 5, 7)


class GF:
    def __init__(self, q):
        self.q = q
        if q in PRIMES:
            self.p, self.k = q, 1
            self._mul = lambda a, b: (a * b) % q
            self._add = lambda a, b: (a + b) % q
        elif q in MODULI:
            self.p = 2
            self.f = MODULI[q]
            self.k = len(self.f) - 1
            self._mul = self._poly_mul
            self._add = self._poly_add
        else:
            raise ValueError("unsupported q")
        r = range(q)
        self.addt = [[self._add(a, b) for b in r] for a in r]
        self.mult = [[self._mul(a, b) for b in r] for a in r]
        self.inv = [None] + [next(b for b in r if self.mult[a][b] == 1) if any(
            self.mult[a][b] == 1 for b in r) else None for a in range(1, q)]

    # ---- GF(2^k) by coefficient lists
    def _coeffs(self, a):
        return [(a >> i) & 1 for i in range(self.k)]

    def _code(self, c):
        return sum(bit << i for i, bit in enumerate(c))

    def _poly_add(self, a, b):
        return self._code([(x + y) % 2 for x, y in zip(self._coeffs(a), self._coeffs(b))])

    def _poly_mul(self, a, b):
        k = self.k
        ca, cb = self._coeffs(a), self._coeffs(b)
        prod = [0] * (2 * k - 1)
        for i in range(k):
            for j in range(k):
                prod[i + j] = (prod[i + j] + ca[i] * cb[j]) % 2
        # reduce: x^k = f_0 + f_1 x + ... + f_{k-1} x^{k-1} (characteristic 2)
        for d in range(2 * k - 2, k - 1, -1):
            if prod[d]:
                prod[d] = 0
                for i in range(k):
                    prod[d - k + i] = (prod[d - k + i] + self.f[i]) % 2
        return self._code(prod[:k])

    def add(self, a, b):
        return self.addt[a][b]

    def mul(self, a, b):
        return self.mult[a][b]

    def check_axioms(self):
        q, A, M = self.q, self.addt, self.mult
        r = range(q)
        for a in r:
            assert A[a][0] == a and M[a][1] == a and M[a][0] == 0
            assert any(A[a][b] == 0 for b in r), "no additive inverse"
            for b in r:
                assert A[a][b] == A[b][a] and M[a][b] == M[b][a]
                if a and b:
                    assert M[a][b] != 0, "zero divisor"
                for c in r:
                    assert A[A[a][b]][c] == A[a][A[b][c]]
                    assert M[M[a][b]][c] == M[a][M[b][c]]
                    assert M[a][A[b][c]] == A[M[a][b]][M[a][c]]
        for a in range(1, q):
            assert self.inv[a] is not None and M[a][self.inv[a]] == 1
        return True


def directions(F):
    q = F.q
    reps = set()
    for x in range(q):
        for y in range(q):
            for z in range(q):
                v = (x, y, z)
                if v == (0, 0, 0):
                    continue
                lead = next(c for c in v if c != 0)
                s = F.inv[lead]
                reps.add(tuple(F.mult[s][c] for c in v))
    assert len(reps) == q * q + q + 1
    return sorted(reps)


def lines_in(F, S, v):
    """Every full line of direction v inside the point set S (a set of tuples)."""
    q, A, M = F.q, F.addt, F.mult
    steps = [(M[t][v[0]], M[t][v[1]], M[t][v[2]]) for t in range(q)]
    found = set()
    for a in S:
        L = frozenset((A[a[0]][s[0]], A[a[1]][s[1]], A[a[2]][s[2]]) for s in steps)
        if len(L) == q and L <= S:
            found.add(L)
    return list(found)


def report(F, points, minimal=True):
    S = set(tuple(p) for p in points)
    dirs = directions(F)
    lines = [lines_in(F, S, v) for v in dirs]
    missing = [list(v) for v, L in zip(dirs, lines) if not L]
    out = {"q": F.q, "n_points": len(S), "n_directions": len(dirs), "missing": len(missing),
           "kakeya": not missing}
    hist = {}
    for L in lines:
        hist[len(L)] = hist.get(len(L), 0) + 1
    out["lines_per_direction"] = {str(k): hist[k] for k in sorted(hist)}
    out["layer_sizes_z"] = [sum(1 for p in S if p[2] == c) for c in range(F.q)]
    if minimal and not missing:
        rem = [p for p in sorted(S) if all(any(p not in L for L in Ls) for Ls in lines)]
        out["removable_points"] = len(rem)
        out["removable_examples"] = [list(p) for p in rem[:10]]
    return out


def is_kakeya(F, points):
    S = set(tuple(p) for p in points)
    return all(lines_in(F, S, v) for v in directions(F))


def prune(F, points):
    """Greedy: drop points one at a time while every direction keeps a line."""
    S = set(tuple(p) for p in points)
    lines = [lines_in(F, S, v) for v in directions(F)]
    if any(not L for L in lines):
        raise ValueError("not a Kakeya set")
    for p in sorted(S):
        if all(any(p not in L for L in Ls) for Ls in lines):
            S.discard(p)
            lines = [[L for L in Ls if p not in L] for Ls in lines]
    return sorted(S)


def kss(F):
    """Kopparty-Saraf-Sudan set for even q: the plane z = 0 and (b z + b^2, c z + c^2, z)."""
    q, A, M = F.q, F.addt, F.mult
    if F.p != 2:
        raise ValueError("KSS needs even q")
    S = set((x, y, 0) for x in range(q) for y in range(q))
    for z in range(1, q):
        for b in range(q):
            for c in range(q):
                S.add((A[M[b][z]][M[b][b]], A[M[c][z]][M[c][c]], z))
    return S


def random_affine_image(F, points, rng):
    """Image of the set under a random invertible affine map (a self-test of the checker)."""
    q, A, M = F.q, F.addt, F.mult
    while True:
        R = [[rng.randrange(q) for _ in range(3)] for _ in range(3)]
        # invertible iff the images of the 3 basis vectors span: test the kernel by brute force
        ker = [v for v in ((x, y, z) for x in range(q) for y in range(q) for z in range(q))
               if all(_dot(F, R[i], v) == 0 for i in range(3))]
        if len(ker) == 1:
            break
    t = [rng.randrange(q) for _ in range(3)]
    return [tuple(A[_dot(F, R[i], p)][t[i]] for i in range(3)) for p in points]


def _dot(F, row, v):
    s = 0
    for a, b in zip(row, v):
        s = F.addt[s][F.mult[a][b]]
    return s
