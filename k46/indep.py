# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k46 independent check: is there an almost Kakeya set in F_3^(m+1) with at most T points?

Written separately from tri.py (no code shared).  Same mathematical reduction, different
implementation and less symmetry:

  S = A x {0} u B x {1} u C x {2} holds the line {(t, x + t u)} iff x in A, x + u in B and
  x + 2u = x - u in C.  So S is almost Kakeya iff for every u there is x in A with x + u in B
  and x - u in C.  Allowed moves (each keeps the property and the slice sizes as a multiset):
    * permuting the three slices (swap A, B: use -u; swap B, C: use -u; these generate S3);
    * (A, B, C) -> (L A + p, L B + r, L C + s) with L in GL(m, 3) and p + r + s = 0.
  Hence: |A| <= |B| <= |C|; A is any one member of its orbit under the full affine group,
  which we list explicitly (every invertible matrix, every translation); B contains 0.
  Unlike tri.py we do not reduce B further, and C is decided by a separate exact hitting-set
  search: a cover of the families F_u = {x - u : x in A, x + u in B} with at most
  T - |A| - |B| points."""
import time
from itertools import combinations, product
from math import comb


def make_space(m):
    pts = list(product(range(3), repeat=m))
    where = {p: i for i, p in enumerate(pts)}
    plus = [[where[tuple((x + y) % 3 for x, y in zip(p, r))] for r in pts] for p in pts]
    neg = [where[tuple((-x) % 3 for x in p)] for p in pts]
    return pts, where, plus, neg


def rank_mod3(M):
    rows = [list(r) for r in M]
    n_rows, n_cols = len(rows), len(rows[0])
    r = 0
    for c in range(n_cols):
        piv = next((i for i in range(r, n_rows) if rows[i][c] % 3), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        if rows[r][c] % 3 == 2:
            rows[r] = [(2 * v) % 3 for v in rows[r]]
        for i in range(n_rows):
            if i != r and rows[i][c] % 3:
                f = rows[i][c]
                rows[i] = [(a - f * b) % 3 for a, b in zip(rows[i], rows[r])]
        r += 1
    return r


def linear_perms(m, pts, where):
    out = []
    for flat in product(range(3), repeat=m * m):
        M = [flat[i * m:(i + 1) * m] for i in range(m)]
        if rank_mod3(M) < m:
            continue
        out.append([where[tuple(sum(M[i][j] * p[j] for j in range(m)) % 3 for i in range(m))]
                    for p in pts])
    return out


def mask_of(elems):
    mk = 0
    for e in elems:
        mk |= 1 << e
    return mk


def elems_of(mk):
    return [i for i in range(mk.bit_length()) if (mk >> i) & 1]


def orbit_representatives(k, N, plus, perms):
    """First (lexicographic) member of every orbit of k-subsets under x -> L x + t.
    Returns reps (masks), orbit sizes, and the number of subsets covered."""
    seen = set()
    reps, sizes = [], []
    for combo in combinations(range(N), k):
        if combo[0] != 0:
            break          # every orbit has a member containing 0 (index 0 = zero vector)
        mk = mask_of(combo)
        if mk in seen:
            continue
        orbit = set()
        for P in perms:
            img = [P[x] for x in combo]
            for t in range(N):
                row = plus[t]
                v = 0
                for y in img:
                    v |= 1 << row[y]
                orbit.add(v)
        seen |= orbit
        reps.append(mk)
        sizes.append(len(orbit))
    return reps, sizes, len(seen)


def popc(x):
    return bin(x).count("1")


def hitting_set(fams, cap):
    """A set (mask) meeting every mask in fams with at most cap elements, or None."""
    fs = sorted(set(fams), key=popc)
    if fs and fs[0] == 0:
        return None
    # drop families containing a smaller one (hitting the smaller one hits them)
    keep = []
    for f in fs:
        if not any((g & f) == g for g in keep):
            keep.append(f)

    def rec(rest, cap, chosen):
        if not rest:
            return chosen
        if cap <= 0:
            return None
        used, cnt = 0, 0
        for f in rest:
            if not f & used:
                used |= f
                cnt += 1
                if cnt > cap:
                    return None
        f = rest[0]
        x = f
        while x:
            low = x & -x
            x ^= low
            got = rec([g for g in rest if not g & low], cap - 1, chosen | low)
            if got is not None:
                return got
        return None

    return rec(keep, cap, 0)


def points_of(pts, A, B, C):
    out = set()
    for t, mk in ((0, A), (1, B), (2, C)):
        for e in elems_of(mk):
            out.add((t,) + pts[e])
    return out


def holds_every_line(m, pointset):
    """Plain check: for each u in F_3^m some x gives (t, x + t u) in the set for t = 0, 1, 2."""
    for u in product(range(3), repeat=m):
        if not any(all((t,) + tuple((x[j] + t * u[j]) % 3 for j in range(m)) in pointset
                       for t in range(3))
                   for x in product(range(3), repeat=m)):
            return False
    return True


def run_for_A(A, a, T, N, plus, neg, b_values, deadline, st):
    """Search B (0 in B, |B| in b_values) and C for this A.  Returns (A, B, C) or None,
    or the string 'timeout'."""
    Ael = elems_of(A)
    need = [mask_of(plus[x][u] for x in Ael) for u in range(N)]
    cpos = [[plus[x][neg[u]] for x in Ael] for u in range(N)]
    bpos = [[plus[x][u] for x in Ael] for u in range(N)]
    tick = 0
    for b in b_values:
        cap = T - a - b
        if cap < 1:
            continue
        for rest in combinations(range(1, N), b - 1):
            tick += 1
            if tick & 8191 == 0 and time.time() > deadline:
                return "timeout"
            Bm = 1
            for x in rest:
                Bm |= 1 << x
            st["B_tested"] += 1
            ok = True
            for mk in need:
                if not mk & Bm:
                    ok = False
                    break
            if not ok:
                continue
            st["covers"] += 1
            fams = []
            for u in range(N):
                f = 0
                bp, cp = bpos[u], cpos[u]
                for i in range(a):
                    if (Bm >> bp[i]) & 1:
                        f |= 1 << cp[i]
                fams.append(f)
            C = hitting_set(fams, cap)
            if C is not None:
                return (A, Bm, C)
    return None


def search(m, T, a_values=None, rep_range=None, max_seconds=540.0, extra_A=None):
    """Look for an almost Kakeya set in F_3^(m+1) with at most T points.
    a_values: allowed sizes of the smallest slice (default: all feasible).
    rep_range: (lo, hi) slice of the orbit representative list for each a.
    extra_A: optional list of explicit A masks (positive controls) searched in place of reps.
    The first set found stops the search (we only need existence at this T)."""
    t0 = time.time()
    deadline = t0 + max_seconds
    pts, where, plus, neg = make_space(m)
    N = len(pts)
    perms = linear_perms(m, pts, where)
    st = {"GL_order": len(perms), "orbits": {}, "B_tested": 0, "covers": 0, "A_done": []}
    out = {"m": m, "n": m + 1, "T": T, "a_values": a_values, "rep_range": rep_range,
           "stats": st}
    complete = True
    found = None
    for a in range(1, T // 3 + 1):
        if a_values is not None and a not in a_values:
            continue
        b_values = [b for b in range(a, (T - a) // 2 + 1) if a * b >= N]
        if not b_values:
            continue
        if extra_A is not None:
            As = [A for A in extra_A if popc(A) == a]
            idx = list(range(len(As)))
        else:
            reps, sizes, covered = orbit_representatives(a, N, plus, perms)
            st["orbits"][str(a)] = {"reps": len(reps), "sizes_sum": sum(sizes),
                                    "covered": covered, "expected": comb(N, a)}
            idx = list(range(len(reps)))
            if rep_range is not None:
                idx = idx[rep_range[0]:rep_range[1]]
            As = reps
        for i in idx:
            res = run_for_A(As[i], a, T, N, plus, neg, b_values, deadline, st)
            if res == "timeout":
                complete = False
                break
            st["A_done"].append([a, i, b_values])
            if res is not None:
                found = res
                break
        if not complete or found is not None:
            break
    out["complete"] = complete
    out["seconds"] = round(time.time() - t0, 1)
    if found is not None:
        A, B, C = found
        ps = points_of(pts, A, B, C)
        out["found"] = True
        out["size"] = len(ps)
        out["slice_sizes"] = [popc(A), popc(B), popc(C)]
        out["literal_ok"] = holds_every_line(m, ps)
        out["points"] = sorted(list(p) for p in ps)
    else:
        out["found"] = False
        out["statement"] = ("no almost Kakeya set in F_3^%d with at most %d points%s%s" % (
            m + 1, T,
            "" if a_values is None else ", smallest slice of size in %s" % sorted(a_values),
            "" if rep_range is None else ", orbit representatives %d to %d" % (
                rep_range[0], rep_range[1] - 1))) if complete else "incomplete"
    return out
