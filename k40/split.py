# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k40: the split Kopparty-Saraf-Sudan construction in F_q^3, q = 2^h.

The KSS set for even q is the union of the lines (t, a t + a^2, b t + b^2) over all (a, b).
Its slice x = t is A_t x B_t with A_t = {a t + a^2}: of size q/2 for t != 0 and q for t = 0, so
the slice x = 0 is a full plane, which also covers the q + 1 directions (0, *, *).
Size q^3/4 + 3 q^2/4 (176 at q = 8).

Split version: f(a) = a^2 (full column at t = 0) and g(b) = b^2 + b (full column at t = 1), and
the lines (t, a t + f(a), b t + g(b)). Now
    slice 0 = F_q x T,   slice 1 = T x F_q,   slice t = (t^2 T) x ((t+1)^2 T) otherwise,
T = {trace 0}, so this part has q^3/4 + q^2/2 points (160 at q = 8). The q + 1 directions
(0, *, *) still need one line each, inside planes x = const; the cheapest choice of these lines
is the 'completion' of this file. Total = q^3/4 + q^2/2 + completion.

In slice 0, the line of direction (0, 1, 0) at height z in T is free, and every other direction
(0, u, 1) is a line y = u z + c(u); its new points are those with z not in T. So the one-slice
completion is
    W(q) = min over c : F_q -> F_q of  sum over z with Tr(z) = 1 of |{u z + c(u) : u in F_q}|,
and with the u = 0 line moved to slice 1 (where it is free), W*(q) is the same with u != 0.
c(u) = u^2 gives q^2/4, which reproduces the KSS size exactly. W(q) < q^2/4 means a Kakeya set
smaller than KSS.

Also here: an iterated local search over completions using any slices (each of the q + 1 lines
chooses a plane x = t and an offset), with cost counted directly from point sets.
"""
import random
import time

MODULUS = {2: 0b111, 4: 0b111, 8: 0b1011, 16: 0b10011, 32: 0b100101, 64: 0b1000011}


class Field:
    """F_q, q = 2^h, elements 0..q-1 as coefficient bit vectors."""

    def __init__(self, q):
        if q == 2:
            self.q, self.h = 2, 1
            self.mul = [[0, 0], [0, 1]]
        else:
            self.q = q
            self.h = q.bit_length() - 1
            mod = MODULUS[q]
            self.mul = [[self._mul(a, b, mod) for b in range(q)] for a in range(q)]
        q = self.q
        self.inv = [0] * q
        for a in range(1, q):
            for b in range(1, q):
                if self.mul[a][b] == 1:
                    self.inv[a] = b
        self.tr = [self._trace(a) for a in range(q)]

    def _mul(self, a, b, mod):
        r = 0
        while b:
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a >> self.h:
                a ^= mod
        return r

    def _trace(self, a):
        s, x = 0, a
        for _ in range(self.h):
            s ^= x
            x = self.mul[x][x]
        assert s in (0, 1)
        return s


class Split:
    """The split construction over F_q (q even)."""

    def __init__(self, q, seed=0, kss=False):
        self.q = q
        self.F = F = Field(q)
        self.kss = kss
        mul = F.mul
        sq = [mul[a][a] for a in range(q)]
        self.f = sq[:]                                   # full column at t = 0
        self.g = sq[:] if kss else [sq[b] ^ b for b in range(q)]   # full column at t = 1
        self.A = [sorted({mul[a][t] ^ self.f[a] for a in range(q)}) for t in range(q)]
        self.B = [sorted({mul[b][t] ^ self.g[b] for b in range(q)}) for t in range(q)]
        self.inQ = bytearray(q * q * q)
        for t in range(q):
            for y in self.A[t]:
                for z in self.B[t]:
                    self.inQ[self.idx(t, y, z)] = 1
        self.piece1 = sum(len(self.A[t]) * len(self.B[t]) for t in range(q))
        self.Z = [z for z in range(q) if F.tr[z] == 1]   # rows outside slice 0's region
        self.T = [z for z in range(q) if F.tr[z] == 0]
        self.rng = random.Random(seed)
        self._opts = {}

    def idx(self, t, y, z):
        q = self.q
        return t + q * y + q * q * z

    def point(self, i):
        q = self.q
        return (i % q, (i // q) % q, i // (q * q))

    # ---------- the Q-part (lines with direction (1, a, b))
    def q_part_points(self):
        q, mul = self.q, self.F.mul
        pts = set()
        for a in range(q):
            for b in range(q):
                for t in range(q):
                    pts.add((t, mul[a][t] ^ self.f[a], mul[b][t] ^ self.g[b]))
        return pts

    # ---------- one-slice completion (rows formula)
    def w_value(self, c, us=None):
        q, mul = self.q, self.F.mul
        us = range(q) if us is None else us
        return sum(len({mul[u][z] ^ c[u] for u in us}) for z in self.Z)

    def exact_w(self, star=False, count_ties=True, time_limit=200.0, upper=None):
        """Exact min over c of the row sum, by depth-first search with pruning.
        star=False: u ranges over F_q, c(0) = 0 fixed (translation symmetry y -> y + k).
        star=True: u ranges over F_q \\ {0}, c(1) = 0 fixed."""
        q, mul = self.q, self.F.mul
        Z = self.Z
        us = list(range(1, q)) if star else list(range(q))
        first = us[0]
        rest = us[1:]
        cols = {u: [mul[u][z] for z in Z] for u in us}
        nz = len(Z)
        start = [1 << (cols[first][j] ^ 0) for j in range(nz)]
        best = [upper if upper is not None else q * nz + 1]
        wit = [None]
        nodes = [0]
        T0 = time.time()
        timed_out = [False]
        c = [0] * q

        def dfs(k, masks, cost, strict):
            nodes[0] += 1
            if nodes[0] & 0xFFFF == 0 and time.time() - T0 > time_limit:
                timed_out[0] = True
            if timed_out[0]:
                return
            if k == len(rest):
                if cost < best[0]:
                    best[0] = cost
                    wit[0] = c[:]
                return
            u = rest[k]
            cu = cols[u]
            for v in range(q):
                nm = [masks[j] | (1 << (cu[j] ^ v)) for j in range(nz)]
                nc = sum(m.bit_count() for m in nm)
                if nc >= best[0]:
                    continue
                c[u] = v
                dfs(k + 1, nm, nc, strict)
            c[u] = 0

        dfs(0, start, nz, True)
        res = {"star": star, "min": best[0], "witness": wit[0], "nodes": nodes[0],
               "complete": not timed_out[0], "seconds": round(time.time() - T0, 2),
               "upper_given": upper}
        if wit[0] is None:
            res["min"] = None
        if count_ties and not timed_out[0] and wit[0] is not None:
            target = best[0]
            cnt = [0]
            T1 = time.time()
            stop = [False]
            n2 = [0]

            def dfs2(k, masks, cost):
                n2[0] += 1
                if n2[0] & 0xFFFF == 0 and time.time() - T0 > 2 * time_limit:
                    stop[0] = True
                if stop[0]:
                    return
                if k == len(rest):
                    if cost == target:
                        cnt[0] += 1
                    return
                u = rest[k]
                cu = cols[u]
                for v in range(q):
                    nm = [masks[j] | (1 << (cu[j] ^ v)) for j in range(nz)]
                    nc = sum(m.bit_count() for m in nm)
                    if nc > target:
                        continue
                    dfs2(k + 1, nm, nc)

            if time_limit - (time.time() - T0) > 5:
                dfs2(0, start, nz)
                res["optimal_count"] = cnt[0]
                res["count_complete"] = not stop[0]
                res["count_seconds"] = round(time.time() - T1, 2)
        return res

    def row_profile(self, c, us=None):
        q, mul = self.q, self.F.mul
        us = range(q) if us is None else list(us)
        prof = []
        for z in self.Z:
            fib = {}
            for u in us:
                v = mul[u][z] ^ c[u]
                fib[v] = fib.get(v, 0) + 1
            prof.append({"z": z, "size": len(fib), "fibres": sorted(fib.values(), reverse=True)})
        return prof

    def build_single(self, c, star=False):
        """Full 3-dimensional set: Q-part + completion in slice 0 given by c
        (with star=True, the u = 0 line goes to slice 1 at y = 0)."""
        q, mul = self.q, self.F.mul
        pts = self.q_part_points()
        for s in range(q):
            pts.add((0, s, self.T[0]))                    # direction (0, 1, 0), inside
        for u in range(q):
            if star and u == 0:
                for s in range(q):
                    pts.add((1, self.A[1][0], s))         # direction (0, 0, 1), inside slice 1
                continue
            for z in range(q):
                pts.add((0, mul[u][z] ^ c[u], z))         # direction (0, u, 1)
        return pts

    # ---------- general completion: each line picks a slice and an offset
    # line i < q: direction (0, 1, m = i): points (t, s, m s + e); line q: (0, 0, 1): (t, e, s)
    def line_outside(self, i, t, e):
        key = (i, t, e)
        r = self._opts.get(key)
        if r is not None:
            return r
        q, mul = self.q, self.F.mul
        out = []
        for s in range(q):
            if i < q:
                p = self.idx(t, s, mul[i][s] ^ e)
            else:
                p = self.idx(t, e, s)
            if not self.inQ[p]:
                out.append(p)
        self._opts[key] = out
        return out

    def comp_value(self, choice):
        seen = set()
        for i, (t, e) in enumerate(choice):
            seen.update(self.line_outside(i, t, e))
        return len(seen)

    def random_choice(self, slices):
        return [(self.rng.choice(slices), self.rng.randrange(self.q)) for _ in range(self.q + 1)]

    def ils(self, choice, seconds, slices):
        q = self.q
        rng = self.rng
        opts = [(t, e) for t in slices for e in range(q)]
        cnt = [0] * (q * q * q)
        choice = list(choice)
        for i, o in enumerate(choice):
            for p in self.line_outside(i, *o):
                cnt[p] += 1
        cur = sum(1 for x in cnt if x)
        best, best_choice = cur, choice[:]
        T0 = time.time()
        found = 0.0
        it = 0
        while time.time() - T0 < seconds:
            it += 1
            stall = 0
            while stall < 2 and time.time() - T0 < seconds:
                improved = False
                order = list(range(q + 1))
                rng.shuffle(order)
                for i in order:
                    old = self.line_outside(i, *choice[i])
                    for p in old:
                        cnt[p] -= 1
                    base = cur - sum(1 for p in old if cnt[p] == 0)
                    bestg, cands = None, []
                    for o in opts:
                        g = 0
                        for p in self.line_outside(i, *o):
                            if cnt[p] == 0:
                                g += 1
                        if bestg is None or g < bestg:
                            bestg, cands = g, [o]
                        elif g == bestg:
                            cands.append(o)
                    o = rng.choice(cands)
                    nv = base + bestg
                    if nv < cur:
                        improved = True
                    choice[i] = o
                    cur = nv
                    for p in self.line_outside(i, *o):
                        cnt[p] += 1
                if improved:
                    stall = 0
                else:
                    stall += 1
                if cur < best:
                    best, best_choice = cur, choice[:]
                    found = time.time() - T0
            # perturb from the best
            choice = best_choice[:]
            for _ in range(rng.randint(1, 3)):
                i = rng.randrange(q + 1)
                choice[i] = rng.choice(opts)
            cnt = [0] * (q * q * q)
            for i, o in enumerate(choice):
                for p in self.line_outside(i, *o):
                    cnt[p] += 1
            cur = sum(1 for x in cnt if x)
        return {"best_value": best, "best_choice": [list(o) for o in best_choice],
                "found_after_s": round(found, 2), "iterations": it}

    def build_general(self, choice):
        q, mul = self.q, self.F.mul
        pts = self.q_part_points()
        for i, (t, e) in enumerate(choice):
            for s in range(q):
                if i < q:
                    pts.add((t, s, mul[i][s] ^ e))
                else:
                    pts.add((t, e, s))
        return pts

    def describe_general(self, choice):
        slices = {}
        for i, (t, e) in enumerate(choice):
            slices.setdefault(t, []).append(i)
        return {"lines_per_slice": {str(t): len(v) for t, v in sorted(slices.items())}}


def kss_size(q):
    return q ** 3 // 4 + 3 * q * q // 4


def split_piece1(q):
    return q ** 3 // 4 + q * q // 2


def bukh_chao(q):
    """ceil(q^3 / (2 - 1/q)^2) = ceil(q^5 / (2q - 1)^2)."""
    n, d = q ** 5, (2 * q - 1) ** 2
    return -(-n // d)
