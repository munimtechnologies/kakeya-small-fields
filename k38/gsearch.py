# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38 gsearch: symmetric local search for small Kakeya sets in F_q^3.

Unrestricted local search (ils2.py) found a 174-point Kakeya set in F_8^3, but it never finds
the structured Kopparty-Saraf-Sudan set from a random start, and at q = 16 it stays far above
it (1730 against 1216). Structured sets are isolated optima. So here the search space is
restricted to sets that are invariant under a chosen group G of affine (semilinear) maps:

* the 3-space directions fall into G-orbits; for one representative direction k of each orbit
  we choose one line of direction k, and the set is the union of the G-orbits of the chosen
  lines (so it contains a line in every direction of every orbit: it is a Kakeya set);
* the search is the iterated local search of ils2.py over these choices (move one choice to the
  line whose G-orbit adds the fewest new points; random kicks; Metropolis acceptance).

With G trivial this is exactly the unrestricted search. Groups are given by generators
x -> A phi^e(x) + b (phi = Frobenius, applied to each coordinate) and closed by
breadth-first products of point permutations. Point index x + q y + q^2 z and the line tables
are those of ils2.py. Supports binary q = 4, 8, 16 and every prime q.
"""
import math
import random
import time

import ils2

BINARY = {4: (2, 0b111), 8: (3, 0b1011), 16: (4, 0b10011)}


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


class Field:
    def __init__(self, q):
        self.q = q
        if q in BINARY:
            k, mod = BINARY[q]
            self.char, self.k = 2, k

            def m(a, b):
                r = 0
                while b:
                    if b & 1:
                        r ^= a
                    b >>= 1
                    a <<= 1
                    if (a >> k) & 1:
                        a ^= mod
                return r
            self.add = [[a ^ b for b in range(q)] for a in range(q)]
            self.mul = [[m(a, b) for b in range(q)] for a in range(q)]
        elif is_prime(q):
            self.char, self.k = q, 1
            self.add = [[(a + b) % q for b in range(q)] for a in range(q)]
            self.mul = [[(a * b) % q for b in range(q)] for a in range(q)]
        else:
            raise ValueError("unsupported q")
        r = range(q)
        self.neg = [next(b for b in r if self.add[a][b] == 0) for a in r]
        inv = [None]
        for a in range(1, q):
            c = [b for b in r if self.mul[a][b] == 1]
            if len(c) != 1:
                raise AssertionError("not a field")
            inv.append(c[0])
        self.inv = inv
        self.sq = [self.mul[a][a] for a in r]
        self.prim = self._primitive()
        pw = [1]
        for _ in range(q - 2):
            pw.append(self.mul[pw[-1]][self.prim])
        if sorted(pw) != list(range(1, q)):
            raise AssertionError("primitive element wrong")
        self.pw = pw

    def _primitive(self):
        q = self.q
        for g in range(2, q):
            x, n = g, 1
            while x != 1:
                x = self.mul[x][g]
                n += 1
            if n == q - 1:
                return g
        return 1  # q = 2

    def power(self, e):
        """lambda^e for the fixed primitive element lambda (e taken mod q - 1)."""
        return self.pw[e % (self.q - 1)]

    def frob(self, e):
        """The map x -> x^(2^e) as a list (identity for prime q or e = 0)."""
        f = list(range(self.q))
        if self.char == 2:
            for _ in range(e % self.k):
                f = [self.mul[x][x] for x in f]
        return f


# ---------------------------------------------------------------- groups

def affine_perm(F, A, b, e):
    """Permutation of point indices for x -> A phi^e(x) + b."""
    q, add, mul = F.q, F.add, F.mul
    fr = F.frob(e)
    perm = [0] * (q ** 3)
    for z in range(q):
        for y in range(q):
            for x in range(q):
                v = (fr[x], fr[y], fr[z])
                w = []
                for i in range(3):
                    s = b[i]
                    for j in range(3):
                        s = add[s][mul[A[i][j]][v[j]]]
                    w.append(s)
                perm[x + q * y + q * q * z] = w[0] + q * w[1] + q * q * w[2]
    if sorted(perm) != list(range(q ** 3)):
        raise ValueError("generator is not a bijection")
    return perm


def closure(gens, cap):
    """All products of the generator permutations; None if more than cap elements."""
    n = len(gens[0])
    ident = tuple(range(n))
    seen = {ident}
    frontier = [ident]
    while frontier:
        nxt = []
        for h in frontier:
            for g in gens:
                c = tuple(g[i] for i in h)  # point i -> g(h(i))
                if c not in seen:
                    seen.add(c)
                    nxt.append(c)
                    if len(seen) > cap:
                        return None
        frontier = nxt
    return sorted(seen)


I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
ZERO = [0, 0, 0]


def diag(F, a, b, c):
    return ([[F.power(a), 0, 0], [0, F.power(b), 0], [0, 0, F.power(c)]], ZERO, 0)


def frob_gen(F):
    return (I3, ZERO, 1)


SWAP_XY = ([[0, 1, 0], [1, 0, 0], [0, 0, 1]], ZERO, 0)
SWAP_YZ = ([[1, 0, 0], [0, 0, 1], [0, 1, 0]], ZERO, 0)
CYCLE = ([[0, 1, 0], [0, 0, 1], [1, 0, 0]], ZERO, 0)


def kss_shear(F, a, b):
    """(x, y, z) -> (x + a z + a^2, y + b z + b^2, z), a symmetry of the KSS set (even q)."""
    return ([[1, 0, a], [0, 1, b], [0, 0, 1]], [F.sq[a], F.sq[b], 0], 0)


def menu(F, seed):
    """Ordered list of (name, generators). Special groups first, then shuffled tori."""
    q = F.q
    n = q - 1
    out = []
    if F.char == 2:
        out += [
            ("kss_scale", [diag(F, 2, 2, 1)]),
            ("kss_scale_frob", [diag(F, 2, 2, 1), frob_gen(F)]),
            ("kss_scale_swap", [diag(F, 2, 2, 1), SWAP_XY]),
            ("kss_scale_frob_swap", [diag(F, 2, 2, 1), frob_gen(F), SWAP_XY]),
            ("kss_shear_10_01", [kss_shear(F, 1, 0), kss_shear(F, 0, 1)]),
            ("kss_shear_scale", [kss_shear(F, 1, 0), kss_shear(F, 0, 1), diag(F, 2, 2, 1)]),
            ("frob", [frob_gen(F)]),
            ("frob_swap", [frob_gen(F), SWAP_XY]),
            ("cycle_scalar", [CYCLE, diag(F, 1, 1, 1)]),
            ("cycle_frob", [CYCLE, frob_gen(F)]),
        ]
    else:
        h = n // 2
        out += [
            ("st_scale", [diag(F, 1, 2, 2)]),
            ("st_scale_swapyz", [diag(F, 1, 2, 2), SWAP_YZ]),
            ("negx_swapyz", [diag(F, h, 0, 0), SWAP_YZ]),
            ("kss_like_scale", [diag(F, 2, 2, 1)]),
            ("kss_like_scale_swap", [diag(F, 2, 2, 1), SWAP_XY]),
            ("scalar", [diag(F, 1, 1, 1)]),
            ("cycle_scalar", [CYCLE, diag(F, 1, 1, 1)]),
            ("negx", [diag(F, h, 0, 0)]),
            ("negxy", [diag(F, h, h, 0)]),
            ("cycle", [CYCLE]),
        ]
    tori = []
    for a in range(n):
        for b in range(n):
            tori.append(("t_%d_%d_1" % (a, b), [diag(F, a, b, 1)]))
            if F.char == 2:
                tori.append(("t_%d_%d_1_frob" % (a, b), [diag(F, a, b, 1), frob_gen(F)]))
            else:
                tori.append(("t_%d_%d_2" % (a, b), [diag(F, a, b, 2)]))
    # proper subgroups of the torus (orders dividing q - 1)
    for d in range(2, n):
        if n % d == 0:
            for a in range(0, n, d):
                for b in range(0, n, d):
                    tori.append(("t_%d_%d_%d" % (a, b, d), [diag(F, a, b, d)]))
    random.Random(seed).shuffle(tori)
    return out + tori


# ---------------------------------------------------------------- search

def dir_index(F, v):
    """Index of the direction of the non-zero vector v in ils2.build_lines order."""
    q, mul, inv = F.q, F.mul, F.inv
    x, y, z = v
    if z:
        s = inv[z]
        return mul[s][x] + q * mul[s][y]
    if x:
        s = inv[x]
        return q * q + mul[s][y]
    if y:
        return q * q + q
    raise ValueError("zero vector")


def coords(i, q):
    return (i % q, (i // q) % q, i // (q * q))


class GSearch:
    def __init__(self, F, lines, elems, rng):
        self.F, self.q, self.rng = F, F.q, rng
        q = F.q
        self.n = q ** 3
        self.lines = lines
        nd = len(lines)
        add, neg = F.add, F.neg
        # direction orbits
        dimg = []
        for g in elems:
            row = []
            for k in range(nd):
                L = lines[k][0]
                a, b = coords(g[L[0]], q), coords(g[L[1]], q)
                row.append(dir_index(F, tuple(add[b[i]][neg[a[i]]] for i in range(3))))
            dimg.append(row)
        orbit_of = [None] * nd
        reps, orbits = [], []
        for k in range(nd):
            if orbit_of[k] is None:
                orb = sorted(set(row[k] for row in dimg))
                for d in orb:
                    if orbit_of[d] is not None:
                        raise AssertionError("direction orbits overlap")
                    orbit_of[d] = len(reps)
                reps.append(k)
                orbits.append(orb)
        if sum(len(o) for o in orbits) != nd:
            raise AssertionError("direction orbits do not partition")
        self.reps, self.orbits, self.order = reps, orbits, len(elems)
        # G-orbit of every line in a representative direction
        self.M, self.P = [], []
        for k in reps:
            Mk, Pk = [], []
            for L in lines[k]:
                imgs = {}
                for g in elems:
                    pts = [g[p] for p in L]
                    m = 0
                    for p in pts:
                        m |= 1 << p
                    if m not in imgs:
                        imgs[m] = pts
                mm = 0
                allp = []
                for m, pts in imgs.items():
                    mm |= m
                    allp.extend(pts)
                Mk.append(mm)
                Pk.append(allp)
            self.M.append(Mk)
            self.P.append(Pk)
        self.no = len(reps)
        self.nl = q * q
        self.choice = None

    def kss_choice(self):
        q, sq = self.q, self.F.sq
        return [(sq[k % q] + q * sq[k // q]) if k < q * q else 0 for k in self.reps]

    def random_choice(self):
        return [self.rng.randrange(self.nl) for _ in range(self.no)]

    def load(self, choice):
        self.choice = list(choice)
        cnt = [0] * self.n
        cov = 0
        for o, j in enumerate(self.choice):
            for p in self.P[o][j]:
                cnt[p] += 1
            cov |= self.M[o][j]
        self.cnt, self.cov = cnt, cov
        self.size = cov.bit_count()

    def points(self):
        return [p for p in range(self.n) if self.cnt[p]]

    def _remove(self, o):
        cnt = self.cnt
        for p in self.P[o][self.choice[o]]:
            cnt[p] -= 1
            if cnt[p] == 0:
                self.cov &= ~(1 << p)
                self.size -= 1

    def _add(self, o, j):
        cnt = self.cnt
        for p in self.P[o][j]:
            if cnt[p] == 0:
                self.cov |= 1 << p
                self.size += 1
            cnt[p] += 1
        self.choice[o] = j

    def best_response(self, o):
        self._remove(o)
        nc = ~self.cov
        new = [(m & nc).bit_count() for m in self.M[o]]
        low = min(new)
        cands = [j for j, v in enumerate(new) if v == low]
        self._add(o, cands[self.rng.randrange(len(cands))])

    def descend(self, max_passes=40):
        order = list(range(self.no))
        for _ in range(max_passes):
            s0 = self.size
            self.rng.shuffle(order)
            for o in order:
                self.best_response(o)
            if self.size >= s0:
                break

    def kick(self, m):
        for _ in range(m):
            o = self.rng.randrange(self.no)
            self._remove(o)
            self._add(o, self.rng.randrange(self.nl))

    def ils(self, start, seconds, temperature=0.6, kick_max=6, restart_after=600):
        t0 = time.time()
        self.load(start)
        start_size = self.size
        self.descend()
        cur, cur_size = list(self.choice), self.size
        best, best_size, best_at = list(self.choice), self.size, time.time() - t0
        kmax = max(1, min(kick_max, self.no // 2))
        iters = last = 0
        while time.time() - t0 < seconds:
            iters += 1
            self.kick(self.rng.randint(1, kmax))
            self.descend()
            s = self.size
            if s < best_size:
                best, best_size, best_at = list(self.choice), s, time.time() - t0
                last = iters
            if s <= cur_size or self.rng.random() < math.exp(-(s - cur_size) / temperature):
                cur, cur_size = list(self.choice), s
            else:
                self.load(cur)
            if iters - last > restart_after:
                self.load(best)
                cur, cur_size = list(best), best_size
                last = iters
        self.load(best)
        if self.size != best_size:
            raise AssertionError("best state does not reload to its size")
        union = 0
        for o, j in enumerate(best):
            union |= self.M[o][j]
        if union.bit_count() != best_size:
            raise AssertionError("union recount differs")
        return {"start_size": start_size, "best_size": best_size,
                "best_found_after_s": round(best_at, 2), "iterations": iters,
                "best_choice": list(best),
                "best_points": [list(coords(p, self.q)) for p in self.points()]}


def run_field(q, budget, per_group, seed, trivial_runs=0, trivial_seconds=0.0, cap=None,
              log=None):
    """Search F_q^3: optional unrestricted runs, then the group menu until the budget is spent.
    Returns a dict with per-run summaries and the best set found."""
    t0 = time.time()
    F = Field(q)
    dirs, lines = ils2.build_lines(F)
    if cap is None:
        cap = max(50, 2500000 // q ** 3)
    runs = []
    best = None

    def note(name, order, no, res, extra=None):
        nonlocal best
        rec = {"group": name, "order": order, "orbits": no, "best_size": res["best_size"],
               "start_size": res["start_size"], "found_after_s": res["best_found_after_s"],
               "iterations": res["iterations"]}
        if extra:
            rec.update(extra)
        runs.append(rec)
        if best is None or res["best_size"] < best["size"]:
            best = {"size": res["best_size"], "group": name, "order": order,
                    "points": res["best_points"], "choice": res["best_choice"]}
        if log:
            log(q, rec)

    ident = [tuple(range(q ** 3))]
    if trivial_runs:
        gs = GSearch(F, lines, ident, random.Random(seed))
        for r in range(trivial_runs):
            gs.rng = random.Random(seed * 100 + r)
            res = gs.ils(gs.random_choice(), trivial_seconds)
            note("trivial", 1, gs.no, res, {"seed": seed * 100 + r})
    seen = set()
    skipped = 0
    for gi, (name, gens) in enumerate(menu(F, seed)):
        if time.time() - t0 > budget:
            break
        perms = [affine_perm(F, *g) for g in gens]
        elems = closure(perms, cap)
        if elems is None:
            skipped += 1
            continue
        key = hash(tuple(sorted(hash(e) for e in elems)))
        if key in seen:
            continue
        seen.add(key)
        gs = GSearch(F, lines, elems, random.Random(seed + 7919 * gi))
        res = gs.ils(gs.random_choice(), per_group)
        note(name, len(elems), gs.no, res, {"start": "random"})
        if F.char == 2 and name.startswith("kss"):
            ks = gs.kss_choice()
            res = gs.ils(ks, per_group)
            note(name, len(elems), gs.no, res, {"start": "kss"})
    return {"q": q, "runs": runs, "best": best, "groups_tried": len(seen),
            "groups_skipped_too_large": skipped, "seconds": round(time.time() - t0, 1)}
