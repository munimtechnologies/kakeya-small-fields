# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k45 independent check (shares no code with exact.py): smallest almost Kakeya sets in
F_q^3 for q = 3, 4, i.e. sets containing a line {(t, b + t u)} for each of the q^2 vectors u.

Normalisation used here, and only this: relabel t by an affine map so that the two smallest
slices are t = 0 and t = 1; translate the whole set so that 0 lies in S_0; shear
(t, x) -> (t, x + t w) so that 0 lies in S_1.  Then enumerate every S_0 and S_1 of admissible
sizes containing 0, keep the pairs with S_1 - S_0 = F_q^2, and for each pair search over the
choice of one point b(u) in S_0 per direction (with b(u) + u in S_1) for the smallest union of
the remaining slices.  The best total is tightened as soon as a set is found."""
import time
from itertools import combinations

# F_4 as {0, 1, w, w^2} = codes 0, 1, 2, 3, with w^2 = w + 1; addition is XOR.
F4_MUL = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))


def ops(q):
    if q == 4:
        return (lambda a, b: a ^ b), (lambda a, b: F4_MUL[a][b])
    if q == 3:
        return (lambda a, b: (a + b) % 3), (lambda a, b: (a * b) % 3)
    raise ValueError(q)


def plane(q):
    """Points of F_q^2 as pairs; numbering index = x + q y."""
    return [(x, y) for y in range(q) for x in range(q)]


def tables(q):
    fadd, fmul = ops(q)
    P = plane(q)
    num = {p: i for i, p in enumerate(P)}
    n = len(P)
    # pt[t][b][u] = number of the point b + t u
    pt = []
    for t in range(q):
        rows = []
        for b in P:
            rows.append([num[(fadd(b[0], fmul(t, u[0])), fadd(b[1], fmul(t, u[1])))] for u in P])
        pt.append(rows)
    return P, n, pt


def check_set(q, pts):
    """pts: set of (t, x, y).  True if it holds a line in every direction (1, u)."""
    fadd, fmul = ops(q)
    for u in plane(q):
        found = False
        for b in plane(q):
            if all((t, fadd(b[0], fmul(t, u[0])), fadd(b[1], fmul(t, u[1]))) in pts
                   for t in range(q)):
                found = True
                break
        if not found:
            return False
    return True


def smallest(q, T, max_seconds=400.0):
    start = time.time()
    P, n, pt = tables(q)
    others = list(range(2, q))
    best_total = T + 1
    best_cfg = None
    tested = covers = calls = 0
    complete = True
    a0 = 1
    while q * a0 <= best_total - 1 and complete:
        for rest0 in combinations(range(1, n), a0 - 1):
            S0 = (0,) + rest0
            # need[u] = bit mask of {b + u : b in S0}; S1 must meet every need[u]
            need = []
            for u in range(n):
                mk = 0
                for b in S0:
                    mk |= 1 << pt[1][b][u]
                need.append(mk)
            a1 = max(a0, (n + a0 - 1) // a0)
            while a0 + (q - 1) * a1 <= best_total - 1:
                for rest1 in combinations(range(1, n), a1 - 1):
                    tested += 1
                    S1 = 1
                    for x in rest1:
                        S1 |= 1 << x
                    if any(not (mk & S1) for mk in need):
                        continue
                    covers += 1
                    room = best_total - 1 - a0 - a1
                    if room < len(others) * a1:
                        continue
                    calls += 1
                    got = fill(pt, n, others, S0, S1, a1, room)
                    if got is not None:
                        best_total = a0 + a1 + got[0]
                        best_cfg = (S0, S1, got[1])
                if time.time() - start > max_seconds:
                    complete = False
                    break
                a1 += 1
            if not complete:
                break
        a0 += 1
    res = {"q": q, "T": T, "complete": complete, "tested": tested, "covers": covers,
           "fill_calls": calls, "seconds": round(time.time() - start, 1)}
    if best_cfg is None:
        res["best_found"] = None
    else:
        S0, S1, pick = best_cfg
        pts = set()
        for x in S0:
            pts.add((0,) + P[x])
        for i in range(n):
            if (S1 >> i) & 1:
                pts.add((1,) + P[i])
        for u, b in pick.items():
            for t in others:
                pts.add((t,) + P[pt[t][b][u]])
        res["best_found"] = best_total
        res["literal_size"] = len(pts)
        res["literal_ok"] = check_set(q, pts)
        res["points"] = sorted(list(p) for p in pts)
    res["minimum"] = res["best_found"] if complete else None
    return res


def fill(pt, n, others, S0, S1, a1, room):
    """Choose b(u) in S0 with b(u) + u in S1 for every u, minimising the total size of the
    slices t in others; only totals <= room count, and each slice counts at least a1."""
    k = len(others)
    opts = []
    for u in range(n):
        o = [b for b in S0 if (S1 >> pt[1][b][u]) & 1]
        if not o:
            return None
        opts.append((len(o), u, o))
    opts.sort()
    order = [(u, [(b, [1 << pt[t][b][u] for t in others]) for b in o]) for _, u, o in opts]
    limit = [room + 1]
    keep = [None]
    pick = {}

    def go(i, cur):
        if i == n:
            tot = sum(bin(c).count("1") for c in cur)
            if tot < limit[0]:
                limit[0] = tot
                keep[0] = dict(pick)
            return
        u, choices = order[i]
        for b, add in choices:
            nxt = [cur[j] | add[j] for j in range(k)]
            lb = sum(max(bin(c).count("1"), a1) for c in nxt)
            if lb >= limit[0]:
                continue
            pick[u] = b
            go(i + 1, nxt)
        pick.pop(u, None)

    go(0, [0] * k)
    if keep[0] is None:
        return None
    return limit[0], keep[0]
