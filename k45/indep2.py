# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k45 independent check, version 2 (uses indep.py only; shares no code with exact.py).

indep-v1 normalised only by "0 in S_0" and "0 in S_1" and ran out of time on F_4^3.  Here the
same two moves are used fully:
  * translating the whole set by c moves S_0 to S_0 + c; among the translates of S_0 that
    contain 0 (these are S_0 - x, x in S_0) we keep only the one with the smallest bit mask;
  * the shear (t, x) -> (t, x + t w) fixes S_0 and moves S_1 to S_1 + w; among the translates
    of S_1 that contain 0 we keep only the one with the smallest bit mask.
Both choices can be made one after the other, so every almost Kakeya set (after relabelling t
so that its two smallest slices are t = 0, 1) has an image that the search meets.  The rest
(enumerate S_1 with S_1 - S_0 = F_q^2, then choose one point per direction) is indep.fill."""
import time
from itertools import combinations

import indep


def sub_table(n, pt):
    """sub[e][y] = e - y, read off from pt[1][y][v] = y + v."""
    sub = [[None] * n for _ in range(n)]
    for y in range(n):
        for v in range(n):
            sub[pt[1][y][v]][y] = v
    return sub


def is_canonical(mask, els, sub):
    """els contains 0; True if mask is the smallest among the translates els - y, y in els."""
    for y in els:
        if y == 0:
            continue
        m = 0
        for e in els:
            m |= 1 << sub[e][y]
        if m < mask:
            return False
    return True


def smallest2(q, T, max_seconds=400.0):
    start = time.time()
    P, n, pt = indep.tables(q)
    sub = sub_table(n, pt)
    others = list(range(2, q))
    best_total = T + 1
    best_cfg = None
    s0_canon = tested = covers = canon_covers = calls = 0
    found = []
    complete = True
    tick = 0
    a0 = 1
    while q * a0 <= best_total - 1 and complete:
        for rest0 in combinations(range(1, n), a0 - 1):
            S0 = (0,) + rest0
            m0 = 0
            for x in S0:
                m0 |= 1 << x
            if not is_canonical(m0, S0, sub):
                continue
            s0_canon += 1
            need = []
            for u in range(n):
                mk = 0
                for b in S0:
                    mk |= 1 << pt[1][b][u]
                need.append(mk)
            a1 = max(a0, (n + a0 - 1) // a0)
            while a0 + (q - 1) * a1 <= best_total - 1 and complete:
                for rest1 in combinations(range(1, n), a1 - 1):
                    tested += 1
                    tick += 1
                    if tick >= 4096:
                        tick = 0
                        if time.time() - start > max_seconds:
                            complete = False
                            break
                    S1 = 1
                    for x in rest1:
                        S1 |= 1 << x
                    bad = False
                    for mk in need:
                        if not mk & S1:
                            bad = True
                            break
                    if bad:
                        continue
                    covers += 1
                    if not is_canonical(S1, (0,) + rest1, sub):
                        continue
                    canon_covers += 1
                    room = best_total - 1 - a0 - a1
                    if room < len(others) * a1:
                        continue
                    calls += 1
                    got = indep.fill(pt, n, others, S0, S1, a1, room)
                    if got is not None:
                        best_total = a0 + a1 + got[0]
                        best_cfg = (S0, S1, got[1])
                        found.append(best_total)
                a1 += 1
            if not complete:
                break
        a0 += 1
    res = {"q": q, "T": T, "complete": complete, "s0_canonical": s0_canon, "tested": tested,
           "covers": covers, "canonical_covers": canon_covers, "fill_calls": calls,
           "found_sequence": found, "seconds": round(time.time() - start, 1)}
    if best_cfg is None:
        res["best_found"] = None
        res["statement"] = ("no almost Kakeya set in F_%d^3 with at most %d points" % (q, T)
                            if complete else "incomplete")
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
        res["literal_ok"] = indep.check_set(q, pts)
        res["points"] = sorted(list(p) for p in pts)
    res["minimum"] = res["best_found"] if complete else None
    return res
