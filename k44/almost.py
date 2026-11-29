# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k44: how small can an almost Kakeya set be over a field of even size?

An almost Kakeya set in F_q^(m+1) contains a line in every non-horizontal direction (1, u),
u in F_q^m (Bukh-Chao, arXiv:2108.00074, Sec. 3).  Choosing one line per direction means
choosing p : F_q^m -> F_q^m (the point of the line in the slice x = 0); the set is

    S(p) = { (t, p(u) + t u) : t in F_q, u in F_q^m },   |S(p)| = sum_t |Im(p + t I)|.

Bukh-Chao Theorem 1': |S| >= q^(m+1) / (2 - 1/q)^m.  Dvir's / KSS's / k42's almost Kakeya
sets have (q + m)(q/2)^m points (the shifted parabola map p(u)_j = u_j^2 + s_j u_j), whose
q^m coefficient m/2^m is twice the lower bound's m/2^(m+1).  Bukh and Chao: "It would be
interesting to close the gap."

Vectors of F_q^m are coded as integers: coordinate j occupies bits j h .. j h + h - 1 (field
codes, addition = XOR).  An F_2-linear p is given by the images of the m h basis vectors.
For such p, |Im(p + t I)| = q^m / |K_t| with K_t = ker(p + t I), and the K_t are pairwise
trivially intersecting (u in K_t and K_t' gives (t + t') u = 0).

Searches (see k44/RESULT.md for why each one is complete):
  * exhaustive over all 2^(m h)^2 linear maps when m h = 4  ((q, m) = (4, 2));
  * "normalised" enumeration: every linear p with cost below the construction has a kernel
    of dimension >= d0 at some t0 and one of dimension >= d1 at some t1 != t0; moving
    (t0, t1) to (0, 1) by p -> lam (p + s I) and W0 = K_0 to an orbit representative under
    the semilinear group, p is 0 on W0, the identity on W1 and free on a complement;
  * simulated annealing over ALL maps p (no linearity).
"""
import random
import time
from collections import Counter
from itertools import product
from math import exp

POLY = {4: 0b111, 8: 0b1011, 16: 0b10011}


class Field:
    def __init__(self, q):
        h = q.bit_length() - 1
        if 1 << h != q or q not in POLY:
            raise ValueError("q must be 4, 8 or 16")
        self.q, self.h = q, h
        poly = POLY[q]
        mul = [[0] * q for _ in range(q)]
        for x in range(q):
            for y in range(q):
                r, a, b = 0, x, y
                while b:
                    if b & 1:
                        r ^= a
                    b >>= 1
                    a <<= 1
                    if a & q:
                        a ^= poly
                mul[x][y] = r
        self.mul = mul
        self.sq = [mul[x][x] for x in range(q)]
        self.tr = [0] * q
        for x in range(q):
            y, s = x, 0
            for _ in range(h):
                s ^= y
                y = mul[y][y]
            self.tr[x] = s  # absolute trace, 0 or 1


class Space:
    """F_q^m coded as integers 0 .. q^m - 1."""

    def __init__(self, F, m):
        self.F, self.q, self.h, self.m = F, F.q, F.h, m
        self.N = F.q ** m
        self.dim = m * F.h
        q, h, N = F.q, F.h, self.N
        self.smul = []
        for t in range(q):
            row = [0] * N
            for u in range(N):
                v = 0
                for j in range(m):
                    uj = (u >> (j * h)) & (q - 1)
                    v |= F.mul[t][uj] << (j * h)
                row[u] = v
            self.smul.append(row)

    def coords(self, u):
        q, h = self.q, self.h
        return tuple((u >> (j * h)) & (q - 1) for j in range(self.m))

    def frob(self, u):
        q, h, F = self.q, self.h, self.F
        v = 0
        for j in range(self.m):
            v |= F.sq[(u >> (j * h)) & (q - 1)] << (j * h)
        return v

    def apply_matrix(self, M, u):
        """M is an m x m list of field codes; returns M u."""
        q, h, F = self.q, self.h, self.F
        c = self.coords(u)
        v = 0
        for i in range(self.m):
            s = 0
            for j in range(self.m):
                s ^= F.mul[M[i][j]][c[j]]
            v |= s << (i * h)
        return v


# ------------------------------------------------------------------ maps and their cost
def table_from_images(space, img):
    """Full table of the F_2-linear map with basis images img (length space.dim)."""
    N = space.N
    pt = [0] * N
    for u in range(1, N):
        low = u & -u
        pt[u] = pt[u ^ low] ^ img[low.bit_length() - 1]
    return pt


def images_from_table(space, pt):
    return [pt[1 << i] for i in range(space.dim)]


def kernel_sizes(space, pt):
    """|ker(p + t I)| for every t (pt must be the table of a linear map)."""
    N = space.N
    return [sum(1 for u in range(N) if pt[u] == st[u]) for st in space.smul]


def cost_linear(space, pt):
    N = space.N
    return sum(N // k for k in kernel_sizes(space, pt))


def size_of(space, pt):
    """|S(p)| counted literally, for any map table pt (linear or not)."""
    S = set()
    for t, st in enumerate(space.smul):
        for u in range(space.N):
            S.add((t, pt[u] ^ st[u]))
    return len(S)


def slice_sizes(space, pt):
    return [len({pt[u] ^ st[u] for u in range(space.N)}) for st in space.smul]


def check_almost_kakeya(space, pt):
    """Literal check: the built set contains the line {(t, p(u) + t u)} for every u."""
    S = set()
    for t, st in enumerate(space.smul):
        for u in range(space.N):
            S.add((t, pt[u] ^ st[u]))
    for u in range(space.N):
        for t, st in enumerate(space.smul):
            if (t, pt[u] ^ st[u]) not in S:
                return False
    return True


def shifted_parabola(space):
    """p(u)_j = u_j^2 + s_j u_j with s_j = field code j (the k42 / shifted-Dvir map)."""
    F, q, h, m = space.F, space.q, space.h, space.m
    pt = [0] * space.N
    for u in range(space.N):
        v = 0
        for j in range(m):
            uj = (u >> (j * h)) & (q - 1)
            v |= (F.sq[uj] ^ F.mul[j][uj]) << (j * h)
        pt[u] = v
    return pt


def construction_size(q, m):
    return (q + m) * (q // 2) ** m


def bukh_chao(q, m):
    """ceil(q^(m+1) / (2 - 1/q)^m) = ceil(q^(2m+1) / (2q - 1)^m)."""
    num, den = q ** (2 * m + 1), (2 * q - 1) ** m
    return -(-num // den)


# ------------------------------------------------------------------ exhaustive (small)
def exhaustive_linear(space):
    """All F_2-linear maps; only sensible for space.dim <= 4."""
    N = space.N
    hist = Counter()
    best, count, arg = None, 0, None
    for img in product(range(N), repeat=space.dim):
        c = cost_linear(space, table_from_images(space, img))
        hist[c] += 1
        if best is None or c < best:
            best, count, arg = c, 1, list(img)
        elif c == best:
            count += 1
    return {"best": best, "count": count, "example": arg,
            "histogram": {str(k): v for k, v in sorted(hist.items())},
            "maps": sum(hist.values())}


# ------------------------------------------------------------------ subspaces of F_2^dim
def elements(mask):
    out, u = [], 0
    while mask:
        if mask & 1:
            out.append(u)
        mask >>= 1
        u += 1
    return out


def subspaces_by_dim(N, dmax):
    by_dim = {0: {1}}
    for d in range(dmax):
        nxt = set()
        for S in by_dim[d]:
            els = elements(S)
            for v in range(1, N):
                if (S >> v) & 1:
                    continue
                T = S
                for e in els:
                    T |= 1 << (e ^ v)
                nxt.add(T)
        by_dim[d + 1] = nxt
    return by_dim


def semilinear_generators(space):
    """Permutations of F_q^m generating Gamma L(m, q): transvection, permutations,
    a diagonal scalar, Frobenius."""
    q, m, N = space.q, space.m, space.N
    gens = []

    def ident():
        return [[1 if i == j else 0 for j in range(m)] for i in range(m)]

    E = ident()
    E[0][1] = 1                      # (u_1 + u_2, u_2, ...)
    gens.append([space.apply_matrix(E, u) for u in range(N)])
    P = [[0] * m for _ in range(m)]  # cyclic shift of coordinates
    for i in range(m):
        P[i][(i + 1) % m] = 1
    gens.append([space.apply_matrix(P, u) for u in range(N)])
    if m > 2:
        Sw = ident()
        Sw[0][0] = Sw[1][1] = 0
        Sw[0][1] = Sw[1][0] = 1
        gens.append([space.apply_matrix(Sw, u) for u in range(N)])
    D = ident()
    D[0][0] = 2                      # a primitive element (code 2 = x) for the polys used
    gens.append([space.apply_matrix(D, u) for u in range(N)])
    gens.append([space.frob(u) for u in range(N)])
    return gens


def orbit_reps(masks, perms):
    seen, reps, sizes = set(), [], []
    for S in sorted(masks):
        if S in seen:
            continue
        reps.append(S)
        seen.add(S)
        stack, size = [S], 1
        while stack:
            T = stack.pop()
            els = elements(T)
            for pm in perms:
                U = 0
                for e in els:
                    U |= 1 << pm[e]
                if U not in seen:
                    seen.add(U)
                    stack.append(U)
                    size += 1
        sizes.append(size)
    return reps, sizes


# ------------------------------------------------------------------ normalised enumeration
def normalised_search(space, d0, d1, max_seconds=300.0):
    """All F_2-linear p with ker(p) containing a d0-space W0 (up to Gamma L(m, q)) and
    ker(p + I) containing a d1-space W1, p free on a complement of W0 + W1.
    Returns the minimum cost and how many (W0 rep, W1, free part) attain it."""
    T0 = time.time()
    N, q, smul = space.N, space.q, space.smul
    subs = subspaces_by_dim(N, max(d0, d1))
    gens = semilinear_generators(space)
    reps, orbit_sizes = orbit_reps(subs[d0], gens)
    W1s = sorted(subs[d1])
    free_dim = space.dim - d0 - d1
    if free_dim < 0:
        raise ValueError("d0 + d1 exceeds the dimension")
    best, count, arg = None, 0, None
    pairs = 0
    hist = Counter()
    complete = True
    for W0 in reps:
        els0 = elements(W0)
        for W1 in W1s:
            if W0 & W1 != 1:
                continue
            pairs += 1
            els1 = elements(W1)
            pU = {}
            for a in els0:
                for b in els1:
                    pU[a ^ b] = b
            # complement basis: greedily pick vectors outside the span so far
            comp = []
            span = set(pU)
            for x in range(1, N):
                if x in span:
                    continue
                comp.append(x)
                span |= {s ^ x for s in span}
                if len(comp) == free_dim:
                    break
            base = [sum(1 for w, pw in pU.items() if pw == st[w]) for st in smul]
            if free_dim == 0:
                c = sum(N // b for b in base)
                hist[c] += 1
                if best is None or c < best:
                    best, count, arg = c, 1, (W0, W1, [])
                elif c == best:
                    count += 1
                continue
            if free_dim == 1:
                c0 = comp[0]
                cnt = [Counter() for _ in range(q)]
                for t, st in enumerate(smul):
                    ct = cnt[t]
                    for w, pw in pU.items():
                        ct[st[c0 ^ w] ^ pw] += 1
                keys = set()
                for ct in cnt:
                    keys |= set(ct)
                for v in range(N):
                    if v in keys:
                        c = sum(N // (base[t] + cnt[t].get(v, 0)) for t in range(q))
                    else:
                        c = sum(N // b for b in base)
                    hist[c] += 1
                    if best is None or c < best:
                        best, count, arg = c, 1, (W0, W1, [v])
                    elif c == best:
                        count += 1
            else:
                # general free part: enumerate all images of the complement basis
                for vs in product(range(N), repeat=free_dim):
                    pt = dict(pU)
                    for ci, v in zip(comp, vs):
                        for w, pw in list(pt.items()):
                            pt[w ^ ci] = pw ^ v
                    c = sum(N // sum(1 for w in range(N) if pt[w] == st[w]) for st in smul)
                    hist[c] += 1
                    if best is None or c < best:
                        best, count, arg = c, 1, (W0, W1, list(vs))
                    elif c == best:
                        count += 1
            if time.time() - T0 > max_seconds:
                complete = False
                break
        if not complete:
            break
    # rebuild the best map as a full table
    W0, W1, vs = arg
    pt = {}
    for a in elements(W0):
        for b in elements(W1):
            pt[a ^ b] = b
    comp = []
    span = set(pt)
    for x in range(1, N):
        if x in span:
            continue
        comp.append(x)
        span |= {s ^ x for s in span}
        if len(comp) == free_dim:
            break
    for ci, v in zip(comp, vs):
        for w, pw in list(pt.items()):
            pt[w ^ ci] = pw ^ v
    table = [pt[u] for u in range(N)]
    return {"d0": d0, "d1": d1, "reps": len(reps), "orbit_sizes": orbit_sizes,
            "subspaces": {str(d): len(subs[d]) for d in subs}, "pairs": pairs,
            "best": best, "count": count, "complete": complete,
            "histogram": {str(k): v for k, v in sorted(hist.items())},
            "example_images": images_from_table(space, table),
            "example_kernel_sizes": kernel_sizes(space, table),
            "seconds": round(time.time() - T0, 1)}


# ------------------------------------------------------------------ annealing over all maps
def anneal(space, seconds, seed, t_hi=1.2, t_lo=0.08, restart_after=200000):
    """Simulated annealing over all maps p : F_q^m -> F_q^m, cost = sum_t |Im(p + t I)|."""
    rng = random.Random(seed)
    N, q, smul = space.N, space.q, space.smul
    T0 = time.time()
    run_bests = []
    best, bestp = None, None
    while time.time() - T0 < seconds:
        p = [rng.randrange(N) for _ in range(N)]
        cnt = [[0] * N for _ in range(q)]
        for t in range(q):
            st, ct = smul[t], cnt[t]
            for u in range(N):
                ct[p[u] ^ st[u]] += 1
        cost = sum(sum(1 for y in ct if y) for ct in cnt)
        rb, rbp = cost, p[:]
        steps = 0
        while steps < restart_after and time.time() - T0 < seconds:
            steps += 1
            frac = steps / restart_after
            temp = t_hi * (t_lo / t_hi) ** frac
            u = rng.randrange(N)
            v = rng.randrange(N)
            old = p[u]
            if v == old:
                continue
            delta = 0
            for t in range(q):
                su, ct = smul[t][u], cnt[t]
                if ct[old ^ su] == 1:
                    delta -= 1
                if ct[v ^ su] == 0:
                    delta += 1
            if delta <= 0 or rng.random() < exp(-delta / temp):
                for t in range(q):
                    su, ct = smul[t][u], cnt[t]
                    ct[old ^ su] -= 1
                    ct[v ^ su] += 1
                p[u] = v
                cost += delta
                if cost < rb:
                    rb, rbp = cost, p[:]
        run_bests.append(rb)
        if best is None or rb < best:
            best, bestp = rb, rbp
    return {"best": best, "runs": len(run_bests),
            "run_best_histogram": {str(k): v for k, v in sorted(Counter(run_bests).items())},
            "best_table": bestp, "best_slice_sizes": slice_sizes(space, bestp),
            "seconds": round(time.time() - T0, 1)}
