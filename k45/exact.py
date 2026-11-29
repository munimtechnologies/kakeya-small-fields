# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k45: the exact minimum size of an almost Kakeya set in F_q^(m+1), over ALL sets.

An almost Kakeya set S in F_q^(m+1) contains a line {(t, b + t u) : t in F_q} for every
u in F_q^m (Bukh-Chao, arXiv:2108.00074, Sec. 3).  Write S_t for the slice at first
coordinate t.  Symmetries that keep "almost Kakeya" and the multiset of slice sizes:
  (i)   relabelling t -> lam t + s (AGL(1, q), 2-transitive on F_q);
  (ii)  (t, x) -> (t^sigma, A x^sigma + c) with A in GL(m, q), sigma a field automorphism;
  (iii) the shear (t, x) -> (t, x + t w).
By (i) the two smallest slices sit at t = 0 and t = 1, so a0 = |S_0| <= a1 = |S_1| <= |S_t|.
By (ii) S_0 is an orbit representative under A Gamma L(m, q) (this fixes the labels 0 and 1).
By (iii), which fixes S_0 and translates S_1, S_1 is the smallest of its translates (as a
bit mask).  Every pair of slices covers all differences: S_1 - S_0 = F_q^m.
Given S_0 and S_1, a minimal set is fixed by choosing for each direction u a point
b(u) in B_u = {b in S_0 : b + u in S_1}; the other slices are {b(u) + t u}.  A branch and
bound over these choices finds the least total.  The global bound is tightened whenever a
smaller set is found, so the search returns the exact minimum if it is <= T.
"""
import time
from itertools import combinations, product

MUL4 = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
PRIM = {2: 1, 3: 2, 4: 2, 5: 2, 7: 3}


def field(q):
    if q in (2, 3, 5, 7):
        add = [[(a + b) % q for b in range(q)] for a in range(q)]
        mul = [[(a * b) % q for b in range(q)] for a in range(q)]
        frob = list(range(q))
    elif q == 4:
        add = [[a ^ b for b in range(4)] for a in range(4)]
        mul = [row[:] for row in MUL4]
        frob = [0, 1, 3, 2]
    else:
        raise ValueError("q must be 2, 3, 4, 5 or 7")
    return add, mul, frob


def bits(mask):
    out, i = [], 0
    while mask:
        if mask & 1:
            out.append(i)
        mask >>= 1
        i += 1
    return out


class Space:
    """F_q^m coded as 0 .. q^m - 1 (coordinate j is digit j in base q)."""

    def __init__(self, q, m):
        self.q, self.m = q, m
        self.add, self.mul, self.frob = field(q)
        N = q ** m
        self.N = N
        self.coords = [tuple((u // q ** j) % q for j in range(m)) for u in range(N)]
        self.index = {c: u for u, c in enumerate(self.coords)}
        add, mul = self.add, self.mul
        self.vadd = [[self.index[tuple(add[a][b] for a, b in zip(self.coords[x], self.coords[y]))]
                      for y in range(N)] for x in range(N)]
        self.smul = [[self.index[tuple(mul[t][a] for a in self.coords[u])] for u in range(N)]
                     for t in range(q)]
        # lp[t][b][u] = b + t u
        self.lp = [[[self.vadd[b][self.smul[t][u]] for u in range(N)] for b in range(N)]
                   for t in range(q)]

    def linear(self, M):
        q, m, add, mul = self.q, self.m, self.add, self.mul
        out = []
        for u in range(self.N):
            c = self.coords[u]
            v = []
            for i in range(m):
                s = 0
                for j in range(m):
                    s = add[s][mul[M[i][j]][c[j]]]
                v.append(s)
            out.append(self.index[tuple(v)])
        return out

    def generators(self):
        """Permutations of F_q^m generating A Gamma L(m, q)."""
        q, m, N = self.q, self.m, self.N
        gens = []
        for j in range(m):
            for t in range(1, q):
                e = [0] * m
                e[j] = t
                w = self.index[tuple(e)]
                gens.append([self.vadd[x][w] for x in range(N)])

        def ident():
            return [[1 if i == j else 0 for j in range(m)] for i in range(m)]

        D = ident()
        D[0][0] = PRIM[q]
        gens.append(self.linear(D))
        if m >= 2:
            E = ident()
            E[0][1] = 1
            gens.append(self.linear(E))
            P = [[1 if j == (i + 1) % m else 0 for j in range(m)] for i in range(m)]
            gens.append(self.linear(P))
        if m >= 3:
            Sw = ident()
            Sw[0][0] = Sw[1][1] = 0
            Sw[0][1] = Sw[1][0] = 1
            gens.append(self.linear(Sw))
        if q == 4:
            gens.append([self.index[tuple(self.frob[a] for a in self.coords[u])] for u in range(N)])
        return [g for g in gens if g != list(range(N))]


def orbit_reps(N, k, gens):
    seen, reps = set(), []
    for c in combinations(range(N), k):
        S = 0
        for x in c:
            S |= 1 << x
        if S in seen:
            continue
        reps.append(S)
        seen.add(S)
        stack = [S]
        while stack:
            T = stack.pop()
            els = bits(T)
            for g in gens:
                U = 0
                for e in els:
                    U |= 1 << g[e]
                if U not in seen:
                    seen.add(U)
                    stack.append(U)
    return reps


def points_of(sp, S0, S1, choice):
    """The almost Kakeya set built from slices S0, S1 and the chosen b(u) (dict u -> b)."""
    pts = {(0, x) for x in bits(S0)} | {(1, x) for x in bits(S1)}
    for u, b in choice.items():
        for t in range(2, sp.q):
            pts.add((t, sp.lp[t][b][u]))
    return pts


def is_almost_kakeya(sp, pts):
    q, N, lp = sp.q, sp.N, sp.lp
    for u in range(N):
        if not any(all((t, lp[t][b][u]) in pts for t in range(q)) for b in range(N)):
            return False
    return True


def inner(sp, els0, S1, a1, budget, stats):
    """Least sum of |S_t| over t >= 2 (at most budget), or None.  Returns (value, choice)."""
    q, N, lp = sp.q, sp.N, sp.lp
    ts = list(range(2, q))
    nt = len(ts)
    dirs = []
    for u in range(N):
        opts = [(b, tuple(1 << lp[t][b][u] for t in ts)) for b in els0 if (S1 >> lp[1][b][u]) & 1]
        if not opts:
            return None
        dirs.append((u, opts))
    if nt == 0:
        return 0, {u: opts[0][0] for u, opts in dirs}
    if nt * a1 > budget:
        return None
    dirs.sort(key=lambda d: len(d[1]))
    best = [budget + 1, None]
    chosen = [0] * N
    nd = len(dirs)

    def dfs(i, masks):
        stats["nodes"] += 1
        if i == nd:
            r = sum(mk.bit_count() for mk in masks)
            if r < best[0]:
                best[0] = r
                best[1] = {dirs[k][0]: chosen[k] for k in range(nd)}
            return
        opts = dirs[i][1]
        cand = []
        for b, ob in opts:
            nm = tuple(masks[j] | ob[j] for j in range(nt))
            lb = 0
            for mk in nm:
                c = mk.bit_count()
                lb += c if c > a1 else a1
            if lb < best[0]:
                cand.append((lb, b, nm))
        cand.sort(key=lambda x: x[0])
        for lb, b, nm in cand:
            if lb >= best[0]:
                break
            chosen[i] = b
            dfs(i + 1, nm)

    dfs(0, tuple(0 for _ in ts))
    if best[1] is None:
        return None
    return best[0], best[1]


def exact_min(q, m, T, max_seconds=300.0):
    """Exact minimum of |S| over almost Kakeya S in F_q^(m+1) if it is <= T."""
    T0 = time.time()
    sp = Space(q, m)
    N = sp.N
    gens = sp.generators()
    lp = sp.lp
    trans = [[sp.vadd[x][w] for x in range(N)] for w in range(N)]
    best = [T + 1, None]
    stats = {"reps": {}, "s1_tested": 0, "covers": 0, "canonical_covers": 0, "nodes": 0,
             "found_sequence": []}
    complete = True
    for a0 in range(1, T // q + 1):
        if a0 > (best[0] - 1) // q:
            break
        reps = orbit_reps(N, a0, gens)
        stats["reps"][str(a0)] = len(reps)
        a1_lo = max(a0, -(-N // a0))
        for S0 in reps:
            els0 = bits(S0)
            cov = []
            for u in range(N):
                M = 0
                for b in els0:
                    M |= 1 << lp[1][b][u]
                cov.append(M)
            a1 = a1_lo
            while a1 <= (best[0] - 1 - a0) // (q - 1):
                for c in combinations(range(N), a1):
                    stats["s1_tested"] += 1
                    S1 = 0
                    for x in c:
                        S1 |= 1 << x
                    ok = True
                    for M in cov:
                        if not M & S1:
                            ok = False
                            break
                    if not ok:
                        continue
                    stats["covers"] += 1
                    canon = True
                    for w in range(1, N):
                        tw = trans[w]
                        U = 0
                        for x in c:
                            U |= 1 << tw[x]
                        if U < S1:
                            canon = False
                            break
                    if not canon:
                        continue
                    stats["canonical_covers"] += 1
                    budget = best[0] - 1 - a0 - a1
                    if budget < 0:
                        break
                    res = inner(sp, els0, S1, a1, budget, stats)
                    if res is not None:
                        best = [a0 + a1 + res[0], (S0, S1, res[1])]
                        stats["found_sequence"].append(best[0])
                    if time.time() - T0 > max_seconds:
                        complete = False
                        break
                if not complete:
                    break
                a1 += 1
            if not complete:
                break
        if not complete:
            break
    out = {"q": q, "m": m, "n": m + 1, "T": T, "complete": complete,
           "seconds": round(time.time() - T0, 1), "stats": stats}
    if best[1] is None:
        out["minimum"] = None
        out["statement"] = "no almost Kakeya set with at most %d points" % T if complete else "incomplete"
    else:
        S0, S1, choice = best[1]
        pts = points_of(sp, S0, S1, choice)
        out["minimum"] = best[0] if complete else None
        out["best_found"] = best[0]
        out["best_points"] = sorted([t, list(sp.coords[x])] for t, x in pts)
        out["best_size_literal"] = len(pts)
        out["best_is_almost_kakeya"] = is_almost_kakeya(sp, pts)
        out["best_slice_sizes"] = [sum(1 for t, _ in pts if t == s) for s in range(q)]
    return out


def brute_min(q, m):
    """min over all maps p with p(0) = 0 of sum_t |Im(p + t I)| (translation makes p(0) = 0
    harmless).  Only for tiny cases."""
    sp = Space(q, m)
    N, lp = sp.N, sp.lp
    best = None
    for rest in product(range(N), repeat=N - 1):
        p = (0,) + rest
        s = 0
        for t in range(q):
            row = lp[t]
            s += len({row[p[u]][u] for u in range(N)})
            if best is not None and s >= best:
                break
        if best is None or s < best:
            best = s
    return best


def construction(q, m):
    """Known almost Kakeya sets: p(u)_j = u_j^2 + s_j u_j (s_j distinct, q even) or u_j^2 (q odd).
    Sizes (q + m)(q/2)^m and q((q+1)/2)^m."""
    sp = Space(q, m)
    mul, add = sp.mul, sp.add
    p = []
    for u in range(sp.N):
        c = sp.coords[u]
        if q % 2 == 0:
            v = tuple(add[mul[x][x]][mul[j][x]] for j, x in enumerate(c))
        else:
            v = tuple(mul[x][x] for x in c)
        p.append(sp.index[v])
    pts = {(t, sp.lp[t][p[u]][u]) for t in range(q) for u in range(sp.N)}
    return len(pts), is_almost_kakeya(sp, pts)


def bukh_chao(q, m):
    return -(-(q ** (2 * m + 1)) // ((2 * q - 1) ** m))
