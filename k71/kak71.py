# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k71: route 1 of the T-point Kakeya search with a profile prune (any T in 48..52).

Same search as k68/kak68.py (route 1) with ONE change inside the union enumeration
(kak58.leaves): a partial union is cut as soon as the sorted lower bounds on the sizes of its
upper slices are dominated by no admissible profile of the cell.

Why this is sound.  Let K be a T-point Kakeya set in F_q^(m+1).  Put its best plane family
horizontal (slice square sum >= thr(T)) with its two smallest slices at t = 0, 1, sizes
a <= b.  Its profile (a, b, s_2, ..., s_(q-1)) then has every s_t >= b, sum T and square sum
>= thr.  Call the sorted vector (s_2, ..., s_(q-1)) an admissible profile of the cell (a, b):
the search already applies exactly this condition to every hit ("allowed").  Any union U of
one line of K per non-horizontal direction satisfies U_t <= K_t slice by slice, so the sorted
upper-slice sizes of U are dominated componentwise by K's sorted profile.  kak58.leaves keeps,
for every partial union, a lower bound on the final size of each upper slice (points so far
plus a greedy count of remaining directions that must add a fresh point); these bounds are
<= the final sizes, so their sorted vector is dominated by K's profile as well.  Cutting the
partial unions whose sorted bounds are dominated by no admissible profile therefore never
cuts the path to K.  The old budget rule (sum of max(bound, b) <= T - a - b) is implied by
domination and is still applied first.

Where it bites (q = 5, m = 2).  T = 52, cell (9,9): only (9,9,16) and (9,10,15) are
admissible, so two of the three upper slices of any union may hold at most 9 and 10 points,
where the budget rule alone allowed (11,11,12).  (7,10): (10,10,15), (10,11,14).  (6,11):
(11,11,13), (11,12,12).  (8,9): five profiles, smallest <= 10, middle <= 12.  T = 50, (8,9):
only (9,9,15).  T = 48, (8,8): (8,8,16), (8,9,15), (8,10,14), (9,9,14).  Cells with small a
gain little or nothing (e.g. (6,10) at T = 52: every budget-feasible triple is admissible).

Everything else (first-slice orbits, admissible second slices, the canonical test, the
finishing step plus_k, the literal re-check, the 12 controls, the unit files, the summary) is
kak68 unchanged: this module replaces kak58.leaves by leaves71 and then runs kak68.main.  The
controls therefore exercise the pruned enumeration against brute force (closure of the hits
equals every Kakeya set of that size) in F_3^2, F_5^2 (three upper slices, where the prune
bites) and F_3^3.  A full pruned run at T = 48 must agree with k69 (no hit, the same
admissible and canonical second-slice counts per cell, leaves <= k69's).

Status: written 2026-12-08 for the sealed job kakeya-prune71-v1; no claim until that job's
controls pass and its T = 48 run agrees with k69.

Run: python kak71.py --out DIR --T 52 [--workers 4] [--hours 11] [--cells "9,9;8,9"]
                     [--reverse] [--sample N] [--unit-cap SECONDS]      (the kak68 options)
"""
import hashlib
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR68 = os.path.join(ROOT, "k68")
for _p in (HERE, DIR68):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kak68 as H  # noqa: E402

K = H.K
nbits = H.nbits
MADE = H.MADE
ORIGINAL_LEAVES = K.leaves
STATE = {"calls": 0, "cuts": 0, "announced": False}


def module_hash():
    with open(os.path.abspath(__file__), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def admissible_profiles(q, n, a, b, T, thr):
    """Sorted tuples (s_2 <= ... <= s_(q-1)) with b <= s_t <= n, sum T - a - b and
    a^2 + b^2 + sum s_t^2 >= thr."""
    nt = q - 2
    rest = T - a - b
    if nt <= 0:
        return [()] if rest == 0 and a * a + b * b >= thr else []
    out = []
    for p in itertools.combinations_with_replacement(range(b, n + 1), nt):
        if sum(p) == rest and a * a + b * b + sum(s * s for s in p) >= thr:
            out.append(p)
    return out


def dominated(v, profiles):
    """v sorted ascending: True when some profile p has v[i] <= p[i] for every i."""
    for p in profiles:
        ok = True
        for x, y in zip(v, p):
            if x > y:
                ok = False
                break
        if ok:
            return True
    return False


def leaves71(geo, A, Bmask, b, budget, deadline):
    """kak58.leaves with the profile prune.  T = budget + |A| + b; thr = kak58.threshold."""
    STATE["calls"] += 1
    if not STATE["announced"]:
        STATE["announced"] = True
        print("k71 leaves71 active in pid %d" % os.getpid(), flush=True)
    q, n = geo.q, geo.n
    a = len(A)
    T = budget + a + b
    thr = K.threshold(q, geo.m + 1, T)
    profiles = admissible_profiles(q, n, a, b, T, thr)
    if not profiles:
        return
    ts = list(range(2, q))
    nt = len(ts)
    opts = []
    for u in range(n):
        o = []
        for x in A:
            if (Bmask >> geo.plus[x][u]) & 1:
                o.append(tuple(1 << geo.plus[x][geo.times[t][u]] for t in ts))
        if not o:
            return
        opts.append(o)
    if nt == 0:
        yield ()
        return
    order = sorted(range(n), key=lambda u: (len(opts[u]), u))
    pos = [0] * n
    for k, u in enumerate(order):
        pos[u] = k
    U = [[0] * n for _ in range(nt)]
    for u in range(n):
        for o in opts[u]:
            for i in range(nt):
                U[i][u] |= o[i]
    scan = [sorted(range(n), key=lambda u, i=i: (nbits(U[i][u]), u)) for i in range(nt)]

    def bounds(k, S, cnt):
        v = []
        for i in range(nt):
            Si, Ui = S[i], U[i]
            used = c = 0
            for u in scan[i]:
                if pos[u] < k:
                    continue
                f = Ui[u]
                if f & Si or f & used:
                    continue
                used |= f
                c += 1
            x = cnt[i] + c
            v.append(x if x > b else b)
        return v

    def dfs(k, S, cnt):
        deadline.step()
        v = bounds(k, S, cnt)
        if sum(v) > budget:
            return
        if not dominated(sorted(v), profiles):
            STATE["cuts"] += 1
            return
        if k == n:
            yield tuple(S)
            return
        u = order[k]
        scored = []
        for o in opts[u]:
            new = 0
            for i in range(nt):
                if not o[i] & S[i]:
                    new += 1
            scored.append((new, o))
        scored.sort(key=lambda z: z[0])
        if scored[0][0] == 0:
            scored = scored[:1]
        for new, o in scored:
            yield from dfs(k + 1, [S[i] | o[i] for i in range(nt)],
                           [cnt[i] + (0 if o[i] & S[i] else 1) for i in range(nt)])

    yield from dfs(0, [0] * nt, [0] * nt)


def install():
    K.leaves = leaves71


install()


def main(argv=None):
    install()
    print("k71: kak58.leaves replaced by leaves71 (profile prune); kak71 sha256 %s"
          % module_hash(), flush=True)
    print("k71: admissible profiles q=5 m=2 T=52 (9,9): %s; (8,9): %s; T=48 (8,8): %s"
          % (admissible_profiles(5, 25, 9, 9, 52, K.threshold(5, 3, 52)),
             admissible_profiles(5, 25, 8, 9, 52, K.threshold(5, 3, 52)),
             admissible_profiles(5, 25, 8, 8, 48, K.threshold(5, 3, 48))), flush=True)
    return H.main(argv)


if __name__ == "__main__":
    sys.exit(main())
