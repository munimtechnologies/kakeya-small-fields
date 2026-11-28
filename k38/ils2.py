# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38 v2: local search for small Kakeya sets in F_q^3 for q in {3, 4, 5, 7, 8, 16}.

Same search space as ils38.py (unions of one line per direction), rewritten for any of these
fields, with two strategies:
* ils: best-response descent (move one line to the line of its direction that adds the fewest
  new points), random kicks, Metropolis acceptance on the local optima, restarts from the best;
* anneal: simulated annealing over single random line moves with a geometric temperature
  schedule, then a final descent.
Directions: (u1, u2, 1) for u in F_q^2, (1, m, 0) for m in F_q, and (0, 1, 0). Lines:
  (u1, u2, 1), choice j = p1 + q p2: the points (p1 + z u1, p2 + z u2, z), z in F_q;
  (1, m, 0),   choice j = b + q c:   the points (t, m t + b, c), t in F_q;
  (0, 1, 0),   choice j = a + q c:   the points (a, t, c), t in F_q.
A point (x, y, z) has index x + q y + q^2 z. GF(p) elements are 0..p-1; a GF(2^k) element is coded
sum c_i 2^i over its coefficients modulo x^2 + x + 1, x^3 + x + 1 or x^4 + x + 1.
"""
import math
import random
import time

BINARY = {4: (2, 0b111), 8: (3, 0b1011), 16: (4, 0b10011)}
PRIMES = (3, 5, 7)


class Field:
    def __init__(self, q):
        self.q = q
        if q in PRIMES:
            self.char = q
            self.add = [[(a + b) % q for b in range(q)] for a in range(q)]
            self.mul = [[(a * b) % q for b in range(q)] for a in range(q)]
        elif q in BINARY:
            k, mod = BINARY[q]
            self.char = 2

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
        else:
            raise ValueError("unsupported q")
        for a in range(1, q):
            if 1 not in self.mul[a]:
                raise AssertionError("not a field")
        self.sq = [self.mul[a][a] for a in range(q)]


def build_lines(F):
    q, add, mul = F.q, F.add, F.mul
    qq = q * q
    dirs, lines = [], []
    for u2 in range(q):
        for u1 in range(q):
            ch = []
            for p2 in range(q):
                for p1 in range(q):
                    ch.append(tuple(add[p1][mul[z][u1]] + q * add[p2][mul[z][u2]] + qq * z
                                    for z in range(q)))
            dirs.append((u1, u2, 1))
            lines.append(ch)
    for m in range(q):
        ch = []
        for c in range(q):
            for b in range(q):
                ch.append(tuple(t + q * add[mul[m][t]][b] + qq * c for t in range(q)))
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
    def __init__(self, q, seed=1):
        self.F = Field(q)
        self.q = q
        self.n = q ** 3
        self.dirs, self.lines = build_lines(self.F)
        self.nd = len(self.dirs)
        self.nl = q * q
        self.masks = [[sum(1 << p for p in L) for L in ch] for ch in self.lines]
        self.rng = random.Random(seed)
        self.choice = None
        self.cnt = None
        self.cov = 0
        self.size = 0

    def reseed(self, seed):
        self.rng = random.Random(seed)

    def kss_choice(self):
        if self.F.char != 2:
            raise ValueError("KSS needs even q")
        q, sq = self.q, self.F.sq
        ch = [sq[k % q] + q * sq[k // q] for k in range(q * q)]
        ch.extend([0] * (q + 1))
        return ch

    def random_choice(self):
        return [self.rng.randrange(self.nl) for _ in range(self.nd)]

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
        q, sq, add, rng = self.q, self.F.sq, self.F.add, self.rng
        for _ in range(m):
            k = rng.randrange(self.nd)
            if self.F.char == 2 and k < q * q and rng.random() < 0.5:
                u1, u2 = k % q, k // q
                e = rng.randrange(1, q)
                t = rng.randrange(3)
                d1, d2 = (e, 0) if t == 0 else ((0, e) if t == 1 else (e, e))
                j = add[sq[u1]][d1] + q * add[sq[u2]][d2]
            else:
                j = rng.randrange(self.nl)
            self._remove(k)
            self._add(k, j)

    def _result(self, start_size, best, best_size, best_at, t0, extra):
        self.load(best)
        if self.size != best_size:
            raise AssertionError("best state does not reload to its size")
        out = {"start_size": start_size, "best_size": best_size,
               "best_found_after_s": round(best_at, 2), "seconds": round(time.time() - t0, 2)}
        out.update(extra)
        out["best_choice"] = list(best)
        out["best_points"] = [list(point_of(p, self.q)) for p in self.points()]
        return out

    def ils(self, start, seconds, temperature=0.6, kick_max=8, restart_after=3000):
        t0 = time.time()
        self.load(start)
        start_size = self.size
        self.descend()
        cur, cur_size = list(self.choice), self.size
        best, best_size, best_at = list(self.choice), self.size, time.time() - t0
        hist = {}
        iters = last_improve = 0
        while time.time() - t0 < seconds:
            iters += 1
            self.kick(self.rng.randint(1, kick_max))
            self.descend()
            s = self.size
            hist[s] = hist.get(s, 0) + 1
            if s < best_size:
                best, best_size, best_at = list(self.choice), s, time.time() - t0
                last_improve = iters
            if s <= cur_size or self.rng.random() < math.exp(-(s - cur_size) / temperature):
                cur, cur_size = list(self.choice), s
            else:
                self.load(cur)
            if iters - last_improve > restart_after:
                self.load(best)
                cur, cur_size = list(best), best_size
                last_improve = iters
        extra = {"strategy": "ils", "iterations": iters,
                 "local_optimum_sizes": {str(k): hist[k] for k in sorted(hist)[:12]}}
        return self._result(start_size, best, best_size, best_at, t0, extra)

    def anneal(self, start, seconds, t_hi=2.0, t_lo=0.2, check_every=2000):
        t0 = time.time()
        self.load(start)
        start_size = self.size
        best, best_size, best_at = list(self.choice), self.size, 0.0
        nd, nl, rng = self.nd, self.nl, self.rng
        lines, choice, cnt = self.lines, self.choice, self.cnt
        moves = accepted = 0
        T = t_hi
        ratio = t_lo / t_hi
        size = self.size
        while True:
            if moves % check_every == 0:
                el = time.time() - t0
                if el >= seconds:
                    break
                T = t_hi * ratio ** (el / seconds)
            moves += 1
            k = rng.randrange(nd)
            j_old = choice[k]
            j = rng.randrange(nl)
            if j == j_old:
                continue
            Lo, Ln = lines[k][j_old], lines[k][j]
            freed = 0
            for p in Lo:
                cnt[p] -= 1
                if cnt[p] == 0:
                    freed += 1
            added = 0
            for p in Ln:
                if cnt[p] == 0:
                    added += 1
                cnt[p] += 1
            d = added - freed
            if d <= 0 or rng.random() < math.exp(-d / T):
                choice[k] = j
                size += d
                accepted += 1
                if size < best_size:
                    best, best_size, best_at = list(choice), size, time.time() - t0
            else:
                for p in Ln:
                    cnt[p] -= 1
                for p in Lo:
                    cnt[p] += 1
        # sanity: the incremental size must equal a full recount
        self.load(choice)
        if self.size != size:
            raise AssertionError("incremental size drifted")
        self.load(best)
        if self.size != best_size:
            raise AssertionError("best state does not reload to its size")
        self.descend()
        if self.size < best_size:
            best, best_size, best_at = list(self.choice), self.size, time.time() - t0
        extra = {"strategy": "anneal", "moves": moves, "accepted": accepted,
                 "t_hi": t_hi, "t_lo": t_lo}
        return self._result(start_size, best, best_size, best_at, t0, extra)
