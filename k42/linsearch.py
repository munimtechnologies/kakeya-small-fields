# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k42 search: is the product completion C_3 the best F_2-linear one in four dimensions?

In F_q^4 (shifts s = 0, 1, sigma = 2) the directions (0, d1, d2, 1) are covered in the slice
x = sigma by the lines {(sigma, c(d) + lam d, lam) : lam in F}, d = (d1, d2) in F^2, for a map
c : F^2 -> F^2. Q already holds the points with (y1, y2) in H1 x H2, H_j = (sigma + s_j)^2 T.
For F_2-linear c the row y3 = lam is the subspace Im(c + lam I), so the cost is
W(c) = sum over lam of |Im(c + lam I) minus H1 x H2|. hdim.py uses c(d) = (d1^2/sigma^2,
d2^2/(sigma+1)^2), with W = q^2 - q^2/4 + (q - 2)(q^2/4 - q^2/16) (18 at q = 4, 120 at q = 8).
Vectors of F^2 are packed as v1 | v2 << h; c is given by the images of the 2h unit vectors."""
import random
import time

import hdim


class Slice4:
    def __init__(self, q):
        self.F = F = hdim.Field(q)
        self.q, self.h = q, F.h
        self.sigma = 2
        s = [0, 1, 2]
        H1 = set(F.mul[F.sq[self.sigma ^ s[0]]][x] for x in range(q) if F.tr[x] == 0)
        H2 = set(F.mul[F.sq[self.sigma ^ s[1]]][x] for x in range(q) if F.tr[x] == 0)
        self.free = bytearray(q * q)
        for a in H1:
            for b in H2:
                self.free[a | (b << self.h)] = 1
        # lam * unit vector i, packed
        self.lam_unit = [[self._scal(lam, 1 << i) for i in range(2 * self.h)] for lam in range(q)]

    def _scal(self, lam, v):
        q, h, M = self.q, self.h, self.F.mul
        return M[lam][v & (q - 1)] | (M[lam][v >> h] << h)

    def apply(self, cols, v):
        r, i = 0, 0
        while v:
            if v & 1:
                r ^= cols[i]
            v >>= 1
            i += 1
        return r

    def row_cost(self, cols, lam):
        gens = [cols[i] ^ self.lam_unit[lam][i] for i in range(2 * self.h)]
        basis = []
        for g in gens:
            for b in basis:
                g = min(g, g ^ b)
            if g:
                basis.append(g)
        span = [0]
        for b in basis:
            span += [x ^ b for x in span]
        fr = self.free
        return sum(1 for x in span if not fr[x])

    def cost(self, cols):
        return sum(self.row_cost(cols, lam) for lam in range(self.q))

    def product_cols(self):
        F, q, h = self.F, self.q, self.h
        b1 = F.inv[F.sq[self.sigma ^ 0]]
        b2 = F.inv[F.sq[self.sigma ^ 1]]
        cols = []
        for i in range(2 * h):
            if i < h:
                cols.append(F.mul[b1][F.sq[1 << i]])
            else:
                cols.append(F.mul[b2][F.sq[1 << (i - h)]] << h)
        return cols


def exhaustive(q, deadline):
    S = Slice4(q)
    nb = 2 * S.h
    t0 = time.time()
    best, best_cols, hist = None, None, {}
    total = (q * q) ** nb
    for code in range(total):
        cols = []
        c = code
        for _ in range(nb):
            cols.append(c % (q * q))
            c //= q * q
        w = S.cost(cols)
        hist[w] = hist.get(w, 0) + 1
        if best is None or w < best:
            best, best_cols = w, cols
        if time.time() - t0 > deadline:
            return {"complete": False, "done": code + 1, "total": total, "best": best,
                    "best_cols": best_cols}
    return {"complete": True, "total": total, "best": best, "best_cols": best_cols,
            "count_best": hist[best], "histogram": {str(k): v for k, v in sorted(hist.items())}}


def local(q, seconds, seed=1):
    S = Slice4(q)
    nb = 2 * S.h
    rng = random.Random(seed)
    t0 = time.time()
    best, best_cols, restarts = None, None, 0
    while time.time() - t0 < seconds:
        restarts += 1
        cols = [rng.randrange(q * q) for _ in range(nb)]
        w = S.cost(cols)
        improved = True
        while improved and time.time() - t0 < seconds:
            improved = False
            for i in range(nb):
                for bit in range(2 * S.h):
                    cols[i] ^= 1 << bit
                    w2 = S.cost(cols)
                    if w2 <= w:
                        if w2 < w:
                            improved = True
                        w = w2
                    else:
                        cols[i] ^= 1 << bit
        if best is None or w < best:
            best, best_cols = w, list(cols)
    return {"seconds": seconds, "restarts": restarts, "best": best, "best_cols": best_cols}


def build_set(q, cols):
    """Q u C_2 (as in hdim.py, n = 4) u the C_3 lines of the linear map cols."""
    S = Slice4(q)
    F = S.F
    M, sq = F.mul, F.sq
    s = [0, 1, 2]
    K = set()
    for a1 in range(q):
        for a2 in range(q):
            for a3 in range(q):
                for t in range(q):
                    K.add((t, M[a1][t ^ s[0]] ^ sq[a1], M[a2][t ^ s[1]] ^ sq[a2], M[a3][t ^ s[2]] ^ sq[a3]))
    b = F.inv[sq[s[1] ^ s[0]]]
    for d in range(q):
        for lam in range(q):
            K.add((s[1], M[b][sq[d]] ^ M[lam][d], lam, 0))
    for lam in range(q):
        K.add((s[0], lam, 0, 0))
    for d in range(q * q):
        cd = S.apply(cols, d)
        for lam in range(q):
            v = cd ^ S._scal(lam, d)
            K.add((S.sigma, v & (q - 1), v >> S.h, lam))
    return K
