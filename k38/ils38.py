# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38: iterated local search for small Kakeya sets in F_q^3, q = 4 or 8.

A Kakeya set is searched for as a union of lines, one line per direction. There are
q^2 + q + 1 directions: (u1, u2, 1) for u in F_q^2, (1, m, 0) for m in F_q, and (0, 1, 0).
Every direction has q^2 lines:
  (u1, u2, 1), choice j = p1 + q p2: the points (p1 + z u1, p2 + z u2, z), z in F_q;
  (1, m, 0),   choice j = b + q c:   the points (t, m t + b, c), t in F_q;
  (0, 1, 0),   choice j = a + q c:   the points (a, t, c), t in F_q.
A point (x, y, z) has index x + q y + q^2 z. The size of the set is the number of points
covered by the chosen lines. The search moves one line at a time to a line of the same
direction that adds the fewest new points (best response, ties broken at random, so it
never grows), and escapes local optima with random kicks (iterated local search with a
Metropolis rule on the local optima).

The Kopparty-Saraf-Sudan (KSS) set for even q is the start point of one run: the plane z = 0
plus (b z + b^2, c z + c^2, z); its line for direction (u1, u2, 1) has base (u1^2, u2^2).
It has q^3/4 + 3 q^2/4 points: 28 for q = 4, 176 for q = 8. No smaller Kakeya set in F_8^3
is known to us; K(3, 4) = 28 is our earlier exhaustive result.
"""
import math
import random
import time

MODULUS = {4: 0b111, 8: 0b1011}  # x^2 + x + 1 and x^3 + x + 1


class Field:
    """F_q by log / antilog tables with generator x (primitive for both moduli)."""

    def __init__(self, q):
        if q not in MODULUS:
            raise ValueError("q must be 4 or 8")
        mod = MODULUS[q]
        self.q = q
        exp = [0] * (2 * q)
        v = 1
        for i in range(q - 1):
            exp[i] = v
            v <<= 1
            if v & q:
                v ^= mod
        if v != 1:
            raise AssertionError("x is not primitive")
        for i in range(q - 1, 2 * q):
            exp[i] = exp[i - (q - 1)]
        log = [None] * q
        for i in range(q - 1):
            log[exp[i]] = i
        if any(l is None for l in log[1:]):
            raise AssertionError("log table incomplete")
        self.mul = [[0 if (a == 0 or b == 0) else exp[log[a] + log[b]] for b in range(q)]
                    for a in range(q)]
        self.sq = [self.mul[a][a] for a in range(q)]


def build_lines(F):
    q = F.q
    mul = F.mul
    qq = q * q
    dirs = []
    lines = []
    for u2 in range(q):
        for u1 in range(q):
            ch = []
            for p2 in range(q):
                for p1 in range(q):
                    ch.append(tuple((p1 ^ mul[z][u1]) + q * (p2 ^ mul[z][u2]) + qq * z
                                    for z in range(q)))
            dirs.append((u1, u2, 1))
            lines.append(ch)
    for m in range(q):
        ch = []
        for c in range(q):
            for b in range(q):
                ch.append(tuple(t + q * (mul[m][t] ^ b) + qq * c for t in range(q)))
        dirs.append((1, m, 0))
        lines.append(ch)
    ch = []
    for c in range(q):
        for a in range(q):
            ch.append(tuple(a + q * t + qq * c for t in range(q)))
    dirs.append((0, 1, 0))
    lines.append(ch)
    return dirs, lines


def point_of(i, q):
    return (i % q, (i // q) % q, i // (q * q))


class Search:
    def __init__(self, q, seed):
        self.F = Field(q)
        self.q = q
        self.n = q ** 3
        self.dirs, self.lines = build_lines(self.F)
        self.nd = len(self.dirs)
        self.masks = [[sum(1 << p for p in L) for L in ch] for ch in self.lines]
        self.rng = random.Random(seed)
        self.choice = None
        self.cnt = None
        self.cov = 0
        self.size = 0

    # ---- start points
    def kss_choice(self):
        q, sq = self.q, self.F.sq
        ch = []
        for k in range(q * q):
            u1, u2 = k % q, k // q
            ch.append(sq[u1] + q * sq[u2])
        ch.extend([0] * (q + 1))  # horizontal lines through the origin, in the plane z = 0
        return ch

    def random_choice(self):
        return [self.rng.randrange(self.q * self.q) for _ in range(self.nd)]

    # ---- state
    def load(self, choice):
        self.choice = list(choice)
        cnt = [0] * self.n
        cov = 0
        for k, j in enumerate(self.choice):
            for p in self.lines[k][j]:
                cnt[p] += 1
            cov |= self.masks[k][j]
        self.cnt = cnt
        self.cov = cov
        self.size = bin(cov).count("1")

    def points(self):
        return sorted(p for p in range(self.n) if self.cnt[p])

    def _remove(self, k):
        cnt = self.cnt
        for p in self.lines[k][self.choice[k]]:
            cnt[p] -= 1
            if cnt[p] == 0:
                self.cov &= ~(1 << p)
                self.size -= 1

    def _add(self, k, j):
        cnt = self.cnt
        for p in self.lines[k][j]:
            if cnt[p] == 0:
                self.cov |= (1 << p)
                self.size += 1
            cnt[p] += 1
        self.choice[k] = j

    def best_response(self, k):
        self._remove(k)
        cov = self.cov
        ov = [(m & cov).bit_count() for m in self.masks[k]]
        top = max(ov)
        cands = [j for j, o in enumerate(ov) if o == top]
        self._add(k, cands[self.rng.randrange(len(cands))])

    def descend(self, max_passes=40):
        order = list(range(self.nd))
        for _ in range(max_passes):
            s0 = self.size
            self.rng.shuffle(order)
            for k in order:
                self.best_response(k)
            if self.size >= s0:
                break

    def kick(self, m):
        q, sq, rng = self.q, self.F.sq, self.rng
        for _ in range(m):
            k = rng.randrange(self.nd)
            if k < q * q and rng.random() < 0.5:
                # a "trade" line: base u^2 + d with d in {(e, 0), (0, e), (e, e)}
                u1, u2 = k % q, k // q
                e = rng.randrange(1, q)
                t = rng.randrange(3)
                d1, d2 = (e, 0) if t == 0 else ((0, e) if t == 1 else (e, e))
                j = (sq[u1] ^ d1) + q * (sq[u2] ^ d2)
            else:
                j = rng.randrange(q * q)
            self._remove(k)
            self._add(k, j)

    def ils(self, start, seconds, temperature=0.6, kick_max=8, restart_after=3000):
        t0 = time.time()
        self.load(start)
        start_size = self.size
        self.descend()
        cur = list(self.choice)
        cur_size = self.size
        best = list(self.choice)
        best_size = cur_size
        best_at = time.time() - t0
        first_hit = {best_size: round(best_at, 2)}
        hist = {}
        iters = 0
        last_improve = 0
        while time.time() - t0 < seconds:
            iters += 1
            self.kick(self.rng.randint(1, kick_max))
            self.descend()
            s = self.size
            hist[s] = hist.get(s, 0) + 1
            if s not in first_hit:
                first_hit[s] = round(time.time() - t0, 2)
            if s < best_size:
                best_size = s
                best = list(self.choice)
                best_at = time.time() - t0
                last_improve = iters
            if s <= cur_size or self.rng.random() < math.exp(-(s - cur_size) / temperature):
                cur = list(self.choice)
                cur_size = s
            else:
                self.load(cur)
            if iters - last_improve > restart_after:
                self.load(best)
                cur = list(best)
                cur_size = best_size
                last_improve = iters
        self.load(best)
        if self.size != best_size:
            raise AssertionError("best state does not reload to its size")
        return {
            "start_size": start_size,
            "best_size": best_size,
            "best_found_after_s": round(best_at, 2),
            "iterations": iters,
            "seconds": round(time.time() - t0, 2),
            "local_optimum_sizes": {str(k): hist[k] for k in sorted(hist)[:12]},
            "first_time_each_size_s": {str(k): first_hit[k] for k in sorted(first_hit)[:12]},
            "best_choice": best,
            "best_points": [list(point_of(p, self.q)) for p in self.points()],
        }
