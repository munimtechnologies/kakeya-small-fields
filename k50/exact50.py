# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k50: exact search for small almost Kakeya sets in F_q^(m+1), q an odd prime.

A set K in F_q^(m+1) is almost Kakeya (Bukh-Chao, arXiv:2108.00074) if it holds a line
{(t, x + t u) : t in F_q} for every u in F_q^m.  Write S_t = {x : (t, x) in K} (slices).

Reductions (each maps almost Kakeya sets to almost Kakeya sets of the same size):
  * slice relabelling t -> al t + be (al != 0): the line {(t, x + t u)} becomes
    {(s, x + be u + s al u)}.  AGL(1, q) is sharply 2-transitive on F_q, so any two slices can
    be moved to positions 0 and 1.  Hence a smallest set may be assumed to have
    |S_0| <= |S_1| <= |S_t| for every t >= 2.
  * (t, x) -> (t, L x + p + t w), L in GL(m, q): S_0 -> L S_0 + p (all of AGL(m, q)) and
    S_1 -> L S_1 + p + w.  So S_0 = A may be taken as one representative (containing 0) of
    each AGL(m, q)-orbit, and S_1 = B, moved freely by w, as the smallest bit mask among its
    translates that contain 0.
Given A and B, the line for u must pass through some x in A with x + u in B (the line is
fixed by its points in slices 0 and 1), so B meets every translate A + u, and each u has the
candidates P_u = {x in A : x + u in B}.  The line for u then puts x + t u into S_t (t >= 2).
best_rest() finds, by exact branch and bound, the least |S_2| + ... + |S_(q-1)| over all
choices, if it is within budget.  Bounds used (all valid for sets of the reduced form):
  * every slice S_t (t >= 2) has at least |B| points;
  * for each t, remaining directions u whose candidate points {x + t u : x in P_u} miss the
    current S_t and are pairwise disjoint each need their own new point of S_t;
  * a candidate that adds no new point is taken without branching (it is never worse).
A total of at most T forces q |A| <= T and |A| + (q - 1) |B| <= T, and |A| |B| >= q^m (each u
needs its own pair).  T is lowered whenever a set is found, so a complete run returns the
exact minimum if it is <= T, and otherwise proves that no almost Kakeya set has <= T points
(or, with a_values, none whose smallest slice has a size in a_values)."""
import time
from itertools import combinations, product


class Timeout(Exception):
    pass


def popcount(x):
    return bin(x).count("1")


def bits(mask):
    out, i = [], 0
    while mask:
        if mask & 1:
            out.append(i)
        mask >>= 1
        i += 1
    return out


def primitive_root(q):
    for g in range(2, q):
        x, k = g, 1
        while x != 1:
            x = x * g % q
            k += 1
        if k == q - 1:
            return g
    return 1


class Space:
    """F_q^m coded 0 .. q^m - 1, coordinate j = base-q digit j."""

    def __init__(self, q, m):
        self.q, self.m = q, m
        N = q ** m
        self.N = N
        self.co = [tuple((x // q ** j) % q for j in range(m)) for x in range(N)]
        self.idx = {c: i for i, c in enumerate(self.co)}
        co, idx = self.co, self.idx
        self.add = [[idx[tuple((a + b) % q for a, b in zip(co[x], co[y]))] for y in range(N)]
                    for x in range(N)]
        self.sub = [[idx[tuple((a - b) % q for a, b in zip(co[x], co[y]))] for y in range(N)]
                    for x in range(N)]
        self.smul = [[idx[tuple((s * a) % q for a in co[x])] for x in range(N)]
                     for s in range(q)]

    def linear(self, M):
        q, m = self.q, self.m
        return [self.idx[tuple(sum(M[i][j] * c[j] for j in range(m)) % q for i in range(m))]
                for c in self.co]

    def gl_generators(self):
        q, m = self.q, self.m

        def ident():
            return [[1 if i == j else 0 for j in range(m)] for i in range(m)]

        gens = []
        D = ident()
        D[0][0] = primitive_root(q)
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


def reps_with_zero(sp, k, gens, clock=None):
    """One representative (containing 0) of each AGL(m, q)-orbit of k-subsets.  Every k-subset
    containing 0 is either a representative or reached from one, so no orbit is missed (extra
    representatives would only cost time)."""
    N, sub = sp.N, sp.sub
    seen, reps = set(), []
    n = 0
    for rest in combinations(range(1, N), k - 1):
        n += 1
        if clock is not None and not n & 4095:
            clock.check()
        S = 1
        for x in rest:
            S |= 1 << x
        if S in seen:
            continue
        reps.append(S)
        seen.add(S)
        stack = [S]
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
    return reps


class Clock:
    def __init__(self, deadline):
        self.deadline = deadline
        self.nodes = 0

    def tick(self):
        self.nodes += 1
        if not self.nodes & 1023 and time.time() > self.deadline:
            raise Timeout()

    def check(self):
        if time.time() > self.deadline:
            raise Timeout()


def enum_B(N, b, need, clock):
    """Every b-subset (bit mask) of range(N) that contains 0 and meets every mask in need,
    each exactly once (branch on the first chosen element of an unmet mask)."""
    full = (1 << N) - 1
    need = sorted(set(need), key=popcount)

    def rec(chosen, excl, size):
        clock.tick()
        unhit = [f for f in need if not f & chosen]
        if not unhit:
            els = bits(full & ~chosen & ~excl)
            k = b - size
            if k > len(els):
                return
            for comb in combinations(els, k):
                B = chosen
                for x in comb:
                    B |= 1 << x
                yield B
            return
        if size >= b:
            return
        used = cnt = 0
        bestf, bestc = 0, N + 1
        for f in unhit:
            fa = f & ~excl
            if not fa:
                return
            c = popcount(fa)
            if c < bestc:
                bestc, bestf = c, fa
            if not fa & used:
                used |= fa
                cnt += 1
        if size + cnt > b:
            return
        prev = 0
        for x in bits(bestf):
            yield from rec(chosen | (1 << x), excl | prev, size + 1)
            prev |= 1 << x

    yield from rec(1, 0, 1)


def canonical_translate(sp, B):
    """True iff B (containing 0) is the smallest mask among its translates B - y, y in B."""
    els = bits(B)
    for y in els:
        if y:
            U = 0
            for e in els:
                U |= 1 << sp.sub[e][y]
            if U < B:
                return False
    return True


def best_rest(sp, A_els, B, budget, b, clock):
    """Least sum_{t=2}^{q-1} |S_t| over line choices for slices S_0 = A, S_1 = B, if it is
    <= budget, as (total, [base x for each u], [S_t masks]); else None.  Only completions
    with every |S_t| >= b are guaranteed (that is all the reduction needs); any completion
    returned is a genuine set."""
    q, N = sp.q, sp.N
    ts = list(range(2, q))
    nt = len(ts)
    add, smul = sp.add, sp.smul
    cand = []
    for u in range(N):
        lst = []
        for x in A_els:
            if (B >> add[x][u]) & 1:
                lst.append((x, tuple(1 << add[x][smul[t][u]] for t in ts)))
        if not lst:
            return None
        cand.append(lst)
    F = [[0] * N for _ in ts]
    for u in range(N):
        for x, pts in cand[u]:
            for i in range(nt):
                F[i][u] |= pts[i]
    order = sorted(range(N), key=lambda u: len(cand[u]))
    best = [budget + 1, None, None]
    choice = [None] * N

    def lower(masks, cnts, k):
        tot = 0
        for i in range(nt):
            M = masks[i]
            Fi = F[i]
            used = c = 0
            for j in range(k, N):
                f = Fi[order[j]]
                if not f & M and not f & used:
                    used |= f
                    c += 1
            v = cnts[i] + c
            tot += v if v > b else b
        return tot

    def go(k, masks, cnts):
        clock.tick()
        if lower(masks, cnts, k) >= best[0]:
            return
        if k == N:
            tot = sum(cnts)
            if tot < best[0]:
                best[0], best[1], best[2] = tot, list(choice), list(masks)
            return
        u = order[k]
        opts = []
        for x, pts in cand[u]:
            new = 0
            for i in range(nt):
                if not pts[i] & masks[i]:
                    new += 1
            opts.append((new, x, pts))
        opts.sort(key=lambda o: o[0])
        if opts[0][0] == 0:
            opts = opts[:1]
        for new, x, pts in opts:
            nm, nc = [], []
            for i in range(nt):
                nm.append(masks[i] | pts[i])
                nc.append(cnts[i] + (0 if pts[i] & masks[i] else 1))
            choice[u] = x
            go(k + 1, nm, nc)

    go(0, [0] * nt, [0] * nt)
    if best[1] is None:
        return None
    return best[0], best[1], best[2]


def literal_check(q, m, pts):
    """Plain check, no tables: for each u some x has (t, x + t u) in pts for all t."""
    pts = set(tuple(p) for p in pts)
    for u in product(range(q), repeat=m):
        if not any(all((t,) + tuple((x[j] + t * u[j]) % q for j in range(m)) in pts
                       for t in range(q))
                   for x in product(range(q), repeat=m)):
            return False
    return True


def dvir_slices(sp):
    """Slices of Dvir's set {(t, u^2 + t u)} (coordinatewise), as masks, t = 0 .. q - 1."""
    q, m = sp.q, sp.m
    out = []
    for t in range(q):
        M = 0
        for u in sp.co:
            M |= 1 << sp.idx[tuple((c * c + t * c) % q for c in u)]
        out.append(M)
    return out


def search(q, m, T, a_values=None, max_seconds=400.0):
    """Exact search over almost Kakeya sets in F_q^(m+1) with at most T points (restricted
    to smallest-slice sizes in a_values if given).  Stops cleanly at max_seconds."""
    t0 = time.time()
    clock = Clock(t0 + max_seconds)
    sp = Space(q, m)
    N = sp.N
    gens = sp.gl_generators()
    best_total = T + 1
    found = None
    st = {"reps": {}, "cells": [], "found_sequence": []}
    complete = True
    cell = None
    try:
        for a in range(1, T // q + 1):
            if a_values is not None and a not in a_values:
                continue
            if q * a > best_total - 1:
                break
            b = max(a, -(-N // a))
            if a + (q - 1) * b > best_total - 1:
                st["reps"][str(a)] = "no feasible slice sizes"
                continue
            tr = time.time()
            reps = reps_with_zero(sp, a, gens, clock)
            st["reps"][str(a)] = {"count": len(reps), "seconds": round(time.time() - tr, 2)}
            while a + (q - 1) * b <= best_total - 1:
                cell = {"a": a, "b": b, "reps_total": len(reps), "reps_done": 0, "b_sets": 0,
                        "canonical": 0, "searched_nodes": 0, "seconds": 0.0, "done": False}
                st["cells"].append(cell)
                tc = time.time()
                for A in reps:
                    A_els = bits(A)
                    need = []
                    for u in range(N):
                        mk = 0
                        for x in A_els:
                            mk |= 1 << sp.add[x][u]
                        need.append(mk)
                    for B in enum_B(N, b, need, clock):
                        cell["b_sets"] += 1
                        if not canonical_translate(sp, B):
                            continue
                        budget = best_total - 1 - a - b
                        if budget < (q - 2) * b:
                            break
                        cell["canonical"] += 1
                        n0 = clock.nodes
                        res = best_rest(sp, A_els, B, budget, b, clock)
                        cell["searched_nodes"] += clock.nodes - n0
                        if res is not None:
                            best_total = a + b + res[0]
                            found = (A, B, res)
                            st["found_sequence"].append(best_total)
                    cell["reps_done"] += 1
                    cell["seconds"] = round(time.time() - tc, 2)
                cell["done"] = True
                cell["seconds"] = round(time.time() - tc, 2)
                b += 1
    except Timeout:
        complete = False
        if cell is not None and not cell["done"]:
            cell["seconds"] = round(time.time() - tc, 2)
    out = {"q": q, "m": m, "n": m + 1, "T": T,
           "a_values": sorted(a_values) if a_values else None,
           "complete": complete, "seconds": round(time.time() - t0, 1), "nodes": clock.nodes,
           "stats": st}
    if found is None:
        out["best_found"] = None
        if complete:
            out["statement"] = "no almost Kakeya set in F_%d^%d with at most %d points%s" % (
                q, m + 1, T, "" if a_values is None else
                " whose smallest slice has size in %s" % sorted(a_values))
        else:
            out["statement"] = "incomplete"
    else:
        A, B, (rest, ch, masks) = found
        pts = set()
        for x in bits(A):
            pts.add((0,) + sp.co[x])
        for x in bits(B):
            pts.add((1,) + sp.co[x])
        for i, t in enumerate(range(2, q)):
            for x in bits(masks[i]):
                pts.add((t,) + sp.co[x])
        out["best_found"] = best_total
        out["slice_sizes"] = [sum(1 for p in pts if p[0] == t) for t in range(q)]
        out["literal_size"] = len(pts)
        out["literal_ok"] = literal_check(q, m, pts)
        out["points"] = sorted(list(p) for p in pts)
        out["statement"] = ("found" if complete else "found (search incomplete)")
    out["minimum"] = out["best_found"] if (complete and a_values is None) else None
    return out
