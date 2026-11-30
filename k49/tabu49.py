# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k49: tabu search for small almost Kakeya sets in F_q^(m+1), q prime.

An almost Kakeya set (Bukh-Chao, arXiv:2108.00074) holds a line {(t, x + t u) : t in F_q}
for every u in F_q^m.  We keep one base point X[u] per direction; the set is the union of
these lines and its size is the sum over t of |{X[u] + t u}|.

Differences from k48's lsq.py (which picks a random direction and moves it greedily):
every iteration scores ALL moves (every direction u to every parallel position y) exactly,
takes the best non-tabu move (ties at random, zero-gain and worsening moves allowed), and
forbids moving the same direction again for a random tenure; a tabu move is still allowed
if it gives a new best (aspiration).  After a long stall it restarts from its best
assignment with a few lines moved at random.

Exactness of the move score: parallel lines are disjoint, so moving direction u from X[u]
to y changes the size by (points of the new line not yet covered) minus (points of the old
line covered only by it), both read from the current cover counts.

Why the 23-point set suggests this: k46's 23-point set in F_3^4 is a copy of Dvir's
24-point set with one point removed from one slice and two points swapped in each of the
other two slices (9 changed points, 8 of the 27 lines rerouted; see k49/RESULT.md), a move
that needs zero-gain steps.

A heuristic: it can find sets, never prove that none smaller exists.  Every best set is
re-checked line by line with plain coordinate arithmetic (no tables)."""
import operator
import random
import time
from itertools import product


class Space:
    """F_q^m for prime q; element index = sum of digit_j * q^j (digit j = coordinate j)."""

    def __init__(self, q, m):
        self.q, self.m = q, m
        N = q ** m
        self.N = N
        self.dig = [tuple((x // q ** j) % q for j in range(m)) for x in range(N)]
        add = [[self.idx(tuple((a + b) % q for a, b in zip(self.dig[x], self.dig[u])))
                for u in range(N)] for x in range(N)]
        mul = [[self.idx(tuple((t * a) % q for a in self.dig[u])) for u in range(N)]
               for t in range(q)]
        # row[u][t][y] = index of y + t u (the point in slice t of the line with base y)
        self.row = [[[add[y][mul[t][u]] for y in range(N)] for t in range(q)]
                    for u in range(N)]

    def idx(self, d):
        q = self.q
        return sum(v * q ** j for j, v in enumerate(d))


def dvir_bases(sp):
    """Dvir's base points: coordinate -u_i^2 / 4 (q odd)."""
    q = sp.q
    inv4 = pow(4, q - 2, q)
    return [sp.idx(tuple((-c * c * inv4) % q for c in sp.dig[u])) for u in range(sp.N)]


def size_of(sp, X):
    q, N = sp.q, sp.N
    sl = [set() for _ in range(q)]
    for u in range(N):
        r = sp.row[u]
        for t in range(q):
            sl[t].add(r[t][X[u]])
    return sum(len(s) for s in sl), sl


def points_of(sp, X):
    _, sl = size_of(sp, X)
    return sorted([(t,) + sp.dig[e] for t in range(sp.q) for e in sl[t]])


def literal_ok(q, m, points):
    """Plain coordinate check, no tables: a full line {(t, x + t u)} for every u in F_q^m."""
    pts = set(tuple(p) for p in points)
    S0 = [p[1:] for p in pts if p[0] == 0]
    for u in product(range(q), repeat=m):
        if not any(all((t,) + tuple((x[j] + t * u[j]) % q for j in range(m)) in pts
                       for t in range(1, q)) for x in S0):
            return False
    return True


def lines_of(q, m, points):
    """For each u (in product order) the smallest base x in slice 0 whose line lies in the
    set, or None."""
    pts = set(tuple(p) for p in points)
    S0 = sorted(p[1:] for p in pts if p[0] == 0)
    out = {}
    for u in product(range(q), repeat=m):
        out[u] = None
        for x in S0:
            if all((t,) + tuple((x[j] + t * u[j]) % q for j in range(m)) in pts
                   for t in range(1, q)):
                out[u] = x
                break
    return out


# k46's 23-point almost Kakeya set in F_3^4 (points (t, x0, x1, x2)); proved minimum.
SET23 = ([(0,) + p for p in product((0, 1), repeat=3) if p != (1, 1, 1)] +
         [(1,) + tuple(int(c) for c in s) for s in
          ("000", "002", "012", "020", "100", "102", "120", "221")] +
         [(2,) + tuple(int(c) for c in s) for s in
          ("000", "002", "020", "112", "200", "202", "220", "221")])


def product23_bases(sp):
    """F_3^5 (m = 4): lines of the 23-point set times the lines of Dvir's plane F_3^2,
    base (x23(u0, u1, u2), -u3^2 mod 3)."""
    assert sp.q == 3 and sp.m == 4
    L = lines_of(3, 3, SET23)
    X = []
    for U in range(sp.N):
        d = sp.dig[U]
        x = L[d[:3]]
        X.append(sp.idx(tuple(x) + ((-d[3] * d[3]) % 3,)))
    return X


def tabu(sp, X0, rng, seconds, stall=None, kick=None, ten=None):
    q, N, row = sp.q, sp.N, sp.row
    stall = stall or 60 * N
    kick = kick or max(2, N // 10)
    tlo, thi = ten or (max(2, N // 10), max(4, N // 4))
    add = operator.add
    rq = range(q)
    BIG = 10 ** 9

    def counts(X):
        c = [[0] * N for _ in rq]
        for u in range(N):
            r = row[u]
            for t in rq:
                c[t][r[t][X[u]]] += 1
        return c

    X = list(X0)
    c = counts(X)
    size = q * N - sum(ct.count(0) for ct in c)
    start = size
    best, bestX, best_it = size, X[:], 0
    tabu_until = [0] * N
    it = since = kicks = forced = hits = 0
    deadline = time.time() + seconds
    while True:
        it += 1
        if (it & 15) == 0 and time.time() > deadline:
            break
        zero = [[1 if v == 0 else 0 for v in ct] for ct in c]
        bd = None
        cands = []
        for u in range(N):
            ru = row[u]
            xu = X[u]
            gain = 0
            for t in rq:
                if c[t][ru[t][xu]] == 1:
                    gain += 1
            cost = list(map(zero[0].__getitem__, ru[0]))
            for t in range(1, q):
                cost = list(map(add, cost, map(zero[t].__getitem__, ru[t])))
            cost[xu] = BIG
            mc = min(cost)
            d = mc - gain
            if tabu_until[u] > it and size + d >= best:
                continue
            if bd is None or d < bd:
                bd = d
                cands = [(u, y) for y in range(N) if cost[y] == mc]
            elif d == bd:
                cands.extend((u, y) for y in range(N) if cost[y] == mc)
        if cands:
            u, y = rng.choice(cands)
        else:
            forced += 1
            u = rng.randrange(N)
            y = rng.randrange(N - 1)
            if y >= X[u]:
                y += 1
        ru = row[u]
        xu = X[u]
        for t in rq:
            p = ru[t][xu]
            c[t][p] -= 1
            if c[t][p] == 0:
                size -= 1
            p = ru[t][y]
            if c[t][p] == 0:
                size += 1
            c[t][p] += 1
        X[u] = y
        tabu_until[u] = it + rng.randint(tlo, thi)
        if size < best:
            best, bestX, best_it, since, hits = size, X[:], it, 0, 1
        else:
            if size == best:
                hits += 1
            since += 1
            if since > stall:
                X = bestX[:]
                for _ in range(kick):
                    X[rng.randrange(N)] = rng.randrange(N)
                c = counts(X)
                size = q * N - sum(ct.count(0) for ct in c)
                tabu_until = [0] * N
                since = 0
                kicks += 1
    return best, bestX, {"start_size": start, "iterations": it, "best_at_iteration": best_it,
                         "kicks": kicks, "forced_moves": forced, "visits_at_best": hits}


def run(q, m, seconds_per_walk, n_random, seed=4049, dvir=True, prod23=False):
    """Tabu walks from Dvir's set (if dvir), from the 23-set product (if prod23, F_3^5 only)
    and from n_random random assignments; reports every walk and the best set."""
    sp = Space(q, m)
    rng = random.Random(seed * 1000 + 100 * q + m)
    dv = q * ((q + 1) // 2) ** m
    res = {"q": q, "m": m, "n": m + 1, "dvir": dv, "seed": seed, "walks": []}
    starts = []
    if dvir:
        starts.append(("dvir", dvir_bases(sp)))
    if prod23:
        starts.append(("product23", product23_bases(sp)))
    for i in range(n_random):
        starts.append(("random%d" % i, [rng.randrange(sp.N) for _ in range(sp.N)]))
    best_overall = None
    for name, X0 in starts:
        s0 = size_of(sp, X0)[0]
        b, bX, info = tabu(sp, X0, rng, seconds_per_walk)
        res["walks"].append({"start": name, "start_size_recount": s0, "best": b, **info})
        if best_overall is None or b < best_overall[0]:
            best_overall = (b, bX)
    b, bX = best_overall
    pts = points_of(sp, bX)
    res["best"] = b
    res["best_points"] = [list(p) for p in pts]
    res["best_size_literal"] = len(pts)
    res["best_literal_ok"] = literal_ok(q, m, pts)
    res["best_slice_sizes"] = [sum(1 for p in pts if p[0] == t) for t in range(q)]
    return res
