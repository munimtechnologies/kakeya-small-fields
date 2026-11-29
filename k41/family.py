# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k41: an explicit family of Kakeya sets in F_q^3, q = 2^h, below Kopparty-Saraf-Sudan.

Split Q-part (k40): the lines (t, a t + a^2, b t + b^2 + b) for all a, b in F_q. Its slice
x = 0 is F_q x T (T = trace-0 hyperplane), slice x = 1 is T x F_q, every other slice has
q^2/4 points: q^3/4 + q^2/2 points in all.

Completion in the plane x = 0: for every u in F_q the line {(0, u z + c(u), z)} (direction
(0, u, 1)); direction (0, 1, 0) is already inside (z = 0 is in T). New points only in rows
z with Tr(z) = 1, so the total is q^3/4 + q^2/2 + W(c), W(c) = sum over Tr z = 1 of
|{u z + c(u) : u in F_q}|.

The family: c(u) = u^2 + lam u + Tr(u) delta, with Tr(lam) = 1. c is F_2-linear, so row z
has q / |ker(c + z)| points. Hand count (k41/RESULT.md): if Tr(delta) = 1,
    total = q^3/4 + 3q^2/4 - (q/4) (N - 1)/2,
    N = N(delta) = #{u : Tr(u) = 1 and Tr(delta/u) = 1} = (q + K(delta))/4,
K(delta) = sum over x in F_q of (-1)^Tr(x + delta/x) (1/0 := 0), a Kloosterman sum.
Averaging over delta gives N >= q/4 + 1 for some delta, i.e. total <= q^3/4 + 23 q^2/32.

This file uses log/antilog tables; the checker kcheck41.py uses separate shift-and-add code.
"""

MODULUS = {4: 0b111, 8: 0b1011, 16: 0b10011, 32: 0b100101, 64: 0b1000011,
           128: 0b10000011, 256: 0b100011101, 512: 0b1000010001,
           1024: 0b10000001001, 2048: 0b100000000101, 4096: 0b1000001010011}


def clmul_mod(a, b, mod, h):
    """a * b in F_2[x] / (mod), deg mod = h, a and b reduced."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if (a >> h) & 1:
            a ^= mod
    return r


def pmod(a, m):
    dm = m.bit_length() - 1
    while a and a.bit_length() - 1 >= dm:
        a ^= m << (a.bit_length() - 1 - dm)
    return a


def pgcd(a, b):
    while b:
        a, b = b, pmod(a, b)
    return a


def prime_divisors(n):
    out, d = [], 2
    while d * d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def irreducible(mod):
    """Rabin's test over F_2."""
    h = mod.bit_length() - 1
    s = 2
    for _ in range(h):
        s = clmul_mod(s, s, mod, h)
    if s != 2:
        return False
    for r in prime_divisors(h):
        s = 2
        for _ in range(h // r):
            s = clmul_mod(s, s, mod, h)
        if pgcd(mod, s ^ 2) != 1:
            return False
    return True


class GF:
    def __init__(self, q):
        self.q = q
        self.h = h = q.bit_length() - 1
        mod = MODULUS.get(q)
        if mod is None or not irreducible(mod):
            # fall back to the smallest irreducible polynomial of degree h (the results are
            # field invariants, so the representation does not matter)
            mod = next(m for m in range((1 << h) | 1, 1 << (h + 1), 2) if irreducible(m))
        self.mod = mod
        n = q - 1
        gen = None
        for g in range(2, q):
            x, k = g, 1
            while x != 1:
                x = clmul_mod(x, g, mod, h)
                k += 1
            if k == n:
                gen = g
                break
        if gen is None:
            raise ValueError("no generator")
        self.gen = gen
        exp = [0] * (2 * n)
        log = [0] * q
        x = 1
        for i in range(n):
            exp[i] = x
            exp[i + n] = x
            log[x] = i
            x = clmul_mod(x, gen, mod, h)
        self.exp, self.log = exp, log
        # trace is F_2-linear: Tr(a) = parity of (a & mask)
        mask = 0
        for i in range(h):
            e = 1 << i
            s, y = 0, e
            for _ in range(h):
                s ^= y
                y = self.mul(y, y)
            if s not in (0, 1):
                raise ValueError("trace not in F_2")
            if s:
                mask |= e
        self.trmask = mask
        self.tr = [bin(a & mask).count("1") & 1 for a in range(q)]

    def mul(self, a, b):
        if a == 0 or b == 0:
            return 0
        return self.exp[self.log[a] + self.log[b]]

    def inv(self, a):
        if a == 0:
            return 0
        return self.exp[(self.q - 1 - self.log[a]) % (self.q - 1)]


def kss_size(q):
    return q ** 3 // 4 + 3 * q * q // 4


def piece1(q):
    return q ** 3 // 4 + q * q // 2


def bukh_chao(q):
    """ceil(q^3 / (2 - 1/q)^2)."""
    n, d = q ** 5, (2 * q - 1) ** 2
    return -(-n // d)


def default_lambda(F):
    return min(z for z in range(F.q) if F.tr[z] == 1)


def c_map(F, lam, delta):
    q, tr, mul = F.q, F.tr, F.mul
    return [mul(u, u) ^ mul(lam, u) ^ (delta if tr[u] else 0) for u in range(q)]


def n_all(F):
    """N(delta) for every delta (N(0) = 0)."""
    q, tr, exp, log = F.q, F.tr, F.exp, F.log
    n = q - 1
    invlogs = [(n - log[u]) % n for u in range(1, q) if tr[u] == 1]
    out = [0] * q
    for d in range(1, q):
        ld = log[d]
        out[d] = sum(tr[exp[ld + li]] for li in invlogs)
    return out


def kloosterman_full(F, delta):
    """sum over x in F_q of (-1)^Tr(x + delta/x), with delta/0 := 0."""
    q, tr = F.q, F.tr
    s = 1   # x = 0
    for x in range(1, q):
        s += -1 if tr[x] ^ tr[F.mul(delta, F.inv(x))] else 1
    return s


def predicted_total(q, N, tr_delta):
    if tr_delta:
        return kss_size(q) - (q // 4) * ((N - 1) // 2)
    return kss_size(q) + q // 2 - (q // 4) * (N // 2)


def rows_w(F, c):
    """Direct count: sum over Tr z = 1 of |{u z + c(u)}| (u over all of F_q)."""
    q, mul = F.q, F.mul
    total = 0
    for z in range(q):
        if F.tr[z] == 1:
            total += len({mul(u, z) ^ c[u] for u in range(q)})
    return total


def build_set(F, c):
    """The full point set: split Q-part plus the slice-0 completion given by c."""
    q, mul = F.q, F.mul
    pts = set()
    for a in range(q):
        fa = mul(a, a)
        for b in range(q):
            gb = mul(b, b) ^ b
            for t in range(q):
                pts.add((t, mul(a, t) ^ fa, mul(b, t) ^ gb))
    for s in range(q):
        pts.add((0, s, 0))                       # direction (0, 1, 0); already inside
    for u in range(q):
        cu = c[u]
        for z in range(q):
            pts.add((0, mul(u, z) ^ cu, z))      # direction (0, u, 1)
    return pts
