# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k48: local search for small almost Kakeya sets in F_q^(m+1) over prime fields q = 3, 5, 7.

An almost Kakeya set in F_q^(m+1) (Bukh-Chao, arXiv:2108.00074) holds a line in every
non-horizontal direction (1, u), u in F_q^m, i.e. a line {(t, x + t u) : t in F_q}.  Writing
S_t for the slice at height t, we pick one base point X[u] per direction and minimise
sum_t |S_t| with S_t = {X[u] + t u}.  Dvir's construction (base point with coordinates
-u_i^2 / 4) has q ((q + 1) / 2)^m points; over F_3 it is optimal in dimensions 2 and 3 and
not in dimension 4 (k45, k46).  Question: is it beaten in F_5^3, F_7^3, F_5^4?

A step removes one direction's line and puts it back where it adds the fewest new points
(ties at random), or with small probability anywhere; after a long stall the walk restarts
from its best assignment with a few lines moved at random.  This is a heuristic: it can find
sets, never prove that none smaller exists.  Every best set is re-checked line by line with
plain coordinate arithmetic (no tables)."""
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
        self.add = [[self.idx(tuple((a + b) % q for a, b in zip(self.dig[x], self.dig[u])))
                     for u in range(N)] for x in range(N)]
        self.mul = [[self.idx(tuple((t * a) % q for a in self.dig[u])) for u in range(N)]
                    for t in range(q)]
        # row[u][t][y] = index of y + t u (the point of the line with base y in slice t)
        self.row = [[[self.add[y][self.mul[t][u]] for y in range(N)] for t in range(q)]
                    for u in range(N)]

    def idx(self, d):
        q = self.q
        return sum(v * q ** j for j, v in enumerate(d))


def dvir_bases(sp):
    """Dvir's base points: coordinate -u_i^2 / 4 (q odd); the line meets slice t in
    t^2 - (t - u_i/2)^2, a set of (q + 1)/2 values per coordinate."""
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


def walk(sp, X0, rng, seconds, noise=0.02, stall=None, kick=None):
    q, N, row = sp.q, sp.N, sp.row
    stall = stall or 40 * N
    kick = kick or max(2, N // 12)
    X = list(X0)

    def counts(X):
        c = [[0] * N for _ in range(q)]
        for u in range(N):
            r = row[u]
            for t in range(q):
                c[t][r[t][X[u]]] += 1
        return c

    def total(c):
        return q * N - sum(ct.count(0) for ct in c)

    c = counts(X)
    size = total(c)
    best, bestX = size, X[:]
    since = steps = restarts = 0
    deadline = time.time() + seconds
    rng_q = range(q)
    while True:
        steps += 1
        if (steps & 255) == 0 and time.time() > deadline:
            break
        u = rng.randrange(N)
        r = row[u]
        x = X[u]
        for t in rng_q:
            p = r[t][x]
            c[t][p] -= 1
            if c[t][p] == 0:
                size -= 1
        if rng.random() < noise:
            y = rng.randrange(N)
        else:
            z = [[1 if v == 0 else 0 for v in c[t]] for t in rng_q]
            cost = [0] * N
            for t in rng_q:
                zt, rt = z[t], r[t]
                for yy in range(N):
                    if zt[rt[yy]]:
                        cost[yy] += 1
            bc = min(cost)
            y = rng.choice([yy for yy in range(N) if cost[yy] == bc])
        for t in rng_q:
            p = r[t][y]
            if c[t][p] == 0:
                size += 1
            c[t][p] += 1
        X[u] = y
        if size < best:
            best, bestX, since = size, X[:], 0
        else:
            since += 1
            if since > stall:
                X = bestX[:]
                for _ in range(kick):
                    X[rng.randrange(N)] = rng.randrange(N)
                c = counts(X)
                size = total(c)
                since = 0
                restarts += 1
    return best, bestX, {"steps": steps, "restarts": restarts}


def run(q, m, seconds_per_walk, n_random, seed=2048):
    """Walks from Dvir's set and from n_random random assignments; reports every walk and
    the best set (points, slice sizes, literal check)."""
    sp = Space(q, m)
    rng = random.Random(seed + 100 * q + m)
    dvir = q * ((q + 1) // 2) ** m
    res = {"q": q, "m": m, "n": m + 1, "dvir": dvir, "walks": []}
    X0 = dvir_bases(sp)
    s0 = size_of(sp, X0)[0]
    b, bX, info = walk(sp, X0, rng, seconds_per_walk)
    res["walks"].append({"start": "dvir", "start_size": s0, "best": b, **info})
    best_overall = (b, bX)
    for i in range(n_random):
        X0 = [rng.randrange(sp.N) for _ in range(sp.N)]
        s0 = size_of(sp, X0)[0]
        b, bX, info = walk(sp, X0, rng, seconds_per_walk)
        res["walks"].append({"start": "random%d" % i, "start_size": s0, "best": b, **info})
        if b < best_overall[0]:
            best_overall = (b, bX)
    b, bX = best_overall
    pts = points_of(sp, bX)
    res["best"] = b
    res["best_points"] = [list(p) for p in pts]
    res["best_size_literal"] = len(pts)
    res["best_literal_ok"] = literal_ok(q, m, pts)
    res["best_slice_sizes"] = [sum(1 for p in pts if p[0] == t) for t in range(q)]
    return res
