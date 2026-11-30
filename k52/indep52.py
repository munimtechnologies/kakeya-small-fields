# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52: a second, separately written exact search for small almost Kakeya sets in F_q^(m+1).

It shares no code with k50/exact50.py or k51 (nothing is imported from them) and is written
differently on purpose:
  * points are numbered big-endian, (c_0, ..., c_(m-1)) -> sum c_j q^(m-1-j) (exact50 uses
    little-endian), so every representative and canonical choice differs;
  * orbit representatives of the first slice come from applying the WHOLE affine group
    AGL(m, q) (all |GL(m,q)| q^m maps, listed explicitly) to each new set, and their number is
    checked against Burnside's lemma (exact50 closes orbits under a few generators);
  * admissible second slices are generated in increasing-element (lexicographic) order with
    a "last useful element" cut (exact50 branches on the smallest unmet translate);
  * a second slice is canonical when its sorted tuple is smallest among its translates that
    contain 0 (exact50 compares bit masks);
  * the completion is its own branch and bound, with per-slice packing bounds scanned in a
    per-slice order.

Mathematics (the same reduction as k50, re-derived here).  K is almost Kakeya if it holds a
line {(t, x + t u) : t in F_q} for every u in F_q^m; S_t = {x : (t, x) in K}.  The maps
t -> al t + be (al != 0) and (t, x) -> (t, L x + p + t w) (L in GL(m, q)) preserve the
property and the size.  So a smallest set may be taken with |S_0| = a <= |S_1| = b <= |S_t|
(t >= 2), S_0 = A one chosen set (containing 0) from each AGL(m, q)-orbit, and S_1 = B
containing 0 and canonical among its translates (moved by w).  The line for u meets S_0 in some
x and S_1 in x + u, so B meets every translate A + u (B is "admissible"); a + (q-1) b <= T and
a b >= q^m.  For each admissible canonical B the completion picks, for each u, a base x in A
with x + u in B, puts x + t u into S_t (t >= 2) and minimises sum |S_t|; a set lying in cell
(a, b) has every |S_t| >= b, which the bound may use.

The number of admissible B containing 0, and the number of translation classes of admissible
B, depend only on the AGL-orbit of A (both are invariant under translating and under GL).  So
summed over a cell they must equal exact50's "b_sets" and "canonical" counts exactly, although
the two programs pick different representatives."""
import itertools
import time


class OutOfTime(Exception):
    pass


class Deadline:
    def __init__(self, t_end):
        self.t_end = t_end
        self.steps = 0

    def step(self):
        self.steps += 1
        if self.steps % 2048 == 0 and time.time() > self.t_end:
            raise OutOfTime()

    def left(self):
        return self.t_end - time.time()


def nbits(x):
    return bin(x).count("1")


def members(mask):
    out = []
    i = 0
    while mask:
        if mask & 1:
            out.append(i)
        mask >>= 1
        i += 1
    return out


def det(M, q):
    n = len(M)
    if n == 1:
        return M[0][0] % q
    total = 0
    for j in range(n):
        minor = [row[:j] + row[j + 1:] for row in M[1:]]
        total += (-1) ** j * M[0][j] * det(minor, q)
    return total % q


class Geometry:
    """F_q^m, points numbered big-endian (itertools.product order)."""

    def __init__(self, q, m):
        self.q, self.m = q, m
        self.pts = list(itertools.product(range(q), repeat=m))
        self.n = len(self.pts)
        self.index = {c: i for i, c in enumerate(self.pts)}
        P, I = self.pts, self.index
        self.plus = [[I[tuple((a + b) % q for a, b in zip(cx, cy))] for cy in P] for cx in P]
        self.minus = [[I[tuple((a - b) % q for a, b in zip(cx, cy))] for cy in P] for cx in P]
        self.times = [[I[tuple((s * a) % q for a in cx)] for cx in P] for s in range(q)]

    def affine_group(self):
        """Every map x -> M x + p, M invertible, as a list of point images."""
        q, m, n = self.q, self.m, self.n
        perms = []
        for entries in itertools.product(range(q), repeat=m * m):
            M = [list(entries[i * m:(i + 1) * m]) for i in range(m)]
            if det(M, q) == 0:
                continue
            lin = [self.index[tuple(sum(M[i][j] * c[j] for j in range(m)) % q
                                    for i in range(m))] for c in self.pts]
            for p in range(n):
                perms.append([self.plus[lin[x]][p] for x in range(n)])
        return perms


def burnside_orbits(n, k, group):
    """Number of orbits of the group (list of permutations of range(n)) on k-subsets."""
    total = 0
    for g in group:
        seen = [False] * n
        poly = [1] + [0] * k
        for s in range(n):
            if seen[s]:
                continue
            L, x = 0, s
            while not seen[x]:
                seen[x] = True
                x = g[x]
                L += 1
            if L <= k:
                for d in range(k, L - 1, -1):
                    poly[d] += poly[d - L]
        total += poly[k]
    if total % len(group):
        raise ArithmeticError("Burnside sum not divisible")
    return total // len(group)


def mask_of(elems):
    m = 0
    for x in elems:
        m |= 1 << x
    return m


def orbit_reps(geo, k, group, deadline=None):
    """The lexicographically first k-subset containing point 0 of every orbit (sorted tuples)."""
    seen = set()
    reps = []
    cnt = 0
    for rest in itertools.combinations(range(1, geo.n), k - 1):
        cnt += 1
        if deadline is not None and not cnt % 4096 and deadline.left() < 0:
            raise OutOfTime()
        S = (0,) + rest
        if mask_of(S) in seen:
            continue
        reps.append(S)
        for g in group:
            img = 0
            for x in S:
                img |= 1 << g[x]
            if img & 1:
                seen.add(img)
    return reps


def orbit_key(S, group):
    """Smallest bit mask in the orbit of S (an orbit invariant)."""
    best = None
    for g in group:
        img = 0
        for x in S:
            img |= 1 << g[x]
        if best is None or img < best:
            best = img
    return best


def admissible_B(geo, A, b, deadline):
    """Every b-subset B (bit mask) with 0 in B that meets A + u for every u, each once, in
    increasing-element order."""
    n = geo.n
    needs = set()
    for u in range(n):
        needs.add(mask_of(geo.plus[x][u] for x in A))
    open0 = sorted((N for N in needs if not N & 1), key=nbits)
    full = (1 << n) - 1

    def grow(B, last, size, open_needs):
        deadline.step()
        if size == b:
            if not open_needs:
                yield B
            return
        avail = full & ~((1 << (last + 1)) - 1)
        used = c = 0
        lim = n - (b - size)
        for N in open_needs:
            Na = N & avail
            if not Na:
                return
            top = Na.bit_length() - 1
            if top < lim:
                lim = top
            if not Na & used:
                used |= Na
                c += 1
        if c > b - size:
            return
        for x in range(last + 1, lim + 1):
            bit = 1 << x
            yield from grow(B | bit, x, size + 1, [N for N in open_needs if not N & bit])

    yield from grow(1, 0, 1, open0)


def is_canonical(geo, Bmask):
    """B contains 0; True iff sorted(B) is the smallest sorted tuple among B - y, y in B."""
    els = members(Bmask)
    me = tuple(els)
    for y in els:
        if y == 0:
            continue
        other = tuple(sorted(geo.minus[x][y] for x in els))
        if other < me:
            return False
    return True


def best_completion(geo, A, Bmask, b, budget, deadline):
    """Least sum_{t=2}^{q-1} |S_t| over line choices (S_0 = A, S_1 = B), if <= budget; only
    completions whose slices all have >= b points are guaranteed to be reached.  Returns
    (total, [S_t masks]) or None."""
    q, n = geo.q, geo.n
    ts = list(range(2, q))
    nt = len(ts)
    if nt == 0:
        return (0, [])
    opts = []
    for u in range(n):
        o = []
        for x in A:
            if (Bmask >> geo.plus[x][u]) & 1:
                o.append(tuple(1 << geo.plus[x][geo.times[t][u]] for t in ts))
        if not o:
            return None
        opts.append(o)
    order = sorted(range(n), key=lambda u: (len(opts[u]), u))
    pos = [0] * n
    for k, u in enumerate(order):
        pos[u] = k
    U = [[0] * n for _ in range(nt)]
    for u in range(n):
        for o in opts[u]:
            for i in range(nt):
                U[i][u] |= o[i]
    scan = [sorted(range(n), key=lambda u, i=i: (nbits(U[i][u]), u)) for i in range(nt)]
    best = [budget + 1, None]

    def bound(k, S, cnt):
        tot = 0
        for i in range(nt):
            Si, Ui = S[i], U[i]
            used = c = 0
            for u in scan[i]:
                if pos[u] < k:
                    continue
                f = Ui[u]
                if f & Si or f & used:
                    continue
                used |= f
                c += 1
            v = cnt[i] + c
            tot += v if v > b else b
        return tot

    def dfs(k, S, cnt):
        deadline.step()
        if bound(k, S, cnt) >= best[0]:
            return
        if k == n:
            best[0] = sum(cnt)
            best[1] = list(S)
            return
        u = order[k]
        scored = []
        for o in opts[u]:
            new = 0
            for i in range(nt):
                if not o[i] & S[i]:
                    new += 1
            scored.append((new, o))
        scored.sort(key=lambda z: z[0])
        if scored[0][0] == 0:
            scored = scored[:1]
        for new, o in scored:
            dfs(k + 1, [S[i] | o[i] for i in range(nt)],
                [cnt[i] + (0 if o[i] & S[i] else 1) for i in range(nt)])

    dfs(0, [0] * nt, [0] * nt)
    if best[1] is None:
        return None
    return best[0], best[1]


def is_almost_kakeya(q, m, points):
    """Plain check with coordinates only: every direction u has a full line in points."""
    P = set(tuple(p) for p in points)
    for u in itertools.product(range(q), repeat=m):
        if not any(all((t,) + tuple((x[j] + t * u[j]) % q for j in range(m)) in P
                       for t in range(q))
                   for x in itertools.product(range(q), repeat=m)):
            return False
    return True


def build_points(geo, A, Bmask, slices):
    pts = set()
    for x in A:
        pts.add((0,) + geo.pts[x])
    for x in members(Bmask):
        pts.add((1,) + geo.pts[x])
    for i, M in enumerate(slices):
        for x in members(M):
            pts.add((i + 2,) + geo.pts[x])
    return sorted(pts)


def run_rep(geo, A, a, b, T, deadline, complete=True):
    """One first slice A (sorted tuple), one second-slice size b.  Returns a record."""
    rec = {"rep": list(A), "b_sets": 0, "canonical": 0, "found": []}
    budget = T - a - b
    for B in admissible_B(geo, A, b, deadline):
        rec["b_sets"] += 1
        if not is_canonical(geo, B):
            continue
        rec["canonical"] += 1
        if not complete:
            continue
        res = best_completion(geo, A, B, b, budget, deadline)
        if res is not None:
            pts = build_points(geo, A, B, res[1])
            rec["found"].append({"claimed": a + b + res[0], "size": len(pts),
                                 "literal_ok": is_almost_kakeya(geo.q, geo.m, pts),
                                 "points": [list(p) for p in pts]})
    return rec


def cell_sizes(q, n, T):
    """All (a, b) with a <= b, a b >= n and a + (q - 1) b <= T."""
    out = []
    a = 1
    while q * a <= T:
        b = max(a, -(-n // a))
        while a + (q - 1) * b <= T:
            out.append((a, b))
            b += 1
        a += 1
    return out


def full_search(q, m, T, seconds):
    """Exact: is there an almost Kakeya set in F_q^(m+1) with at most T points?  Returns
    complete flag, smallest size found (None if none) and its line check."""
    dl = Deadline(time.time() + seconds)
    geo = Geometry(q, m)
    group = geo.affine_group()
    out = {"q": q, "m": m, "T": T, "complete": False, "best": None, "literal_ok": None,
           "cells": []}
    reps = {}
    best = None
    try:
        for a, b in cell_sizes(q, geo.n, T):
            if a not in reps:
                reps[a] = orbit_reps(geo, a, group, dl)
            cell = {"a": a, "b": b, "b_sets": 0, "canonical": 0, "found": 0}
            for A in reps[a]:
                r = run_rep(geo, A, a, b, T, dl)
                cell["b_sets"] += r["b_sets"]
                cell["canonical"] += r["canonical"]
                for f in r["found"]:
                    cell["found"] += 1
                    if best is None or f["size"] < best["size"]:
                        best = f
            out["cells"].append(cell)
        out["complete"] = True
    except OutOfTime:
        pass
    if best is not None:
        out["best"] = best["size"]
        out["literal_ok"] = best["literal_ok"] and best["size"] == best["claimed"]
    return out


def main_mask_to_rep(geo, mask):
    """exact50 numbers F_5^2 little-endian (x = c_0 + 5 c_1); convert one of its bit masks to
    this program's numbering (sorted tuple), for orbit matching in tests."""
    q, m = geo.q, geo.m
    out = []
    for x in members(mask):
        c = tuple((x // q ** j) % q for j in range(m))
        out.append(geo.index[c])
    return tuple(sorted(out))
