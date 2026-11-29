# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k39 kcomp: the planar completion problem behind the Station's Kakeya sets in F_p^3.

The Station family (Chung, Du, Wesley, arXiv:2608.23691, Section 6.1) for odd primes p is

    K_p = {(x, y, z) : x^2 + 4y in S, x^2 + 4z in S}  (S = the squares of F_p, including 0)
          + p + 1 lines in the plane x = 0: (0, t, c t + c/(c - 1)) for c != 1, (0, t, t), (0, 0, z),

with |K_p| = (2p^3 + 7p^2 + 3)/8 for p = 3 mod 4 and (2p^3 + 7p^2 - 1)/8 for p = 1 mod 4.

Piece 1 (the quadratic-residue part) is the union of the p^2 lines (u, a u + a^2, b u + b^2),
one in every direction (1, a, b): on that line x^2 + 4y = (u + 2a)^2 and x^2 + 4z = (u + 2b)^2.
Its slice x = x0 is A x A with A = S - x0^2/4, so it has p ((p + 1)/2)^2 points, and all of its
slices are translates of the slice S x S at x = 0 (translation by (c, c) keeps directions).

The p + 1 remaining directions (0, 1, c), (0, 0, 1) lie in the planes x = const. A line there
in slice x0 meets piece 1 exactly in its slice, so the cheapest way to finish piece 1 to a
Kakeya set is the PLANAR problem

    completion(p) = min over one line L_d per direction d of AG(2, p) of |(L_0 u ... u L_p) \\ (S x S)|,

and the best set of this shape has p ((p + 1)/2)^2 + completion(p) points. (Splitting the lines
over several slices can only lose shared points, since all slices are translates.) The Station's
choice gives (3p^2 - 2p + 3)/8 (p = 3 mod 4) or (3p^2 - 2p - 1)/8 (p = 1 mod 4). The union of
p + 1 lines in different directions is a planar Kakeya set, so by Blokhuis-Mazzocca it has at
least p(p+1)/2 + (p-1)/2 points; hence completion(p) >= p(p+1)/2 + (p-1)/2 - ((p+1)/2)^2.

This module: the plane, the Station choice, an iterated local search and an exact branch and
bound for completion(p), and an independent full Kakeya check of the 3-dimensional set.
Plane coordinates are (y, z) with point index y + p z. Direction d = c in 0..p-1 has the lines
z = c y + e (choice e), direction d = p has the lines y = e.
"""
import math
import random
import time


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def squares(p):
    return set((x * x) % p for x in range(p))


def station_formula(p):
    if p % 4 == 3:
        return (2 * p ** 3 + 7 * p ** 2 + 3) // 8
    return (2 * p ** 3 + 7 * p ** 2 - 1) // 8


def piece1_size(p):
    return p * ((p + 1) // 2) ** 2


def station_completion_formula(p):
    return station_formula(p) - piece1_size(p)


def bm_lower_bound(p):
    """Blokhuis-Mazzocca planar Kakeya bound minus |S x S|."""
    return p * (p + 1) // 2 + (p - 1) // 2 - ((p + 1) // 2) ** 2


def trivial_lower_bound(p):
    """p + 1 lines in distinct directions cover at least p(p+1) - C(p+1, 2) points."""
    return p * (p + 1) - (p + 1) * p // 2 - ((p + 1) // 2) ** 2


def plane_lines(p):
    out = []
    for c in range(p):
        out.append([tuple(t + p * ((c * t + e) % p) for t in range(p)) for e in range(p)])
    out.append([tuple(e + p * t for t in range(p)) for e in range(p)])
    return out


def grid_mask(p):
    S = squares(p)
    m = 0
    for y in S:
        for z in S:
            m |= 1 << (y + p * z)
    return m


def station_choice(p):
    ch = []
    for c in range(p):
        if c == 1:
            ch.append(0)
        else:
            ch.append((c * pow(c - 1, p - 2, p)) % p)
    ch.append(0)
    return ch


class Comp:
    def __init__(self, p, seed=1):
        if not is_prime(p) or p < 3:
            raise ValueError("odd prime needed")
        self.p = p
        self.rng = random.Random(seed)
        self.S = squares(p)
        self.G = grid_mask(p)
        self.lines = plane_lines(p)
        self.nd = p + 1
        self.nl = p
        self.n = p * p
        G = self.G
        self.P = [[[x for x in L if not (G >> x) & 1] for L in ch] for ch in self.lines]
        self.M = [[sum(1 << x for x in L) for L in ch] for ch in self.P]
        self.choice = None

    def value(self, choice):
        m = 0
        for d, e in enumerate(choice):
            m |= self.M[d][e]
        return m.bit_count()

    def random_choice(self):
        return [self.rng.randrange(self.nl) for _ in range(self.nd)]

    def load(self, choice):
        self.choice = list(choice)
        cnt = [0] * self.n
        cov = 0
        for d, e in enumerate(self.choice):
            for x in self.P[d][e]:
                cnt[x] += 1
            cov |= self.M[d][e]
        self.cnt, self.cov = cnt, cov
        self.size = cov.bit_count()

    def _remove(self, d):
        cnt = self.cnt
        for x in self.P[d][self.choice[d]]:
            cnt[x] -= 1
            if cnt[x] == 0:
                self.cov &= ~(1 << x)
                self.size -= 1

    def _add(self, d, e):
        cnt = self.cnt
        for x in self.P[d][e]:
            if cnt[x] == 0:
                self.cov |= 1 << x
                self.size += 1
            cnt[x] += 1
        self.choice[d] = e

    def best_response(self, d):
        self._remove(d)
        nc = ~self.cov
        new = [(m & nc).bit_count() for m in self.M[d]]
        low = min(new)
        cands = [e for e, v in enumerate(new) if v == low]
        self._add(d, cands[self.rng.randrange(len(cands))])

    def descend(self, max_passes=60):
        order = list(range(self.nd))
        for _ in range(max_passes):
            s0 = self.size
            self.rng.shuffle(order)
            for d in order:
                self.best_response(d)
            if self.size >= s0:
                break

    def kick(self, m):
        for _ in range(m):
            d = self.rng.randrange(self.nd)
            self._remove(d)
            self._add(d, self.rng.randrange(self.nl))

    def ils(self, start, seconds, temperature=0.6, kick_max=4, restart_after=400):
        t0 = time.time()
        self.load(start)
        start_value = self.size
        self.descend()
        cur, cur_size = list(self.choice), self.size
        best, best_size, best_at = list(self.choice), self.size, time.time() - t0
        kmax = max(1, min(kick_max, self.nd // 2))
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
        if self.value(best) != best_size:
            raise AssertionError("best choice does not recount to its value")
        return {"start_value": start_value, "best_value": best_size, "best_choice": list(best),
                "found_after_s": round(best_at, 2), "iterations": iters}

    def describe(self, choice):
        """Structure of a completion: per-line grid hits, multiplicities, concurrency."""
        p, G = self.p, self.G
        cnt_all = [0] * self.n
        per_line = []
        for d, e in enumerate(choice):
            L = self.lines[d][e]
            for x in L:
                cnt_all[x] += 1
            per_line.append({"direction": ("slope %d" % d) if d < p else "vertical",
                             "e": e, "grid_hits": p - len(self.P[d][e]),
                             "outside_grid": len(self.P[d][e])})
        h_out, h_in = {}, {}
        for x in range(self.n):
            k = cnt_all[x]
            if k == 0:
                continue
            h = h_in if (G >> x) & 1 else h_out
            h[k] = h.get(k, 0) + 1
        covered_grid = sum(h_in.values())
        rich = [[x % p, x // p, cnt_all[x]] for x in range(self.n) if cnt_all[x] >= 3]
        return {"lines": per_line,
                "outside_points_by_multiplicity": {str(k): h_out[k] for k in sorted(h_out)},
                "grid_points_by_multiplicity": {str(k): h_in[k] for k in sorted(h_in)},
                "grid_covered": covered_grid, "grid_size": ((p + 1) // 2) ** 2,
                "union_size": sum(h_out.values()) + covered_grid,
                "points_on_3_or_more_lines": rich[:60]}


def exact_min(cp, upper, time_limit):
    """Branch and bound for completion(p): looks for values below `upper` (a value already
    achieved). Symmetry: (y, z) -> (s y, s' z) with s, s' non-zero squares keeps S x S and the
    vertical direction, so the vertical line y = e may be taken with e in {0, 1, a non-square}.
    Bound at a node: cur + max(max_j m_j, sum_j m_j - C(r, 2)) over the r open directions, where
    m_j is the least number of new points a line of direction j adds (distinct directions
    share at most one point)."""
    p, M, nd = cp.p, cp.M, cp.nd
    nonsq = next(x for x in range(1, p) if x not in cp.S)
    first_vals = [0, 1, nonsq]
    t0 = time.time()
    st = {"best": upper, "witness": None, "nodes": 0, "aborted": False}

    def rec(rem, N, cur, choice):
        st["nodes"] += 1
        if st["nodes"] % 2048 == 0 and time.time() - t0 > time_limit:
            st["aborted"] = True
        if st["aborted"]:
            return
        if not rem:
            if cur < st["best"]:
                st["best"] = cur
                st["witness"] = dict(choice)
            return
        nN = ~N
        mins = [min((m & nN).bit_count() for m in M[j]) for j in rem]
        r = len(rem)
        lb = cur + max(max(mins), sum(mins) - r * (r - 1) // 2)
        if lb >= st["best"]:
            return
        k = max(range(r), key=lambda i: (mins[i], -rem[i]))
        d = rem[k]
        rest = rem[:k] + rem[k + 1:]
        opts = sorted(((M[d][e] & nN).bit_count(), e) for e in range(p))
        for v, e in opts:
            if cur + v >= st["best"]:
                break
            choice[d] = e
            rec(rest, N | M[d][e], cur + v, choice)
            del choice[d]
            if st["aborted"]:
                return

    for e in first_vals:
        if st["aborted"]:
            break
        rec(list(range(p)), M[p][e], M[p][e].bit_count(), {p: e})
    witness = None
    if st["witness"] is not None:
        witness = [st["witness"][i] for i in range(nd)]
    return {"min_found": st["best"], "improved_on_upper": witness is not None,
            "witness": witness, "complete": not st["aborted"], "nodes": st["nodes"],
            "seconds": round(time.time() - t0, 2), "upper_given": upper}


# ------------------------------------------------------------------ 3-dimensional sets

def piece1(p):
    S = squares(p)
    inv4 = pow(4, p - 2, p)
    pts = set()
    for x in range(p):
        A = [((s - x * x) * inv4) % p for s in S]
        for y in A:
            for z in A:
                pts.add((x, y, z))
    return pts


def full_set(p, choice, x0=0):
    K = piece1(p)
    lines = plane_lines(p)
    for d, e in enumerate(choice):
        for i in lines[d][e]:
            K.add((x0, i % p, i // p))
    return K


def kakeya_report(p, points):
    """Independent check over the prime field F_p: for each of the p^2 + p + 1 directions,
    count the full lines of the set (points grouped by the line through them)."""
    K = set(tuple(int(c) % p for c in pt) for pt in points)
    dirs = [(1, a, b) for a in range(p) for b in range(p)]
    dirs += [(0, 1, c) for c in range(p)] + [(0, 0, 1)]
    hist = {}
    missing = 0
    for v in dirs:
        cnt = {}
        for (x, y, z) in K:
            if v[0] == 1:
                key = ((y - v[1] * x) % p, (z - v[2] * x) % p)
            elif v[1] == 1:
                key = (x, (z - v[2] * y) % p)
            else:
                key = (x, y)
            cnt[key] = cnt.get(key, 0) + 1
        full = sum(1 for c in cnt.values() if c == p)
        if full == 0:
            missing += 1
        hist[full] = hist.get(full, 0) + 1
    return {"p": p, "size": len(K), "listed": len(points), "directions": len(dirs),
            "missing_directions": missing, "kakeya": missing == 0,
            "full_lines_per_direction": {str(k): hist[k] for k in sorted(hist)}}
