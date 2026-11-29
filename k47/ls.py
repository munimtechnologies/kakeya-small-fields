# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k47: local search for small almost Kakeya sets in F_3^(m+1), m = 3..6.

An almost Kakeya set in F_3^(m+1) needs, for every u in F_3^m, a line
{(0, x), (1, x + u), (2, x + 2u)}.  We choose one base point X[u] per direction and minimise
|A| + |B| + |C|, A = {X[u]}, B = {X[u] + u}, C = {X[u] + 2u}.  A step removes one direction's
line and puts it back where it adds the fewest new points (ties at random), or, with small
probability, anywhere; after many steps without improvement the walk restarts from its best
assignment with some lines moved at random.

Starts: random, or products of known sets.  Over F_3 the slice triples multiply:
(A x A', B x B', C x C') is almost Kakeya in F_3^(m+m') when both factors are, and the slices
of one factor may be permuted first.  Known factors: Dvir's slices in F_3^k (2^k points each)
and the 23-point set in F_3^4 (k46, slices 7, 8, 8).  This is a heuristic: it can find sets,
never prove that none smaller exists."""
import random
import time
from itertools import product

# k46's 23-point almost Kakeya set in F_3^4, points (t, x1, x2, x3) (k46/results/tri-c-v1.json)
SET23 = [(0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 0, 1, 1), (0, 1, 0, 0), (0, 1, 0, 1),
         (0, 1, 1, 0), (1, 0, 0, 0), (1, 0, 0, 2), (1, 0, 1, 2), (1, 0, 2, 0), (1, 1, 0, 0),
         (1, 1, 0, 2), (1, 1, 2, 0), (1, 2, 2, 1), (2, 0, 0, 0), (2, 0, 0, 2), (2, 0, 2, 0),
         (2, 1, 1, 2), (2, 2, 0, 0), (2, 2, 0, 2), (2, 2, 2, 0), (2, 2, 2, 1)]


class Space:
    """F_3^m, element index = sum of digit_j * 3^j (digit j = coordinate j)."""

    def __init__(self, m):
        self.m = m
        N = 3 ** m
        self.N = N
        self.dig = [tuple((x // 3 ** j) % 3 for j in range(m)) for x in range(N)]
        self.add = [[self.idx(tuple((a + b) % 3 for a, b in zip(self.dig[x], self.dig[u])))
                     for u in range(N)] for x in range(N)]
        self.two = [self.idx(tuple((2 * a) % 3 for a in self.dig[u])) for u in range(N)]

    def idx(self, d):
        return sum(v * 3 ** j for j, v in enumerate(d))


def slices_of_points(points):
    """Index sets of the three slices of a point list (t, x1, ..., xm)."""
    out = [set(), set(), set()]
    for p in points:
        out[p[0]].add(sum(v * 3 ** j for j, v in enumerate(p[1:])))
    return out


def dvir_slices(k):
    out = [set(), set(), set()]
    for u in product(range(3), repeat=k):
        for t in range(3):
            out[t].add(sum(((c * c + t * c) % 3) * 3 ** j for j, c in enumerate(u)))
    return out


def times(S1, S2, N1):
    return {a + N1 * b for a in S1 for b in S2}


def lines_of(sp, A, B, C):
    """One base point per direction for slices (A, B, C), or None if some direction fails."""
    X = []
    for u in range(sp.N):
        tu = sp.two[u]
        x = next((x for x in sorted(A) if sp.add[x][u] in B and sp.add[x][tu] in C), None)
        if x is None:
            return None
        X.append(x)
    return X


def size_of(sp, X):
    A = set(X)
    B = {sp.add[X[u]][u] for u in range(sp.N)}
    C = {sp.add[X[u]][sp.two[u]] for u in range(sp.N)}
    return len(A) + len(B) + len(C), (A, B, C)


def literal_ok(m, points):
    """Plain coordinate check, no tables: a line in every direction (1, u)."""
    pts = set(points)
    S0 = [p[1:] for p in pts if p[0] == 0]
    for u in product(range(3), repeat=m):
        if not any((1,) + tuple((x[j] + u[j]) % 3 for j in range(m)) in pts and
                   (2,) + tuple((x[j] + 2 * u[j]) % 3 for j in range(m)) in pts for x in S0):
            return False
    return True


def points_of(sp, X):
    _, (A, B, C) = size_of(sp, X)
    return sorted([(t,) + sp.dig[e] for t, S in ((0, A), (1, B), (2, C)) for e in S])


def walk(sp, X0, rng, seconds, noise=0.02, stall=None, kick=None):
    N, add, two = sp.N, sp.add, sp.two
    stall = stall or 40 * N
    kick = kick or max(2, N // 12)
    X = list(X0)

    def counts(X):
        c0, c1, c2 = [0] * N, [0] * N, [0] * N
        for u in range(N):
            x = X[u]
            c0[x] += 1
            c1[add[x][u]] += 1
            c2[add[x][two[u]]] += 1
        return c0, c1, c2

    c0, c1, c2 = counts(X)
    size = 3 * N - c0.count(0) - c1.count(0) - c2.count(0)
    best, bestX = size, X[:]
    since = 0
    steps = 0
    restarts = 0
    deadline = time.time() + seconds
    while True:
        steps += 1
        if (steps & 511) == 0 and time.time() > deadline:
            break
        u = rng.randrange(N)
        rB, rC = add[u], add[two[u]]
        x = X[u]
        p1, p2 = rB[x], rC[x]
        c0[x] -= 1
        c1[p1] -= 1
        c2[p2] -= 1
        size -= (c0[x] == 0) + (c1[p1] == 0) + (c2[p2] == 0)
        if rng.random() < noise:
            y = rng.randrange(N)
        else:
            bc, cands = 4, []
            for y in range(N):
                c = (c0[y] == 0) + (c1[rB[y]] == 0) + (c2[rC[y]] == 0)
                if c < bc:
                    bc, cands = c, [y]
                elif c == bc:
                    cands.append(y)
            y = rng.choice(cands)
        q1, q2 = rB[y], rC[y]
        size += (c0[y] == 0) + (c1[q1] == 0) + (c2[q2] == 0)
        c0[y] += 1
        c1[q1] += 1
        c2[q2] += 1
        X[u] = y
        if size < best:
            best, bestX, since = size, X[:], 0
        else:
            since += 1
            if since > stall:
                X = bestX[:]
                for _ in range(kick):
                    X[rng.randrange(N)] = rng.randrange(N)
                c0, c1, c2 = counts(X)
                size = 3 * N - c0.count(0) - c1.count(0) - c2.count(0)
                since = 0
                restarts += 1
    return best, bestX, {"steps": steps, "restarts": restarts}


def starts_for(m):
    """Named product starts for F_3^(m+1) (slice triples, already checked by lines_of)."""
    S = slices_of_points(SET23)
    out = {}
    if m == 3:
        out["set23"] = S
        out["dvir"] = dvir_slices(3)
    elif m >= 4:
        k = m - 3
        D = dvir_slices(k)
        out["set23_x_dvir%d" % k] = [times(S[t], D[t], 27) for t in range(3)]
        out["dvir"] = dvir_slices(m)
        if m == 6:
            P = [S[1], S[0], S[2]]
            out["set23_x_set23perm"] = [times(S[t], P[t], 27) for t in range(3)]
    return out


def run(m, seconds_per_walk, n_random, seed=2026):
    sp = Space(m)
    rng = random.Random(seed + m)
    res = {"m": m, "n": m + 1, "dvir": 3 * 2 ** m, "walks": []}
    best_overall = None
    for name, (A, B, C) in starts_for(m).items():
        X0 = lines_of(sp, A, B, C)
        rec = {"start": name, "start_valid": X0 is not None}
        if X0 is not None:
            rec["start_size"] = size_of(sp, X0)[0]
            b, bX, info = walk(sp, X0, rng, seconds_per_walk)
            rec.update({"best": b, **info})
            if best_overall is None or b < best_overall[0]:
                best_overall = (b, bX)
        res["walks"].append(rec)
    for i in range(n_random):
        X0 = [rng.randrange(sp.N) for _ in range(sp.N)]
        b, bX, info = walk(sp, X0, rng, seconds_per_walk)
        res["walks"].append({"start": "random%d" % i, "best": b, **info})
        if best_overall is None or b < best_overall[0]:
            best_overall = (b, bX)
    b, bX = best_overall
    pts = points_of(sp, bX)
    res["best"] = b
    res["best_points"] = [list(p) for p in pts]
    res["best_size_literal"] = len(pts)
    res["best_literal_ok"] = literal_ok(m, pts)
    res["best_slice_sizes"] = [sum(1 for p in pts if p[0] == t) for t in range(3)]
    return res
