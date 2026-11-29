# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k46: the exact minimum size of an almost Kakeya set in F_3^(m+1), over all sets.

Over F_3 a line {(t, x + t u) : t in F_3} has slices x, x + u, x - u, and these three points
add up to 0.  So S = A x {0} u B x {1} u C x {2} is almost Kakeya (holds a line in every
direction (1, u), Bukh-Chao arXiv:2108.00074) exactly when
    for every u in F_3^m there are a in A, b in B, c in C with a + b + c = 0 and b - a = u.
(For such a triple c = -a - b = a - u.)  This is the slice form of the F_3 Kakeya problem
(Polymath Kakeya wiki).  Symmetries of the condition:
  * any permutation of (A, B, C): a + b + c = 0 is symmetric and the differences b - a,
    c - a, c - b of one triple are u, -u, u, so "every difference occurs" is unchanged;
  * (A, B, C) -> (L A + al, L B + be, L C + ga) with L in GL(m, 3) and al + be + ga = 0.
Hence for a smallest set we may assume |A| <= |B| <= |C|, A is an orbit representative of
|A|-subsets under AGL(m, 3) (we take representatives containing 0), and B (moved freely by be)
contains 0 and is the smallest bit mask among its translates that contain 0.  Then C must
meet every family F_u = {a - u : a in A, a + u in B}; the least such C is found by an exact
branch and bound for minimum hitting sets.  A total <= T forces a <= b <= (T - a) / 2 and
a b >= 3^m (each u needs its own pair (a, b)).  The bound T is lowered whenever a set is
found, so a complete run returns the exact minimum if it is <= T, and otherwise proves that
no almost Kakeya set has <= T points."""
import time
from itertools import combinations


def bits(mask):
    out, i = [], 0
    while mask:
        if mask & 1:
            out.append(i)
        mask >>= 1
        i += 1
    return out


def popcount(x):
    return bin(x).count("1")


class Cube:
    """F_3^m coded 0 .. 3^m - 1, coordinate j = base-3 digit j."""

    def __init__(self, m):
        self.m = m
        N = 3 ** m
        self.N = N
        self.co = [tuple((x // 3 ** j) % 3 for j in range(m)) for x in range(N)]
        self.idx = {c: i for i, c in enumerate(self.co)}
        co, idx = self.co, self.idx
        self.add = [[idx[tuple((a + b) % 3 for a, b in zip(co[x], co[y]))] for y in range(N)]
                    for x in range(N)]
        self.sub = [[idx[tuple((a - b) % 3 for a, b in zip(co[x], co[y]))] for y in range(N)]
                    for x in range(N)]

    def linear(self, M):
        m = self.m
        return [self.idx[tuple(sum(M[i][j] * c[j] for j in range(m)) % 3 for i in range(m))]
                for c in self.co]

    def gl_generators(self):
        m = self.m

        def ident():
            return [[1 if i == j else 0 for j in range(m)] for i in range(m)]

        gens = []
        D = ident()
        D[0][0] = 2
        gens.append(self.linear(D))
        if m >= 2:
            E = ident()
            E[0][1] = 1
            gens.append(self.linear(E))
            gens.append(self.linear([[1 if j == (i + 1) % m else 0 for j in range(m)]
                                     for i in range(m)]))
            Sw = ident()
            Sw[0][0] = Sw[1][1] = 0
            Sw[0][1] = Sw[1][0] = 1
            gens.append(self.linear(Sw))
        ident_perm = list(range(self.N))
        return [g for g in gens if g != ident_perm]


def reps_with_zero(cube, k, gens):
    """One representative (containing 0) of each AGL(m, 3)-orbit of k-subsets.
    If h = translation o L maps S to a set containing 0, then h(S) = L(S - s) for some s in S,
    so the 0-containing members of an orbit are connected by 'S -> S - s' and GL generators."""
    N, sub = cube.N, cube.sub
    seen, reps = set(), []
    sizes = []
    for rest in combinations(range(1, N), k - 1):
        S = 1
        for x in rest:
            S |= 1 << x
        if S in seen:
            continue
        reps.append(S)
        seen.add(S)
        stack = [S]
        cnt = 1
        while stack:
            T = stack.pop()
            els = bits(T)
            nbrs = []
            for g in gens:
                U = 0
                for e in els:
                    U |= 1 << g[e]
                nbrs.append(U)
            for s in els:
                if s:
                    U = 0
                    for e in els:
                        U |= 1 << sub[e][s]
                    nbrs.append(U)
            for U in nbrs:
                if U not in seen:
                    seen.add(U)
                    stack.append(U)
                    cnt += 1
        sizes.append(cnt)
    return reps, sizes


def min_hitting(fams, cmax):
    """Least set meeting every mask in fams, if one has <= cmax elements: (size, mask) or None."""
    fams = sorted(set(fams), key=popcount)
    best = [cmax + 1, None]

    def go(chosen, k, unhit):
        if not unhit:
            if k < best[0]:
                best[0], best[1] = k, chosen
            return
        used = cnt = 0
        for f in unhit:
            if not f & used:
                used |= f
                cnt += 1
        if k + cnt >= best[0]:
            return
        x = unhit[0]
        while x:
            low = x & -x
            x ^= low
            go(chosen | low, k + 1, [g for g in unhit if not g & low])

    go(0, 0, fams)
    if best[1] is None:
        return None
    return best[0], best[1]


def build_points(cube, A, B, C):
    return ({(0,) + cube.co[x] for x in bits(A)} | {(1,) + cube.co[x] for x in bits(B)} |
            {(2,) + cube.co[x] for x in bits(C)})


def literal_check(m, pts):
    """Plain check, no tables: for each u in F_3^m some x has (t, x + t u) in pts, t = 0, 1, 2."""
    from itertools import product
    pts = set(pts)
    for u in product(range(3), repeat=m):
        if not any(all((t,) + tuple((x[j] + t * u[j]) % 3 for j in range(m)) in pts
                       for t in range(3))
                   for x in product(range(3), repeat=m)):
            return False
    return True


def dvir_set(m):
    """Dvir's almost Kakeya set {(t, u^2 + t u)} (coordinatewise squares), size 3 * 2^m."""
    from itertools import product
    return {(t,) + tuple((c * c + t * c) % 3 for c in u)
            for t in range(3) for u in product(range(3), repeat=m)}


def bukh_chao(m):
    return -(-(3 ** (2 * m + 1)) // (5 ** m))


def search(m, T, a_values=None, max_seconds=500.0):
    """Exact search over all almost Kakeya sets in F_3^(m+1) with at most T points,
    restricted to smallest-slice sizes a in a_values (all if None)."""
    t0 = time.time()
    cube = Cube(m)
    N, add, sub = cube.N, cube.add, cube.sub
    gens = cube.gl_generators()
    best = T + 1
    found = None
    st = {"reps": {}, "orbit_sizes": {}, "b_tested": 0, "covers": 0, "canonical": 0,
          "hit_calls": 0, "found_sequence": [], "pairs_done": []}
    complete = True
    tick = 0
    for a in range(1, T // 3 + 1):
        if a_values is not None and a not in a_values:
            continue
        if 3 * a > best - 1:
            break
        b_lo = max(a, -(-N // a))
        if a + 2 * b_lo > best - 1:
            continue
        reps, sizes = reps_with_zero(cube, a, gens)
        st["reps"][str(a)] = len(reps)
        st["orbit_sizes"][str(a)] = sizes
        for ri, A in enumerate(reps):
            Ael = bits(A)
            need = []
            for u in range(N):
                mk = 0
                for x in Ael:
                    mk |= 1 << add[x][u]
                need.append(mk)
            b = b_lo
            while a + 2 * b <= best - 1 and complete:
                for rest in combinations(range(1, N), b - 1):
                    st["b_tested"] += 1
                    tick += 1
                    if tick >= 4096:
                        tick = 0
                        if time.time() - t0 > max_seconds:
                            complete = False
                            break
                    Bm = 1
                    for x in rest:
                        Bm |= 1 << x
                    bad = False
                    for mk in need:
                        if not mk & Bm:
                            bad = True
                            break
                    if bad:
                        continue
                    st["covers"] += 1
                    canon = True
                    for y in rest:
                        U = 1 << sub[0][y]
                        for e in rest:
                            U |= 1 << sub[e][y]
                        if U < Bm:
                            canon = False
                            break
                    if not canon:
                        continue
                    st["canonical"] += 1
                    cmax = best - 1 - a - b
                    if cmax < b:
                        break
                    fams = []
                    for u in range(N):
                        f = 0
                        for x in Ael:
                            if (Bm >> add[x][u]) & 1:
                                f |= 1 << sub[x][u]
                        fams.append(f)
                    st["hit_calls"] += 1
                    res = min_hitting(fams, cmax)
                    if res is not None:
                        best = a + b + res[0]
                        found = (A, Bm, res[1])
                        st["found_sequence"].append(best)
                if complete:
                    st["pairs_done"].append([a, ri, b])
                b += 1
            if not complete:
                break
        if not complete:
            break
    out = {"m": m, "n": m + 1, "T": T, "a_values": sorted(a_values) if a_values else None,
           "complete": complete, "seconds": round(time.time() - t0, 1), "stats": st}
    if found is None:
        out["best_found"] = None
        out["statement"] = ("no almost Kakeya set in F_3^%d with at most %d points%s" % (
            m + 1, T, "" if a_values is None else " whose smallest slice has size in %s"
            % sorted(a_values))) if complete else "incomplete"
    else:
        A, Bm, Cm = found
        pts = build_points(cube, A, Bm, Cm)
        out["best_found"] = best
        out["slice_sizes"] = [popcount(A), popcount(Bm), popcount(Cm)]
        out["literal_size"] = len(pts)
        out["literal_ok"] = literal_check(m, pts)
        out["points"] = sorted(list(p) for p in pts)
    out["minimum"] = out["best_found"] if (complete and a_values is None) else None
    return out
