# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38 kstruct: symmetries and equivalence of point sets in AG(3, q) under AGammaL(3, q).

* invariants: points per plane (all q^3 + q^2 + q planes), full lines, lines per direction;
* colour refinement: each point gets a colour from the multiset, over all lines through it, of
  (number of other set points on the line, their colours), iterated; colours are computed for
  several sets at once with shared ids, so equal colours mean equal invariants;
* isomorphisms: every map x -> A phi(x) + b (A invertible, phi a field automorphism applied to
  each coordinate) taking S onto T. An affine semilinear map is fixed by phi and the images of
  four affinely independent points, so we choose four base points of S greedily (fewest
  candidates) and try every image tuple in T with matching colours and matching line
  invariants for every pair; for each tuple and each phi we solve for A and b and test all of S.
  The number of maps S -> S is the order of the stabiliser of S.
"""
import itertools
import time

from gsearch import Field


class Geo:
    def __init__(self, q):
        self.q = q
        self.F = F = Field(q)
        dirs = []
        for v in itertools.product(range(q), repeat=3):
            if v == (0, 0, 0):
                continue
            if next(c for c in v if c) == 1:
                dirs.append(v)
        if len(dirs) != q * q + q + 1:
            raise AssertionError("direction count")
        self.dirs = dirs
        self.gal = [F.frob(e) for e in range(F.k)]

    # ---- basic geometry
    def line(self, p, d):
        A, M = self.F.add, self.F.mul
        return [(A[p[0]][M[t][d[0]]], A[p[1]][M[t][d[1]]], A[p[2]][M[t][d[2]]])
                for t in range(self.q)]

    def sub(self, a, b):
        A, N = self.F.add, self.F.neg
        return (A[a[0]][N[b[0]]], A[a[1]][N[b[1]]], A[a[2]][N[b[2]]])

    def normdir(self, v):
        lead = next(c for c in v if c)
        s = self.F.inv[lead]
        M = self.F.mul
        return (M[s][v[0]], M[s][v[1]], M[s][v[2]])

    def line_through(self, p, r):
        return self.line(p, self.normdir(self.sub(r, p)))

    def dot(self, n, p):
        A, M = self.F.add, self.F.mul
        return A[A[M[n[0]][p[0]]][M[n[1]][p[1]]]][M[n[2]][p[2]]]

    def rank(self, vecs):
        A, M, N, inv = self.F.add, self.F.mul, self.F.neg, self.F.inv
        rows = [list(v) for v in vecs]
        r = 0
        for c in range(3):
            piv = next((i for i in range(r, len(rows)) if rows[i][c]), None)
            if piv is None:
                continue
            rows[r], rows[piv] = rows[piv], rows[r]
            s = inv[rows[r][c]]
            rows[r] = [M[s][x] for x in rows[r]]
            for i in range(len(rows)):
                if i != r and rows[i][c]:
                    f = rows[i][c]
                    rows[i] = [A[rows[i][j]][N[M[f][rows[r][j]]]] for j in range(3)]
            r += 1
        return r

    def inverse(self, B):
        A, M, N, inv = self.F.add, self.F.mul, self.F.neg, self.F.inv
        rows = [list(B[i]) + [1 if j == i else 0 for j in range(3)] for i in range(3)]
        for c in range(3):
            piv = next(i for i in range(c, 3) if rows[i][c])
            rows[c], rows[piv] = rows[piv], rows[c]
            s = inv[rows[c][c]]
            rows[c] = [M[s][x] for x in rows[c]]
            for i in range(3):
                if i != c and rows[i][c]:
                    f = rows[i][c]
                    rows[i] = [A[rows[i][j]][N[M[f][rows[c][j]]]] for j in range(6)]
        return [row[3:] for row in rows]

    def matmul(self, X, Y):
        A, M = self.F.add, self.F.mul
        Z = [[0] * 3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                s = 0
                for k in range(3):
                    s = A[s][M[X[i][k]][Y[k][j]]]
                Z[i][j] = s
        return Z

    def matvec(self, X, v):
        A, M = self.F.add, self.F.mul
        return tuple(A[A[M[X[i][0]][v[0]]][M[X[i][1]][v[1]]]][M[X[i][2]][v[2]]] for i in range(3))

    # ---- invariants
    def invariants(self, S):
        S = set(S)
        q = self.q
        planes = {}
        for n in self.dirs:  # normals
            cnt = [0] * q
            for p in S:
                cnt[self.dot(n, p)] += 1
            for c in cnt:
                planes[c] = planes.get(c, 0) + 1
        full_lines = 0
        per_dir = {}
        for d in self.dirs:
            found = set()
            for p in S:
                L = self.line(p, d)
                if all(x in S for x in L):
                    found.add(frozenset(L))
            full_lines += len(found)
            per_dir[len(found)] = per_dir.get(len(found), 0) + 1
        return {"size": len(S), "plane_sizes": {str(k): planes[k] for k in sorted(planes)},
                "max_plane": max(planes), "full_planes": planes.get(q * q, 0),
                "full_lines": full_lines,
                "lines_per_direction": {str(k): per_dir[k] for k in sorted(per_dir)}}

    def colours(self, sets, rounds=3):
        info = []
        for S in sets:
            lt = {}
            for p in S:
                lt[p] = [[r for r in self.line(p, d) if r != p and r in S] for d in self.dirs]
            info.append(lt)
        col = [{p: 0 for p in S} for S in sets]
        for _ in range(rounds):
            raw = []
            for S, lt, c in zip(sets, info, col):
                raw.append({p: (c[p], tuple(sorted((len(o), tuple(sorted(c[r] for r in o)))
                                                   for o in lt[p]))) for p in S})
            vals = sorted(set(v for R in raw for v in R.values()))
            idx = {v: i for i, v in enumerate(vals)}
            col = [{p: idx[R[p]] for p in R} for R in raw]
        return col

    # ---- isomorphisms
    def isomorphisms(self, S, T, first_only=False, max_checks=3000000, max_seconds=60.0):
        """All AGammaL(3, q) maps g with g(S) = T. Returns dict with count, complete, maps
        (each map as [e, A, b]; at most 50 kept)."""
        S, T = set(map(tuple, S)), set(map(tuple, T))
        res = {"count": 0, "complete": True, "maps": [], "checks": 0, "seconds": 0.0}
        if len(S) != len(T):
            return res
        colS, colT = self.colours([S, T])
        if sorted(colS.values()) != sorted(colT.values()):
            return res
        cS, cT = {}, {}

        def pv(X, col, cache, p, r):
            key = (p, r) if p < r else (r, p)
            v = cache.get(key)
            if v is None:
                v = tuple(sorted(col[x] for x in self.line_through(p, r) if x in X))
                cache[key] = v
            return v

        base = []
        Ssorted = sorted(S)
        for _ in range(4):
            best = None
            for p in Ssorted:
                if p in base:
                    continue
                if base:
                    vecs = [self.sub(b, base[0]) for b in base[1:]] + [self.sub(p, base[0])]
                    if self.rank(vecs) < len(vecs):
                        continue
                est = 0
                for c in Ssorted:
                    if colS[c] != colS[p]:
                        continue
                    if all(pv(S, colS, cS, b, c) == pv(S, colS, cS, b, p) for b in base if b != c):
                        est += 1
                if best is None or est < best[0]:
                    best = (est, p)
            if best is None:
                raise ValueError("set spans less than 3 dimensions")
            base.append(best[1])
        pS = {(i, j): pv(S, colS, cS, base[i], base[j]) for i in range(4) for j in range(i + 1, 4)}
        byc = {}
        for c in sorted(T):
            byc.setdefault(colT[c], []).append(c)
        Bdata = []
        for f in self.gal:
            fb = [(f[b[0]], f[b[1]], f[b[2]]) for b in base]
            cols = [self.sub(fb[i], fb[0]) for i in (1, 2, 3)]
            Bm = [[cols[j][i] for j in range(3)] for i in range(3)]
            Bdata.append((self.inverse(Bm), fb[0]))
        A, N = self.F.add, self.F.neg
        # order the test points: rare colours first (fail fast)
        freq = {}
        for p in S:
            freq[colS[p]] = freq.get(colS[p], 0) + 1
        order = sorted(S, key=lambda p: (freq[colS[p]], p))
        t0 = time.time()

        def search():
            for c0 in byc.get(colS[base[0]], []):
                for c1 in byc.get(colS[base[1]], []):
                    if c1 == c0 or pv(T, colT, cT, c0, c1) != pS[0, 1]:
                        continue
                    for c2 in byc.get(colS[base[2]], []):
                        if c2 in (c0, c1) or pv(T, colT, cT, c0, c2) != pS[0, 2] \
                                or pv(T, colT, cT, c1, c2) != pS[1, 2]:
                            continue
                        if self.rank([self.sub(c1, c0), self.sub(c2, c0)]) < 2:
                            continue
                        for c3 in byc.get(colS[base[3]], []):
                            if c3 in (c0, c1, c2) or pv(T, colT, cT, c0, c3) != pS[0, 3] \
                                    or pv(T, colT, cT, c1, c3) != pS[1, 3] \
                                    or pv(T, colT, cT, c2, c3) != pS[2, 3]:
                                continue
                            d = [self.sub(c, c0) for c in (c1, c2, c3)]
                            if self.rank(d) < 3:
                                continue
                            Cm = [[d[j][i] for j in range(3)] for i in range(3)]
                            for e, f in enumerate(self.gal):
                                res["checks"] += 1
                                Bi, fb0 = Bdata[e]
                                Am = self.matmul(Cm, Bi)
                                w = self.matvec(Am, fb0)
                                bv = (A[c0[0]][N[w[0]]], A[c0[1]][N[w[1]]], A[c0[2]][N[w[2]]])
                                ok = True
                                for p in order:
                                    u = self.matvec(Am, (f[p[0]], f[p[1]], f[p[2]]))
                                    if (A[u[0]][bv[0]], A[u[1]][bv[1]], A[u[2]][bv[2]]) not in T:
                                        ok = False
                                        break
                                if ok:
                                    res["count"] += 1
                                    if len(res["maps"]) < 50:
                                        res["maps"].append([e, Am, list(bv)])
                                    if first_only:
                                        return
                            if res["checks"] > max_checks or time.time() - t0 > max_seconds:
                                res["complete"] = False
                                return
        search()
        res["seconds"] = round(time.time() - t0, 2)
        res["base"] = [list(b) for b in base]
        return res

    def apply(self, g, S):
        e, Am, bv = g
        f = self.gal[e]
        A = self.F.add
        out = set()
        for p in S:
            u = self.matvec(Am, (f[p[0]], f[p[1]], f[p[2]]))
            out.add((A[u[0]][bv[0]], A[u[1]][bv[1]], A[u[2]][bv[2]]))
        return out


def decode_q4_mask(h):
    """k34c encoding: a 64-bit mask, bit 16 z + 4 x + y for the point (x, y, z)."""
    m = int(h, 16)
    return sorted(((i % 16) // 4, i % 4, i // 16) for i in range(64) if (m >> i) & 1)
