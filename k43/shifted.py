# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k43: shifted completions. Kakeya sets in F_q^n, q = 2^h, n >= 4, smaller than k42's.

Same Q as k42 (coordinates (x, y_1, ..., y_m), m = n - 1, shifts s_j = field codes j - 1):

  Q   = union over a in F^m of the lines {(t, a_j (t + s_j) + a_j^2)_j : t in F}
  C_k = {(s_k, f_kj(d_j) + lam d_j (j < k), lam, 0, ..., 0) : d in F^(k-1), lam in F}
  E   = the line {(s_1, lam, 0, ..., 0)} (already inside Q)

k42 used f_kj(u) = u^2 / (s_k + s_j)^2. Here f_kj(u) = b_kj u^2 + r_kj u: coordinate j of
row lam is then the whole field when lam = r_kj ("full row") and equals Q's hyperplane
(s_k + s_j)^2 T exactly when lam = mu_kj, where b_kj = (mu_kj + r_kj)^2 / (s_k + s_j)^2
("matched row"). With N = k - 1 coordinates and rows rho_1, ..., rho_N (field codes
0, ..., N - 1) the design is

  N = 1:   r = rho_1 = 0, mu = 1                          (k42's product completion)
  N >= 2:  coordinate 1: r = rho_1, mu = rho_2;  coordinate j >= 2: r = rho_j, mu = rho_1.

Row costs (A = q/2, B = q/4, see k43/RESULT.md): rho_1 costs A^N, rho_2 costs
2A^N - A^2 B^(N-2), rho_j (j >= 3) cost 2A^N - A B^(N-1), the other q - N rows A^N - B^N.
This module builds K literally from its lines; kcheckn.py (k42) shares no code with it."""
from itertools import product


def design(N):
    """Return lists r, mu (field codes) for the N coordinates of a slice."""
    if N == 1:
        return [0], [1]
    r = list(range(N))
    mu = [1] + [0] * (N - 1)
    return r, mu


def sqrt(F, a):
    """Square root in GF(2^h): a^(q/2)."""
    x = a
    for _ in range(F.h - 1):
        x = F.mul[x][x]
    return x


def build(F, n):
    q, m = F.q, n - 1
    if m > q or q < 4:
        raise ValueError("need 4 <= q and n - 1 <= q")
    s = list(range(m))
    M, sq = F.mul, F.sq
    K = set()
    for a in product(range(q), repeat=m):
        for t in range(q):
            K.add((t,) + tuple(M[a[j]][t ^ s[j]] ^ sq[a[j]] for j in range(m)))
    parts = {"Q": len(K)}
    for k in range(2, m + 1):
        before = len(K)
        sk = s[k - 1]
        N = k - 1
        r, mu = design(N)
        b = [M[sq[mu[j] ^ r[j]]][F.inv[sq[sk ^ s[j]]]] for j in range(N)]
        tail = (0,) * (m - k)
        for d in product(range(q), repeat=N):
            base = [M[b[j]][sq[d[j]]] ^ M[r[j]][d[j]] for j in range(N)]
            for lam in range(q):
                Ml = M[lam]
                y = tuple(base[j] ^ Ml[d[j]] for j in range(N))
                K.add((sk,) + y + (lam,) + tail)
        parts["C%d" % k] = len(K) - before
    before = len(K)
    for lam in range(q):
        K.add((s[0], lam) + (0,) * (m - 1))
    parts["E"] = len(K) - before
    return K, parts


def ck_formula(k, q):
    """Points added by C_k (k >= 2) under the design above."""
    N = k - 1
    A, B = q // 2, q // 4
    if N == 1:
        return q * q // 4
    total = A ** N
    total += 2 * A ** N - A * A * B ** (N - 2)
    total += (N - 2) * (2 * A ** N - A * B ** (N - 1))
    total += (q - N) * (A ** N - B ** N)
    return total


def size_formula(n, q):
    m = n - 1
    return (q + m) * (q // 2) ** m + sum(ck_formula(k, q) for k in range(2, m + 1))


# ---------------------------------------------------------------- row-cost model and designs
def row_cost_model(f, mm, N, q):
    """Cost of a row with f full coordinates, mm matched coordinates, rest generic."""
    A, B = q // 2, q // 4
    G = N - f - mm
    return q ** f * A ** (mm + G) - A ** (f + mm) * B ** G


def design_cost(r, mu, q):
    N = len(r)
    rows = {}
    for j in range(N):
        rows.setdefault(r[j], [0, 0])[0] += 1
        rows.setdefault(mu[j], [0, 0])[1] += 1
    used = len(rows)
    A, B = q // 2, q // 4
    return sum(row_cost_model(f, mm, N, q) for f, mm in rows.values()) + (q - used) * (A ** N - B ** N)


def best_design(N, q):
    """Exhaustive over all (r_j, mu_j) labellings with labels 0 .. 2N - 1, mu_j != r_j."""
    labels = range(2 * N)
    best, count, arg = None, 0, None
    for rr in product(labels, repeat=N):
        for mm in product(labels, repeat=N):
            if any(rr[j] == mm[j] for j in range(N)):
                continue
            c = design_cost(rr, mm, q)
            if best is None or c < best:
                best, count, arg = c, 1, (list(rr), list(mm))
            elif c == best:
                count += 1
    return {"best": best, "count": count, "example": arg}
