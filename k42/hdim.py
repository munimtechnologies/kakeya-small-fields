# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k42: Kakeya sets in F_q^n, q = 2^h, n >= 4, with second-order term
((n + 1)/2^(n-1) - 2^(4-2n)) q^(n-1) instead of Kopparty-Saraf-Sudan's (1 - 2^(1-n)) q^(n-1).

Coordinates (x, y_1, ..., y_m), m = n - 1, distinct shifts s_1, ..., s_m in F_q (here the
field elements with integer codes 0, 1, ..., m - 1; needs q >= m and q >= 4).

  Q   = union over a in F^m of the lines {(t, a_j (t + s_j) + a_j^2)_j : t in F}
  C_k = {(s_k, f_kj(d_j) + lam d_j (j < k), lam, 0, ..., 0) : d in F^(k-1), lam in F},
        f_kj(u) = u^2 / (s_k + s_j)^2,                        k = 2, ..., m
  E   = the line {(s_1, lam, 0, ..., 0)}  (already inside Q)
  K   = Q u C_2 u ... u C_m u E.

See k42/RESULT.md for the proof that K is Kakeya and of the size formula size_formula(n, q).
This module builds K literally from its lines; the checker kcheckn.py shares no code with it."""
from itertools import product

POLYS = {4: 0b111, 8: 0b1011, 16: 0b10011, 32: 0b100101, 64: 0b1000011}


class Field:
    """GF(q), q = 2^h, polynomial basis, shift-and-reduce multiplication."""

    def __init__(self, q):
        if q not in POLYS:
            raise ValueError("unsupported q %r" % q)
        self.q = q
        self.h = q.bit_length() - 1
        self.mod = POLYS[q]
        self.mul = [[self._mul(a, b) for b in range(q)] for a in range(q)]
        self.sq = [self.mul[a][a] for a in range(q)]
        self.inv = [0] * q
        for a in range(1, q):
            row = self.mul[a]
            hits = [b for b in range(1, q) if row[b] == 1]
            if len(hits) != 1:
                raise ValueError("not a field: q = %d" % q)
            self.inv[a] = hits[0]
        self.tr = []
        for a in range(q):
            t, x = 0, a
            for _ in range(self.h):
                t ^= x
                x = self.mul[x][x]
            if t not in (0, 1):
                raise ValueError("trace not in F_2")
            self.tr.append(t)

    def _mul(self, a, b):
        r = 0
        while b:
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a & self.q:
                a ^= self.mod
        return r


def shifts(q, m):
    if m > q:
        raise ValueError("need m <= q")
    return list(range(m))


def build(F, n):
    """Return (K, parts) where K is the set of points (n-tuples) and parts the sizes of the
    pieces as built (|Q|, and |C_k minus everything before it|)."""
    q, m = F.q, n - 1
    s = shifts(q, m)
    M, sq = F.mul, F.sq
    K = set()
    for a in product(range(q), repeat=m):
        for t in range(q):
            K.add((t,) + tuple(M[a[j]][t ^ s[j]] ^ sq[a[j]] for j in range(m)))
    parts = {"Q": len(K)}
    for k in range(2, m + 1):
        before = len(K)
        sk = s[k - 1]
        beta = [F.inv[sq[sk ^ s[j]]] for j in range(k - 1)]
        tail = (0,) * (m - k)
        for d in product(range(q), repeat=k - 1):
            base = [M[beta[j]][sq[d[j]]] for j in range(k - 1)]
            for lam in range(q):
                Ml = M[lam]
                y = tuple(base[j] ^ Ml[d[j]] for j in range(k - 1))
                K.add((sk,) + y + (lam,) + tail)
        parts["C%d" % k] = len(K) - before
    before = len(K)
    for lam in range(q):
        K.add((s[0], lam) + (0,) * (m - 1))
    parts["E"] = len(K) - before
    return K, parts


def q_formula(n, q):
    m = n - 1
    return (q + m) * (q // 2) ** m


def ck_formula(k, q):
    return q ** (k - 1) - (q // 2) ** (k - 1) + (q - 2) * ((q // 2) ** (k - 1) - (q // 4) ** (k - 1))


def size_formula(n, q):
    return q_formula(n, q) + sum(ck_formula(k, q) for k in range(2, n))


def kss_size(n, q):
    """Kopparty-Saraf-Sudan even-q size, as computed by Bukh-Chao (arXiv:2108.00074, Sec. 4)."""
    return q ** (n - 1) + (q - 1) * (q // 2) ** (n - 1)


def bukh_chao(n, q):
    """ceil(q^n / (2 - 1/q)^(n-1)), the Bukh-Chao lower bound."""
    num = q ** (2 * n - 1)
    den = (2 * q - 1) ** (n - 1)
    return -(-num // den)


def second_order_ours(n):
    return (n + 1) / 2 ** (n - 1) - 2.0 ** (4 - 2 * n)


def second_order_kss(n):
    return 1 - 2.0 ** (1 - n)


def second_order_lb(n):
    return (n - 1) / 2 ** n
