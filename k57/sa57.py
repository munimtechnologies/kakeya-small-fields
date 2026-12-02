# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k57: simulated annealing for small almost Kakeya sets in F_3^(m+1) (run 20261202T182143Z).

Question: does F_3^5 hold an almost Kakeya set (a line in every non-horizontal direction)
with at most 45 points?  Known: Bukh-Chao lower bound 32 (q^n / (2 - 1/q)^(n-1)), Dvir's
construction 48, and 46 from the product of MV2's 23-point set in F_3^4 (k46/k49) with an
optimal 6-point planar set.  k49 planned a tabu walk in F_3^5 (tabu-d) but dropped it, so
nobody has searched F_3^5 below 46 as far as we know.

Model.  A non-horizontal line is {(t, x + t u) : t in F_3} with direction u in F_3^m and
base x.  An almost Kakeya set is the union over u of one such line per u, so it is fixed by
a choice x_u for every u; slice t is {x_u + t u}, and the size is the number of distinct
(t, point) pairs.  A move changes one x_u; its cost change is exact and O(1) (point counts
per slice).  Proposals either pick x' uniformly or make the moved line pass through a point
already used by another line in a random slice (x' = q - t u), which is how lines get
shared.  Temperatures fall geometrically within each restart; restarts begin from a random
assignment, from Dvir's set, from a structured start, or from the best set seen so far with
a few lines moved.

Every set reported is re-checked by verify(), written separately on coordinate tuples: for
every direction u it looks for a point a of slice 0 with a + u in slice 1 and a + 2u in
slice 2.  Search code and checker share only the integer encoding of points."""
import itertools
import math
import random
import time

Q = 3


class Space:
    """F_3^m with points encoded as integers 0 .. 3^m - 1 (digit k = coordinate k)."""

    def __init__(self, m):
        self.m = m
        self.N = Q ** m
        self.pts = [tuple((i // Q ** k) % Q for k in range(m)) for i in range(self.N)]
        idx = {p: i for i, p in enumerate(self.pts)}
        self.idx = idx
        self.add = [[idx[tuple((a + b) % Q for a, b in zip(p, r))] for r in self.pts]
                    for p in self.pts]
        self.mul2 = [idx[tuple((2 * a) % Q for a in p)] for p in self.pts]

    def enc(self, p):
        return self.idx[tuple(p)]


def bases_from_slices(sp, S):
    """x_u for every u from slices S = (S0, S1, S2) (sets of ints), or None if some
    direction has no line."""
    S0, S1, S2 = S
    xs = []
    for u in range(sp.N):
        u2 = sp.mul2[u]
        hit = None
        for x in sorted(S0):
            if sp.add[x][u] in S1 and sp.add[x][u2] in S2:
                hit = x
                break
        if hit is None:
            return None
        xs.append(hit)
    return xs


def product_slices(sp, triples):
    """Slices of the product of one-coordinate (or block) slice triples.

    triples: list of (S0, S1, S2) each a list of coordinate tuples of the block's length;
    blocks are concatenated in order to coordinates 0 .. m-1."""
    out = []
    for t in range(3):
        cur = [()]
        for tri in triples:
            cur = [a + tuple(b) for a in cur for b in tri[t]]
        out.append({sp.enc(p) for p in cur})
    return tuple(out)


# Optimal planar triples over F_3 (6 points): Dvir's coordinate and the mixed one of k49.
PLANE_D = ([(0,), (1,)], [(0,), (2,)], [(0,), (2,)])
PLANE_X = ([(0,), (1,)], [(0,), (1,)], [(0,), (2,)])


def k49_slices():
    """MV2's 23-point almost Kakeya set in F_3^4 (k49/RESULT.md): slices in F_3^3."""
    def s(txt):
        return tuple(int(c) for c in txt)
    P0 = {s(a + b + c) for a in "01" for b in "01" for c in "01"}
    P1 = {s(a + b + c) for a in "01" for b in "02" for c in "02"}
    P2 = {s(a + b + c) for a in "02" for b in "02" for c in "02"}
    S0 = P0 - {s("111")}
    S1 = (P1 - {s("022"), s("122")}) | {s("012"), s("221")}
    S2 = (P2 - {s("022"), s("222")}) | {s("112"), s("221")}
    return [sorted(S0), sorted(S1), sorted(S2)]


def start_bases(sp, kind, rng):
    m = sp.m
    if kind == "random":
        return [rng.randrange(sp.N) for _ in range(sp.N)]
    if kind == "dvir":
        return bases_from_slices(sp, product_slices(sp, [PLANE_D] * m))
    if kind == "k49x":  # (23-point set in F_3^4) x (plane), m = 4
        if m < 3:
            return None
        tri = k49_slices()
        return bases_from_slices(sp, product_slices(sp, [tri] + [PLANE_D] * (m - 3)))
    raise ValueError(kind)


def slices_of(sp, xs):
    S = (set(), set(), set())
    for u, x in enumerate(xs):
        S[0].add(x)
        S[1].add(sp.add[x][u])
        S[2].add(sp.add[x][sp.mul2[u]])
    return S


def size_of(sp, xs):
    return sum(len(s) for s in slices_of(sp, xs))


def anneal(sp, xs, rng, iters, T0, T1):
    """One annealing pass from xs (modified in place).  Returns (best_size, best_xs)."""
    N = sp.N
    add = sp.add
    u2 = sp.mul2
    c0 = [0] * N
    c1 = [0] * N
    c2 = [0] * N
    for u in range(N):
        x = xs[u]
        c0[x] += 1
        c1[add[x][u]] += 1
        c2[add[x][u2[u]]] += 1
    size = sum(1 for v in c0 if v) + sum(1 for v in c1 if v) + sum(1 for v in c2 if v)
    best = size
    best_xs = list(xs)
    rand = rng.random
    rr = rng.randrange
    steps = 64
    per = max(1, iters // steps)
    ratio = (T1 / T0) ** (1.0 / max(1, steps - 1))
    T = T0
    for _ in range(steps):
        p1 = math.exp(-1.0 / T)
        p2 = math.exp(-2.0 / T)
        p3 = math.exp(-3.0 / T)
        for _ in range(per):
            u = rr(N)
            x = xs[u]
            r = rand()
            if r < 0.3:
                y = rr(N)
            else:
                w = rr(N)
                xw = xs[w]
                if r < 0.53:
                    y = xw
                elif r < 0.77:
                    y = add[add[xw][w]][u2[u]]          # q = xw + w in slice 1; x' = q - u
                else:
                    y = add[add[xw][u2[w]]][u]          # q = xw + 2w in slice 2; x' = q - 2u
            if y == x:
                continue
            o1 = add[x][u]
            o2 = add[x][u2[u]]
            n1 = add[y][u]
            n2 = add[y][u2[u]]
            d = 0
            if c0[x] == 1:
                d -= 1
            if c1[o1] == 1:
                d -= 1
            if c2[o2] == 1:
                d -= 1
            if c0[y] == 0:
                d += 1
            if c1[n1] == 0:
                d += 1
            if c2[n2] == 0:
                d += 1
            if d > 0:
                r2 = rand()
                if d == 1:
                    if r2 >= p1:
                        continue
                elif d == 2:
                    if r2 >= p2:
                        continue
                elif r2 >= p3:
                    continue
            c0[x] -= 1
            c1[o1] -= 1
            c2[o2] -= 1
            c0[y] += 1
            c1[n1] += 1
            c2[n2] += 1
            xs[u] = y
            size += d
            if size < best:
                best = size
                best_xs = list(xs)
        T *= ratio
    return best, best_xs


def verify(m, slices):
    """Independent check on coordinate tuples: every u in F_3^m has a in S0 with a + u in S1
    and a + 2u in S2.  Returns (ok, number of directions without a line)."""
    S0 = [tuple(p) for p in slices[0]]
    S1 = {tuple(p) for p in slices[1]}
    S2 = {tuple(p) for p in slices[2]}
    bad = 0
    for u in itertools.product(range(Q), repeat=m):
        if not any(tuple((a[i] + u[i]) % Q for i in range(m)) in S1 and
                   tuple((a[i] + 2 * u[i]) % Q for i in range(m)) in S2 for a in S0):
            bad += 1
    return bad == 0, bad


def worker(args):
    """args: dict(m, kind, seed, seconds, iters, T0, T1).  Never raises."""
    t0 = time.time()
    out = {"args": args}
    try:
        m = args["m"]
        sp = Space(m)
        rng = random.Random(args["seed"])
        deadline = t0 + args["seconds"]
        best = None
        best_xs = None
        restarts = []
        start_ok = None
        while time.time() < deadline:
            k = len(restarts)
            if k == 0 or best_xs is None or k % 3 == 0:
                xs = start_bases(sp, args["kind"], rng)
                if xs is None:
                    start_ok = False
                    xs = start_bases(sp, "random", rng)
                elif start_ok is None:
                    start_ok = True
                origin = args["kind"]
            else:
                xs = list(best_xs)
                for _ in range(rng.randint(2, max(3, sp.N // 8))):
                    xs[rng.randrange(sp.N)] = rng.randrange(sp.N)
                origin = "kick"
            s0 = size_of(sp, xs)
            b, bx = anneal(sp, xs, rng, args["iters"], args["T0"], args["T1"])
            restarts.append([origin, s0, b])
            if best is None or b < best:
                best, best_xs = b, bx
        S = slices_of(sp, best_xs) if best_xs is not None else None
        out.update({
            "best": best,
            "start_ok": start_ok,
            "restarts": len(restarts),
            "restart_log": restarts[:400],
            "seconds": round(time.time() - t0, 1),
        })
        if S is not None:
            sl = [sorted(sp.pts[i] for i in s) for s in S]
            ok, bad = verify(m, sl)
            out.update({"slice_sizes": [len(s) for s in S],
                        "size_recount": sum(len(s) for s in S),
                        "slices": [[list(p) for p in s] for s in sl],
                        "verified": ok, "directions_without_line": bad})
    except Exception:  # recorded, never raised into the pool
        import traceback
        out["error"] = traceback.format_exc()[-2500:]
    return out
