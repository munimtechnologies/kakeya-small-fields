# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k65: a second, independently written route to "no Kakeya set in F_5^3 has 47 points".

Route 1 is k64/kak64.py (built on k52/indep52.py, k58/kak58.py and k60/kak60.py).  This file
imports none of them.  It is built only on k50/exact50.py (the first exact almost Kakeya
search of this repository: Space, reps_with_zero, enum_B, canonical_translate, best_rest,
literal_check), and writes everything else afresh.

Notation.  F_q^(m+1) has points (t, x), x in F_q^m.  Slice S_t = {x : (t, x) in K}.  A line in
a non-horizontal direction is {(t, x + t u) : t in F_q} (u in F_q^m); a horizontal line lies in
one slice.  K is Kakeya iff it holds a line in every direction: one through slices for each
u, and for each direction v of F_q^m a full line {x + s v} inside some slice.

The argument (T = 47, q = 5, m = 2; written for any q, m, T).

(1) Double count.  Over the (q^(m+1) - 1)/(q - 1) families of parallel hyperplanes, the sum
    of squared slice sizes is N T + P T (T - 1), N = number of families, P = number of
    families containing a given direction = (q^m - 1)/(q - 1).  So some family has square sum
    >= thr = ceil((N T + P T (T - 1)) / N).  (T = 47: thr = 466.)
(2) Frame.  Apply an affine map so that family is t = const, then relabel slices (AGL(1, q)
    is 2-transitive) so the two smallest have t = 0, 1: |S_0| = a <= |S_1| = b <= |S_t|.
    (t, x) -> (t, L x + p) puts S_0 = A at a chosen representative of its AGL(m, q) orbit;
    (t, x) -> (t, x + t w) then translates S_1 = B freely without moving S_0, so B is the
    least bit mask among its translates containing 0 (exact50.canonical_translate).
    cells() lists every (a, b) for which slice sizes a, b and q - 2 more sizes in [b, q^m]
    summing to T - a - b can reach square sum thr, with a b >= q^m (each u needs its own
    pair x in A, x + u in B).
(3) Lines.  The line of K for u passes through some x in A with x + u in B.  For one choice
    of such lines, let U = A, B and the union of their points in slices 2..q-1.  Then
    U_t is a subset of K_t, and b <= |K_t| for t >= 2, so sum_t max(|U_t|, b) <= T - a - b.
    all_unions() lists EVERY such union (no shortcut: every candidate line is branched on,
    repeated states are merged), pruning only with a bound that never exceeds
    sum_t max(|U_t final|, b).  So K's own union is listed.
(4) U holds a line in every non-horizontal direction, so it is almost Kakeya and has at least
    the almost Kakeya minimum (45 for F_5^3, k50-k53).  Hence K = U plus k = T - |U| <= 2
    points, all in slices 2..q-1 (slices 0 and 1 of K are A and B).  finish() tries EVERY
    k-subset of the points outside U in those slices (plain brute force, no case analysis)
    and keeps those that give a full line in every horizontal direction.
(5) Every Kakeya set found is checked again point by point (literal_kakeya).  It is
    "allowed" when its profile in this frame has square sum >= thr and every slice t >= 2 has
    >= b points (both hold for K in step (2)).  If no unit of any cell has an allowed hit,
    there is no T-point Kakeya set.  A union with k > 2 would contradict the almost Kakeya
    minimum and is counted under out_of_range (it must stay 0).

Speed: before step (3), exact50.best_rest (with budget T - a - b) decides whether ANY union
fits the budget; its shortcut keeps a path inside K's union, so "None" means no K uses this
(A, B).  Only the rare survivors are enumerated in full.

Differences from route 1 (k64): orbit representatives (exact50.reps_with_zero), second
slices (exact50.enum_B + canonical_translate), the union enumeration (complete, with merged
states, instead of kak58.leaves with its shortcut), the finishing step (brute force over all
k-subsets instead of plus_one / plus_two), the cells, the threshold, the horizontal test and
the literal checks are all separate code.  The mathematical reduction (steps 1-4) is the
same idea and is short enough to check by hand.

Cross-checks with route 1: per cell, the number of canonical second slices ("canonical") is
an invariant (translation classes of admissible B, preserved by the affine maps that move A
inside its orbit), so both routes must report the same per-cell total.

Controls (every hit literal, every union literally almost Kakeya, the horizontal test
compared with the literal test on every finishing candidate): the pipeline must recover
every Kakeya set, after closing its hits under AGL(2, q), found by a separate brute force
over one line per direction: F_3^2 at 7 and 8, F_5^2 at 17.  It must find nothing in F_3^2
at 6, F_5^2 at 16 and F_3^3 at 12 (and the brute force must agree for the planar ones), and
must find allowed hits in F_3^3 at 13.

Run: python route48.py --out DIR [--workers 4] [--hours 96] [--cells "8,8;5,10"] [--reverse]
Each finished unit is written to DIR/units/a-b-i.json at once (resumable)."""
import argparse
import hashlib
import itertools
import json
import multiprocessing as mp
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR50 = os.path.join(ROOT, "k50")
for _p in (HERE, DIR50):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import exact50 as E  # noqa: E402

MADE = "AI agents working in MV2's name; not checked by a human mathematician"
Q5, M2, T47 = 5, 2, 47
CELLS47 = [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7),
           (5, 8), (5, 9), (5, 10), (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8), (8, 8)]
ORBITS25 = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}
KMAX = 2
popcount = E.popcount
bits = E.bits


def sha256_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def module_hashes():
    return {"exact50_sha256": sha256_of(os.path.join(DIR50, "exact50.py")),
            "route48_sha256": sha256_of(os.path.abspath(__file__))}


# ---------------------------------------------------------------- geometry (fresh code)

def directions(q, d):
    """One vector per direction of F_q^d: nonzero, first nonzero coordinate 1."""
    out = []
    for v in itertools.product(range(q), repeat=d):
        nz = [c for c in v if c]
        if nz and nz[0] == 1:
            out.append(v)
    return out


def slice_line_classes(sp):
    """For each direction v of F_q^m: the masks of all lines {x + s v} of the slice space."""
    q = sp.q
    classes = []
    for v in directions(q, sp.m):
        vi = sp.idx[v]
        steps = [sp.smul[s][vi] for s in range(q)]
        lines = set()
        for x in range(sp.N):
            mk = 0
            for st in steps:
                mk |= 1 << sp.add[x][st]
            lines.add(mk)
        classes.append(sorted(lines))
    return classes


def horizontal_ok(slices, classes):
    """True iff for every horizontal direction some slice holds a full line of it."""
    for cls in classes:
        hit = False
        for S in slices:
            for L in cls:
                if L & S == L:
                    hit = True
                    break
            if hit:
                break
        if not hit:
            return False
    return True


def literal_kakeya(q, d, pts):
    """Plain check on coordinates: a full line in every direction of F_q^d."""
    P = set(tuple(p) for p in pts)
    for w in directions(q, d):
        ok = False
        for p in itertools.product(range(q), repeat=d):
            if all(tuple((p[j] + s * w[j]) % q for j in range(d)) in P for s in range(q)):
                ok = True
                break
        if not ok:
            return False
    return True


def points_of(sp, slices):
    return sorted((t,) + tuple(sp.co[x]) for t, S in enumerate(slices) for x in bits(S))


def threshold(q, d, T):
    nf = (q ** d - 1) // (q - 1)
    per = (q ** (d - 1) - 1) // (q - 1)
    tot = nf * T + per * T * (T - 1)
    return -(-tot // nf)


def _max_squares(k, lo, hi, R):
    """Largest sum of squares of k integers in [lo, hi] with sum R, or None."""
    if k == 0:
        return 0 if R == 0 else None
    if k == 1:
        return R * R if lo <= R <= hi else None
    best = None
    for c in range(lo, hi + 1):
        r = _max_squares(k - 1, lo, hi, R - c)
        if r is not None and (best is None or c * c + r > best):
            best = c * c + r
    return best


def cells(q, m, T, thr):
    n = q ** m
    out = []
    for a in range(1, n + 1):
        for b in range(a, n + 1):
            R = T - a - b
            if R < (q - 2) * b or a * b < n:
                continue
            ms = _max_squares(q - 2, b, n, R)
            if ms is not None and a * a + b * b + ms >= thr:
                out.append((a, b))
    return out


# ---------------------------------------------------------------- step (3): every union

def all_unions(sp, A_els, B, b, budget, clock):
    """Every distinct tuple (U_2, ..., U_(q-1)) of slice masks that is the union of one line
    per direction u (through some x in A with x + u in B) with sum_t max(|U_t|, b) <= budget.
    Returns (sorted list, number of states visited)."""
    q, N = sp.q, sp.N
    ts = list(range(2, q))
    nt = len(ts)
    add, smul = sp.add, sp.smul
    cand = []
    for u in range(N):
        lst = set()
        for x in A_els:
            if (B >> add[x][u]) & 1:
                lst.add(tuple(1 << add[x][smul[t][u]] for t in ts))
        if not lst:
            return [], 0
        cand.append(sorted(lst))
    order = sorted(range(N), key=lambda u: (len(cand[u]), u))
    C = [cand[u] for u in order]
    F = [[0] * N for _ in ts]
    for j in range(N):
        for pts in C[j]:
            for i in range(nt):
                F[i][j] |= pts[i]
    out = set()
    seen = set()

    def bound(k, masks):
        tot = 0
        for i in range(nt):
            M = masks[i]
            Fi = F[i]
            used = c = 0
            for j in range(k, N):
                f = Fi[j]
                if not f & M and not f & used:
                    used |= f
                    c += 1
            v = popcount(M) + c
            tot += v if v > b else b
        return tot

    def go(k, masks):
        clock.tick()
        key = (k,) + masks
        if key in seen:
            return
        seen.add(key)
        if bound(k, masks) > budget:
            return
        if k == N:
            out.add(masks)
            return
        for pts in C[k]:
            go(k + 1, tuple(masks[i] | pts[i] for i in range(nt)))

    go(0, tuple([0] * nt))
    return sorted(out), len(seen)


# ---------------------------------------------------------------- one unit

COUNTS = ("b_sets", "canonical", "survivors", "survivor_without_union", "unions", "states",
          "k0", "k1", "k2", "out_of_range", "candidates", "hits_total", "hits_allowed",
          "hits_literal_fail", "literal_not_almost", "horizontal_mismatch")


def new_rec(a, b, i, A):
    rec = {k: 0 for k in COUNTS}
    rec.update({"a": a, "b": b, "rep_index": i, "rep": bits(A), "by_total": {}, "hits": []})
    return rec


def run_unit(sp, classes, a, b, A, T, thr, clock, literal=False, keep=20, collect=None,
             rec=None):
    """First slice A (mask containing 0, |A| = a), second slices of size b: every union
    within budget and every way to finish it to a T-point Kakeya set."""
    q, m, N = sp.q, sp.m, sp.N
    nt = q - 2
    budget = T - a - b
    A_els = bits(A)
    if rec is None:
        rec = new_rec(a, b, -1, A)
    need = []
    for u in range(N):
        mk = 0
        for x in A_els:
            mk |= 1 << sp.add[x][u]
        need.append(mk)
    for B in E.enum_B(N, b, need, clock):
        rec["b_sets"] += 1
        if not E.canonical_translate(sp, B):
            continue
        rec["canonical"] += 1
        if E.best_rest(sp, A_els, B, budget, b, clock) is None:
            continue
        rec["survivors"] += 1
        unions, states = all_unions(sp, A_els, B, b, budget, clock)
        rec["states"] += states
        if not unions:
            rec["survivor_without_union"] += 1
        found = set()
        for U in unions:
            rec["unions"] += 1
            slices = [A, B] + list(U)
            sizes = [popcount(S) for S in slices]
            tot = sum(sizes)
            key = str(tot)
            rec["by_total"][key] = rec["by_total"].get(key, 0) + 1
            if literal and not E.literal_check(q, m, points_of(sp, slices)):
                rec["literal_not_almost"] += 1
            k = T - tot
            if k < 0 or k > KMAX:
                rec["out_of_range"] += 1
                continue
            rec["k%d" % k] += 1
            outside = [(i, x) for i in range(nt) for x in range(N) if not (U[i] >> x) & 1]
            for extra in itertools.combinations(outside, k):
                clock.tick()
                rec["candidates"] += 1
                sl = list(U)
                for i, x in extra:
                    sl[i] |= 1 << x
                full = [A, B] + sl
                ok = horizontal_ok(full, classes)
                if literal:
                    if ok != literal_kakeya(q, m + 1, points_of(sp, full)):
                        rec["horizontal_mismatch"] += 1
                if not ok:
                    continue
                fk = tuple(full)
                if fk in found:
                    continue
                found.add(fk)
                pts = points_of(sp, full)
                prof = [popcount(S) for S in full]
                sq = sum(s * s for s in prof)
                allowed = sq >= thr and min(prof[2:]) >= b
                lit = len(pts) == T and literal_kakeya(q, m + 1, pts)
                rec["hits_total"] += 1
                if allowed:
                    rec["hits_allowed"] += 1
                if not lit:
                    rec["hits_literal_fail"] += 1
                if collect is not None:
                    collect.append((allowed, pts))
                if len(rec["hits"]) < keep:
                    rec["hits"].append({"profile": prof, "square_sum": sq, "allowed": allowed,
                                        "literal_kakeya": lit, "points": [list(p) for p in pts]})
    return rec


# ---------------------------------------------------------------- controls

def full_geometry(q, d):
    pts = list(itertools.product(range(q), repeat=d))
    index = {p: i for i, p in enumerate(pts)}
    classes = []
    for w in directions(q, d):
        ls = set()
        for p in pts:
            mk = 0
            for s in range(q):
                mk |= 1 << index[tuple((p[j] + s * w[j]) % q for j in range(d))]
            ls.add(mk)
        classes.append(sorted(ls))
    return pts, index, classes


def brute_by_lines(q, d, T):
    """Every T-subset of F_q^d holding a full line in every direction, as masks over
    itertools.product order: all T-supersets of all unions of one line per direction."""
    pts, index, classes = full_geometry(q, d)
    n = len(pts)
    unions = set()
    for choice in itertools.product(*classes):
        U = 0
        for L in choice:
            U |= L
        if popcount(U) <= T:
            unions.add(U)
    out = set()
    for U in unions:
        rest = [i for i in range(n) if not (U >> i) & 1]
        for extra in itertools.combinations(rest, T - popcount(U)):
            Mk = U
            for i in extra:
                Mk |= 1 << i
            out.add(Mk)
    return out


def affine_perms_2d(q):
    pts = list(itertools.product(range(q), repeat=2))
    index = {p: i for i, p in enumerate(pts)}
    perms = []
    for m00, m01, m10, m11 in itertools.product(range(q), repeat=4):
        if (m00 * m11 - m01 * m10) % q == 0:
            continue
        for c0, c1 in pts:
            perms.append([index[((m00 * x + m01 * y + c0) % q, (m10 * x + m11 * y + c1) % q)]
                          for x, y in pts])
    return pts, index, perms


def closure_2d(masks, q):
    pts, index, perms = affine_perms_2d(q)
    out = set()
    for Mk in masks:
        if Mk in out:
            continue
        els = bits(Mk)
        for p in perms:
            img = 0
            for x in els:
                img |= 1 << p[x]
            out.add(img)
    return out


def run_small(q, m, T, seconds, literal=True, collect=False):
    clock = E.Clock(time.time() + seconds)
    sp = E.Space(q, m)
    gens = sp.gl_generators()
    classes = slice_line_classes(sp)
    thr = threshold(q, m + 1, T)
    kept = cells(q, m, T, thr)
    out = {"q": q, "m": m, "T": T, "thr": thr, "cells_kept": [list(c) for c in kept],
           "complete": False, "reps": {}}
    for k in COUNTS:
        out[k] = 0
    hits = [] if collect else None
    t0 = time.time()
    try:
        reps = {}
        for a, b in kept:
            if a not in reps:
                reps[a] = E.reps_with_zero(sp, a, gens, clock)
                out["reps"][str(a)] = len(reps[a])
            for i, A in enumerate(reps[a]):
                r = run_unit(sp, classes, a, b, A, T, thr, clock, literal=literal, keep=0,
                             collect=hits, rec=new_rec(a, b, i, A))
                for k in COUNTS:
                    out[k] += r[k]
        out["complete"] = True
    except E.Timeout:
        pass
    out["seconds"] = round(time.time() - t0, 2)
    return out, hits


CONTROL_PLAN = (
    ("F3_2_T6", 3, 1, 6, "none"),
    ("F3_2_T7", 3, 1, 7, "brute"),
    ("F3_2_T8", 3, 1, 8, "brute"),
    ("F5_2_T16", 5, 1, 16, "none"),
    ("F5_2_T17", 5, 1, 17, "brute"),
    ("F3_3_T12", 3, 2, 12, "none"),
    ("F3_3_T13", 3, 2, 13, "some"),
)


def run_control(name, seconds):
    _, q, m, T, expect = [c for c in CONTROL_PLAN if c[0] == name][0]
    t0 = time.time()
    r, hits = run_small(q, m, T, seconds, literal=True, collect=True)
    ok = (r["complete"] and r["literal_not_almost"] == 0 and r["horizontal_mismatch"] == 0
          and r["hits_literal_fail"] == 0 and r["out_of_range"] == 0
          and r["survivor_without_union"] == 0)
    if m == 1:
        brute = brute_by_lines(q, m + 1, T)
        r["brute_sets"] = len(brute)
        pts2, index2, _ = full_geometry(q, 2)
        to_mask = lambda P: sum(1 << index2[tuple(p)] for p in P)  # noqa: E731
        every = {to_mask(P) for _, P in hits}
        allowed = {to_mask(P) for al, P in hits if al}
        r["hit_sets_distinct"] = len(every)
        r["allowed_sets_distinct"] = len(allowed)
        r["hits_inside_brute"] = every <= brute
        ok = ok and every <= brute
        if expect == "brute":
            clo = closure_2d(allowed, q)
            r["closure_of_allowed"] = len(clo)
            r["closure_equals_brute"] = clo == brute
            ok = ok and len(brute) > 0 and clo == brute
        else:
            ok = ok and len(brute) == 0
    if expect == "none":
        ok = ok and r["hits_total"] == 0
    elif expect == "some":
        ok = ok and r["hits_allowed"] > 0
    r["expect"] = expect
    r["ok"] = bool(ok)
    r["seconds_total"] = round(time.time() - t0, 2)
    return r


def controls_summary(results):
    out = dict(results)
    out["thr_q5_T47"] = threshold(5, 3, 47)
    out["thr_q5_T46"] = threshold(5, 3, 46)
    out["cells_q5_T47"] = [list(c) for c in cells(5, 2, 47, threshold(5, 3, 47))]
    full = list(itertools.product(range(5), repeat=3))
    out["literal_F5_3_all"] = literal_kakeya(5, 3, full)
    out["literal_F5_3_minus_plane"] = literal_kakeya(5, 3, [p for p in full if p[0] != 0])
    ok = (out["thr_q5_T47"] == 466 and out["thr_q5_T46"] == 447
          and out["cells_q5_T47"] == [list(c) for c in CELLS47]
          and out["literal_F5_3_all"] is True and out["literal_F5_3_minus_plane"] is False)
    for name, _, _, _, _ in CONTROL_PLAN:
        r = results.get(name)
        ok = ok and isinstance(r, dict) and bool(r.get("ok"))
    out["ok"] = bool(ok)
    return out


# ---------------------------------------------------------------- workers

_CACHE = {}


def _low_priority():
    try:
        if os.name == "nt":
            import ctypes
            k32 = ctypes.windll.kernel32
            k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)
        else:
            os.nice(10)
    except Exception:
        pass


def _ping(x):
    return x * 2


def _space(q, m):
    if (q, m) not in _CACHE:
        sp = E.Space(q, m)
        _CACHE[(q, m)] = (sp, slice_line_classes(sp))
    return _CACHE[(q, m)]


def unit_path(out_dir, a, b, i):
    return os.path.join(out_dir, "units", "%d-%d-%d.json" % (a, b, i))


def write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1)
    os.replace(tmp, path)


def work(task):
    """("control", name, deadline) or ("unit", q, m, T, thr, a, b, i, A, deadline, out_dir)."""
    if task[0] == "control":
        _, name, deadline = task
        t0 = time.time()
        try:
            return {"kind": "control", "name": name, "status": "done",
                    "result": run_control(name, max(1.0, deadline - time.time()))}
        except Exception:
            return {"kind": "control", "name": name, "status": "error",
                    "error": traceback.format_exc()[-2000:], "seconds": round(time.time() - t0, 2)}
    _, q, m, T, thr, a, b, i, A, deadline, out_dir = task
    rec = new_rec(a, b, i, A)
    rec["kind"] = "unit"
    if time.time() >= deadline - 1.0:
        rec["status"] = "not_started"
        return rec
    t0 = time.time()
    clock = E.Clock(deadline)
    try:
        sp, classes = _space(q, m)
        run_unit(sp, classes, a, b, A, T, thr, clock, rec=rec)
        rec["status"] = "done"
    except E.Timeout:
        rec["status"] = "partial"
    except Exception:
        rec["status"] = "error"
        rec["error"] = traceback.format_exc()[-2000:]
    rec["seconds"] = round(time.time() - t0, 2)
    rec["nodes"] = clock.nodes
    if out_dir and rec["status"] == "done":
        rec["T"], rec["thr"], rec["made_with"] = T, thr, MADE
        rec["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        try:
            write_json(unit_path(out_dir, a, b, i), rec)
        except Exception:
            rec["write_error"] = traceback.format_exc()[-500:]
    return rec


def run_pool(tasks, workers, hard_stop, on_result=None):
    info = {"workers": workers}
    results = []
    pool = None
    try:
        ctx = mp.get_context("spawn") if os.name == "nt" else mp.get_context()
        pool = ctx.Pool(workers, initializer=_low_priority)
        t0 = time.time()
        pool.apply_async(_ping, (1,)).get(timeout=90)
        info["startup_seconds"] = round(time.time() - t0, 2)
    except Exception:
        info["pool_error"] = traceback.format_exc()[-1500:]
        if pool is not None:
            pool.terminate()
        pool = None
    if pool is None:
        info["mode"] = "serial"
        for t in tasks:
            if time.time() >= hard_stop:
                break
            r = work(t)
            results.append(r)
            if on_result:
                on_result(r)
        return results, info
    info["mode"] = "parallel"
    try:
        it = pool.imap_unordered(work, tasks, chunksize=1)
        for _ in range(len(tasks)):
            left = hard_stop - time.time()
            if left <= 0:
                info["hard_stop_hit"] = True
                break
            try:
                r = it.next(timeout=left)
            except mp.TimeoutError:
                info["hard_stop_hit"] = True
                break
            results.append(r)
            if on_result:
                on_result(r)
    finally:
        pool.terminate()
        pool.join()
    return results, info


def summarize(units, cell_list, reps_count):
    by_cell = {}
    for a, b in cell_list:
        mine = [u for u in units if (u["a"], u["b"]) == (a, b)]
        done = sorted({u["rep_index"] for u in mine})
        c = {"a": a, "b": b, "reps_total": reps_count[a], "reps_done": len(done),
             "complete": done == list(range(reps_count[a])),
             "seconds": round(sum(u.get("seconds", 0) for u in mine), 2)}
        for k in COUNTS:
            c[k] = sum(u.get(k, 0) for u in mine)
        bt = {}
        for u in mine:
            for kk, v in u.get("by_total", {}).items():
                bt[kk] = bt.get(kk, 0) + v
        c["by_total"] = dict(sorted(bt.items()))
        by_cell["%d,%d" % (a, b)] = c
    tot = {k: sum(c[k] for c in by_cell.values()) for k in COUNTS}
    tot["seconds"] = round(sum(c["seconds"] for c in by_cell.values()), 2)
    tot["cells_complete"] = sum(1 for c in by_cell.values() if c["complete"])
    tot["units_done"] = sum(c["reps_done"] for c in by_cell.values())
    tot["units_total"] = sum(c["reps_total"] for c in by_cell.values())
    hits = [dict(h, a=u["a"], b=u["b"], rep_index=u["rep_index"])
            for u in units for h in u.get("hits", [])]
    return by_cell, tot, hits


def statement(controls_ok, by_cell, tot, all_cells):
    if tot["hits_total"] > 0 and tot["hits_literal_fail"] < tot["hits_total"]:
        return "FOUND: a 47-point Kakeya set in F_5^3 (literal check passed); re-check by hand"
    complete = all_cells and all(c["complete"] for c in by_cell.values())
    if (complete and controls_ok and tot["hits_allowed"] == 0 and tot["out_of_range"] == 0
            and tot["hits_literal_fail"] == 0 and tot["survivor_without_union"] == 0):
        return ("no Kakeya set in F_5^3 with 47 points in any of the 20 cells (route 2, "
                "route48); with K(5,3) >= 47 this gives K(5,3) >= 48")
    return "not established by this run"


# ---------------------------------------------------------------- gate batch

def gate_run(label, plan, T=T47, unit_seconds=120.0, stop_seconds=140.0, control_seconds=100.0,
             workers=None, controls=True):
    """A timed batch.  plan: [(a, b, index list or None)].  Never raises."""
    t_start = time.time()
    rep = {"label": label, "runner": "k65/route48", "made_with": MADE, "q": Q5, "m": M2,
           "T": T, "errors": {}, "plan": [[a, b, r] for a, b, r in plan]}
    try:
        rep.update(module_hashes())
        thr = threshold(Q5, M2 + 1, T)
        rep["thr"] = thr
        sp = E.Space(Q5, M2)
        gens = sp.gl_generators()
        deadline = t_start + unit_seconds
        reps, rep_seconds = {}, {}
        for a in sorted({p[0] for p in plan}):
            t0 = time.time()
            reps[a] = E.reps_with_zero(sp, a, gens, E.Clock(deadline))
            rep_seconds[str(a)] = round(time.time() - t0, 2)
        rep["orbit_reps"] = {str(a): len(R) for a, R in reps.items()}
        rep["orbit_seconds"] = rep_seconds
        tasks = []
        if controls:
            tasks += [("control", c[0], t_start + control_seconds) for c in CONTROL_PLAN]
        for a, b, idx in plan:
            R = reps[a]
            ids = range(len(R)) if idx is None else [i for i in idx if 0 <= i < len(R)]
            for i in ids:
                tasks.append(("unit", Q5, M2, T, thr, a, b, i, R[i], deadline, None))
        w = workers or max(1, min(6, (os.cpu_count() or 2) - 2))
        results, info = run_pool(tasks, w, t_start + stop_seconds)
        rep["pool"] = info
        if controls:
            ctl = {r["name"]: r for r in results if r.get("kind") == "control"}
            rep["control_errors"] = {n: r["error"] for n, r in ctl.items() if r["status"] != "done"}
            missing = [c[0] for c in CONTROL_PLAN if c[0] not in ctl]
            if missing:
                rep["control_errors"]["missing"] = missing
            cs = controls_summary({n: r["result"] for n, r in ctl.items() if r["status"] == "done"})
            rep["controls"], rep["controls_ok"] = cs, cs["ok"] and not rep["control_errors"]
        units = [r for r in results if r.get("kind") == "unit"]
        key = lambda u: (u["a"], u["b"], u["rep_index"])  # noqa: E731
        rep["units"] = sorted([u for u in units if u["status"] == "done"], key=key)
        rep["partial"] = sorted([[u["a"], u["b"], u["rep_index"], u.get("seconds")]
                                 for u in units if u["status"] == "partial"])
        rep["unit_errors"] = [u for u in units if u["status"] == "error"]
        seen = {key(u) for u in units if u["status"] != "not_started"}
        rep["not_run"] = sorted([[t[5], t[6], t[7]] for t in tasks
                                 if t[0] == "unit" and (t[5], t[6], t[7]) not in seen])
        cl = [(a, b) for a, b, _ in plan]
        by_cell, tot, hits = summarize(rep["units"], cl, {a: len(R) for a, R in reps.items()})
        rep["cells"], rep["totals"], rep["hits"] = by_cell, tot, hits
        rep["timing"] = [[u["a"], u["b"], u["rep_index"], u["seconds"], u["canonical"],
                          u["survivors"], u["unions"]] for u in rep["units"]]
    except Exception:
        rep["errors"]["run"] = traceback.format_exc()[-2500:]
    rep["seconds"] = round(time.time() - t_start, 1)
    return rep


# ---------------------------------------------------------------- long run (resumable)

def _log(fh, msg):
    line = "%s %s" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), msg)
    print(line, flush=True)
    if fh:
        fh.write(line + "\n")
        fh.flush()


def _load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except Exception:
        return None


def write_summary(out_dir, controls_ok, reps_count):
    units = []
    for a, b in CELLS47:
        for i in range(reps_count[a]):
            u = _load(unit_path(out_dir, a, b, i))
            if u and u.get("status") == "done":
                units.append(u)
    by_cell, tot, hits = summarize(units, CELLS47, reps_count)
    s = {"made_with": MADE, "runner": "k65/route48", "q": Q5, "m": M2, "T": T47,
         "thr": threshold(Q5, M2 + 1, T47), "controls_ok": controls_ok, "totals": tot,
         "cells": by_cell, "hits": hits[:200],
         "statement": statement(controls_ok, by_cell, tot, True),
         "written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    s.update(module_hashes())
    write_json(os.path.join(out_dir, "summary.json"), s)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description="k65 route 2: is there a 47-point Kakeya set in F_5^3?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=96.0)
    ap.add_argument("--cells", default="")
    ap.add_argument("--reverse", action="store_true")
    a = ap.parse_args(argv)
    out = os.path.abspath(a.out)
    os.makedirs(os.path.join(out, "units"), exist_ok=True)
    fh = open(os.path.join(out, "progress.log"), "a")
    t_end = time.time() + a.hours * 3600.0
    _log(fh, "k65 start workers=%d hours=%.1f python=%s %s" % (
        a.workers, a.hours, sys.implementation.name, sys.version.split()[0]))
    ctl = {}
    for name, _, _, _, _ in CONTROL_PLAN:
        ctl[name] = run_control(name, 600.0)
        _log(fh, "control %s ok=%s %.1fs" % (name, ctl[name]["ok"], ctl[name]["seconds_total"]))
    cs = controls_summary(ctl)
    write_json(os.path.join(out, "controls.json"), cs)
    if not cs["ok"]:
        _log(fh, "CONTROLS FAILED; stopping")
        return 2
    _log(fh, "controls ok")
    cl = list(CELLS47)
    if a.cells:
        want = [tuple(int(v) for v in c.split(",")) for c in a.cells.split(";") if c.strip()]
        cl = [c for c in cl if c in want]
    if a.reverse:
        cl = cl[::-1]
    sp = E.Space(Q5, M2)
    gens = sp.gl_generators()
    thr = threshold(Q5, M2 + 1, T47)
    reps = {}
    for aa in sorted({c[0] for c in CELLS47}):
        reps[aa] = E.reps_with_zero(sp, aa, gens)
        _log(fh, "reps a=%d: %d" % (aa, len(reps[aa])))
    tasks = []
    for aa, bb in cl:
        for i, A in enumerate(reps[aa]):
            if not os.path.exists(unit_path(out, aa, bb, i)):
                tasks.append(("unit", Q5, M2, T47, thr, aa, bb, i, A, t_end, out))
    _log(fh, "units to run: %d" % len(tasks))

    def on_result(r):
        _log(fh, "unit %d,%d #%d %s %.0fs canonical=%d survivors=%d unions=%d hits=%d allowed=%d" % (
            r["a"], r["b"], r["rep_index"], r["status"], r.get("seconds", 0), r["canonical"],
            r["survivors"], r["unions"], r["hits_total"], r["hits_allowed"]))

    run_pool(tasks, a.workers, t_end + 30, on_result=on_result)
    s = write_summary(out, cs["ok"], {aa: len(R) for aa, R in reps.items()})
    _log(fh, "summary: units %d/%d hits %d allowed %d; %s" % (
        s["totals"]["units_done"], s["totals"]["units_total"], s["totals"]["hits_total"],
        s["totals"]["hits_allowed"], s["statement"]))
    with open(os.path.join(out, "done.txt"), "w") as dh:
        dh.write(s["statement"] + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
