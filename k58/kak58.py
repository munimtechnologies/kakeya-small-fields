# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k58: is there a Kakeya set in F_5^3 with only 45 points?

A Kakeya set holds a full line in EVERY direction of F_q^3 (all q^2 + q + 1 of them); an almost
Kakeya set (Bukh and Chao) only in the q^2 directions not parallel to a fixed family of
parallel planes.  k50-k52 showed (computer-assisted, two independent programs) that every
almost Kakeya set in F_5^3 has at least 45 points.  A Kakeya set is almost Kakeya with respect
to EVERY family of parallel planes, so every Kakeya set in F_5^3 has at least 45 points too.
k58 asks whether 45 is attained.

The reduction.  Let K be a Kakeya set in F_q^3, |K| = T, and assume T is the almost Kakeya
minimum (T = 45 for q = 5).

(1) A frame with uneven slices.  There are N = q^2 + q + 1 families of parallel planes.  For a
    family F with slices s_0(F), ..., s_(q-1)(F) (points of K in each plane),
        sum_F sum_i s_i(F)^2 = N T + c T (T - 1),   c = q + 1,
    because an ordered pair of distinct points lies in a common plane of F exactly when F's
    normal is orthogonal to their difference, which happens for c = q + 1 of the N normals.
    So some family F* has sum_i s_i(F*)^2 >= thr = ceil((N T + c T (T - 1)) / N).  For q = 5,
    T = 45: N = 31, c = 6, thr = ceil(13275 / 31) = 429, while equal slices give 405.
(2) An affine map sends F* to the planes t = const; K stays Kakeya, so it is almost Kakeya
    in the usual sense, with a slice profile whose squares sum to >= thr.  Exactly as in k50
    and k52, move the two smallest slices to t = 0, 1 (a = |S_0| <= b = |S_1| <= |S_t|) and
    normalise S_0 up to AGL(2, q) and S_1 up to translation.  These maps are affine maps of
    F_q^3 and keep K Kakeya.  So K appears in some cell (a, b) whose largest possible square
    sum reaches thr; with every slice t >= 2 at least b, that largest sum is
    a^2 + b^2 + (q-3) b^2 + (T - a - (q-2) b)^2 (max_square_sum).
    For q = 5, T = 45 this removes the cells (5,10), (6,9), (7,9), (8,8), (8,9) and (9,9): the
    most expensive cells of the k51/k52 search, and (9,9), the only cell holding Dvir's set in
    its usual frame.
(3) K is a union of lines through S_0 and S_1.  For each non-horizontal direction u pick a
    line of K in direction u; their union K' is an almost Kakeya subset of K with the same
    S_0 and S_1, so |K'| >= T = |K| and K' = K.  The completion search below enumerates every
    union of such lines (one per u) of total size <= T, with the same branch-and-bound as
    indep52.best_completion but listing all leaves instead of the best one.  Its one shortcut
    (if some line for u adds no new point, take only that one) never leaves K: a line already
    inside the partial union lies in K.  Its bound counts every later slice as at least b,
    which holds for K.  So K is a leaf.
(4) A leaf is Kakeya iff some slice (S_0, S_1 or a completed slice) contains a full planar
    line in each of the q + 1 horizontal directions (the non-horizontal lines are there by
    construction).  This fast test is cross-checked against a literal coordinate check on
    every leaf of the control runs, and every hit is re-checked literally.

So if no leaf in the surviving cells is Kakeya, there is no 45-point Kakeya set in F_5^3,
and the smallest one has at least 46 points.  Step (3) uses the k50-k52 result that nothing
smaller than 45 is almost Kakeya; leaves below T are counted and must not exist.

Imports indep52.py (k52, unchanged) for the geometry, the orbit representatives, the
admissible second slices and their canonical test; the completion enumeration, the Kakeya
tests, the threshold and the runner are new here."""
import hashlib
import itertools
import multiprocessing as mp
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
K52 = os.path.join(os.path.dirname(HERE), "k52")
for _p in (HERE, K52):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import indep52 as I  # noqa: E402

OutOfTime = I.OutOfTime
nbits = I.nbits


def sha256_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def threshold(q, dim, T):
    """Least possible value of max over plane families of sum of squared slice sizes."""
    N = (q ** dim - 1) // (q - 1)
    c = (q ** (dim - 1) - 1) // (q - 1)
    num = N * T + c * T * (T - 1)
    return -(-num // N)


def max_square_sum(q, a, b, T):
    """Largest sum of squared slice sizes of a T-point profile with smallest two a <= b and
    every other slice >= b; None if no such profile exists."""
    k = q - 2
    R = T - a - b
    if k <= 0:
        return a * a + b * b if R == 0 else None
    last = R - (k - 1) * b
    if last < b:
        return None
    return a * a + b * b + (k - 1) * b * b + last * last


def cells58(q, m, T, thr):
    return [(a, b) for a, b in I.cell_sizes(q, q ** m, T)
            if (max_square_sum(q, a, b, T) or -1) >= thr]


def planar_line_classes(geo):
    """For each direction of F_q^m (first non-zero coordinate 1): the masks of its q^(m-1)
    parallel lines."""
    q = geo.q
    out = []
    for v, c in enumerate(geo.pts):
        nz = [x for x in c if x]
        if not nz or nz[0] != 1:
            continue
        lines = set()
        for x in range(geo.n):
            mask = 0
            for s in range(q):
                mask |= 1 << geo.plus[x][geo.times[s][v]]
            lines.add(mask)
        out.append(sorted(lines))
    return out


def horizontal_ok(slices, classes):
    for cls in classes:
        if not any((L & S) == L for S in slices for L in cls):
            return False
    return True


def directions(q, dim):
    return [v for v in itertools.product(range(q), repeat=dim)
            if any(v) and [x for x in v if x][0] == 1]


def is_kakeya(q, dim, points):
    """Literal check with coordinates: a full line in every direction of F_q^dim."""
    P = set(tuple(p) for p in points)
    for d in directions(q, dim):
        if not any(all(tuple((x[j] + s * d[j]) % q for j in range(dim)) in P
                       for s in range(1, q)) for x in P):
            return False
    return True


def points_of(geo, A, Bmask, S):
    pts = [(0,) + geo.pts[x] for x in A]
    pts += [(1,) + geo.pts[x] for x in I.members(Bmask)]
    for i, M in enumerate(S):
        pts += [(i + 2,) + geo.pts[x] for x in I.members(M)]
    return sorted(set(pts))


def leaves(geo, A, Bmask, b, budget, deadline):
    """Every union of lines (one per non-horizontal direction u, through S_0 = A and
    S_1 = B) whose slices t >= 2 hold at most `budget` points in all, among those the bound
    lets through; complete for unions whose slices t >= 2 all have >= b points.  Yields the
    tuple of slice masks (t = 2..q-1); the same union may come more than once."""
    q, n = geo.q, geo.n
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

    def bound(k, S, cnt):
        tot = 0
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
            v = cnt[i] + c
            tot += v if v > b else b
        return tot

    def dfs(k, S, cnt):
        deadline.step()
        if bound(k, S, cnt) > budget:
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


def run_unit(geo, classes, A, a, b, T, thr, deadline, literal=False, keep=3):
    """One first slice A, second slices of b points.  Counts every distinct leaf, applies the
    profile threshold and the Kakeya test.  literal=True also checks every leaf literally
    (controls only)."""
    rec = {"rep": list(A), "b_sets": 0, "canonical": 0, "leaves": 0, "by_total": {},
           "below_T": 0, "below_examples": [], "profile_pass": 0, "kakeya": [],
           "kakeya_profile_pass": 0, "literal_mismatch": 0, "literal_not_almost": 0}
    budget = T - a - b
    Amask = I.mask_of(A)
    dim = geo.m + 1
    for B in I.admissible_B(geo, A, b, deadline):
        rec["b_sets"] += 1
        if not I.is_canonical(geo, B):
            continue
        rec["canonical"] += 1
        seen = set()
        for S in leaves(geo, A, B, b, budget, deadline):
            if S in seen:
                continue
            seen.add(S)
            sizes = [a, b] + [nbits(x) for x in S]
            tot = sum(sizes)
            rec["leaves"] += 1
            key = str(tot)
            rec["by_total"][key] = rec["by_total"].get(key, 0) + 1
            if tot < T:
                rec["below_T"] += 1
                if len(rec["below_examples"]) < keep:
                    pts = points_of(geo, A, B, S)
                    rec["below_examples"].append(
                        {"size": len(pts), "almost_ok": I.is_almost_kakeya(geo.q, geo.m, pts),
                         "points": [list(p) for p in pts]})
            passes = tot == T and sum(s * s for s in sizes) >= thr
            if passes:
                rec["profile_pass"] += 1
            hz = horizontal_ok([Amask, B] + list(S), classes)
            if literal:
                pts = points_of(geo, A, B, S)
                if not I.is_almost_kakeya(geo.q, geo.m, pts):
                    rec["literal_not_almost"] += 1
                if is_kakeya(geo.q, dim, pts) != hz:
                    rec["literal_mismatch"] += 1
            if hz:
                if passes:
                    rec["kakeya_profile_pass"] += 1
                if len(rec["kakeya"]) < 20:
                    pts = points_of(geo, A, B, S)
                    rec["kakeya"].append({"size": len(pts), "profile": sizes,
                                          "profile_pass": passes,
                                          "literal_kakeya": is_kakeya(geo.q, dim, pts),
                                          "points": [list(p) for p in pts]})
    return rec


def run_small(q, m, T, thr, seconds, literal=True):
    """Every cell of the (small) case q, m, T, serially; for the controls."""
    dl = I.Deadline(time.time() + seconds)
    geo = I.Geometry(q, m)
    group = geo.affine_group()
    classes = planar_line_classes(geo)
    out = {"q": q, "m": m, "T": T, "thr": thr, "complete": False, "cells": [],
           "leaves": 0, "below_T": 0, "kakeya": 0, "kakeya_profile_pass": 0,
           "profile_pass": 0, "literal_mismatch": 0, "literal_not_almost": 0, "at_T": 0}
    reps = {}
    try:
        for a, b in cells58(q, m, T, thr):
            if a not in reps:
                reps[a] = I.orbit_reps(geo, a, group, dl)
            for A in reps[a]:
                r = run_unit(geo, classes, A, a, b, T, thr, dl, literal=literal)
                out["leaves"] += r["leaves"]
                out["below_T"] += r["below_T"]
                out["kakeya"] += sum(1 for k in r["kakeya"])
                out["kakeya_profile_pass"] += r["kakeya_profile_pass"]
                out["profile_pass"] += r["profile_pass"]
                out["literal_mismatch"] += r["literal_mismatch"]
                out["literal_not_almost"] += r["literal_not_almost"]
                out["at_T"] += r["by_total"].get(str(T), 0)
                if any(not k["literal_kakeya"] for k in r["kakeya"]):
                    out["kakeya_literal_fail"] = True
            out["cells"].append([a, b])
        out["complete"] = True
    except OutOfTime:
        pass
    return out


def brute_planar(q, sizes):
    """Literal brute force in F_q^2: number of Kakeya sets of each size."""
    pts = list(itertools.product(range(q), repeat=2))
    return {str(k): sum(1 for S in itertools.combinations(pts, k) if is_kakeya(q, 2, S))
            for k in sizes}


def run_controls(seconds=150.0):
    out = {}
    t0 = time.time()
    out["brute_F3_2"] = brute_planar(3, (6, 7))
    full = [list(p) for p in itertools.product(range(5), repeat=3)]
    out["literal_F5_3_all"] = is_kakeya(5, 3, full)
    out["literal_F5_3_minus_plane"] = is_kakeya(5, 3, [p for p in full if p[0] != 0])
    out["literal_F5_3_minus_point"] = is_kakeya(5, 3, full[1:])
    out["thr"] = {"q5_T45": threshold(5, 3, 45), "q3_T12": threshold(3, 3, 12),
                  "q3_T13": threshold(3, 3, 13)}
    out["cells_q5_T45"] = [list(c) for c in cells58(5, 2, 45, threshold(5, 3, 45))]
    out["F3_3_T12_all"] = run_small(3, 2, 12, 0, seconds / 3)
    out["F3_3_T13_all"] = run_small(3, 2, 13, 0, seconds / 3)
    out["F5_2_T15_all"] = run_small(5, 1, 15, 0, seconds / 6)
    out["F5_2_T17_all"] = run_small(5, 1, 17, 0, seconds / 6)
    out["seconds"] = round(time.time() - t0, 2)
    a12, f15 = out["F3_3_T12_all"], out["F5_2_T15_all"]
    ok = (out["brute_F3_2"] == {"6": 0, "7": out["brute_F3_2"]["7"]}
          and out["brute_F3_2"]["7"] > 0
          and out["literal_F5_3_all"] is True
          and out["literal_F5_3_minus_plane"] is False
          and out["literal_F5_3_minus_point"] is True
          and out["thr"]["q5_T45"] == 429
          and a12["complete"] and a12["kakeya"] == 0 and a12["below_T"] == 0
          and a12["at_T"] > 0
          and f15["complete"] and f15["kakeya"] == 0 and f15["below_T"] == 0
          and f15["at_T"] > 0)
    for k in ("F3_3_T12_all", "F3_3_T13_all", "F5_2_T15_all", "F5_2_T17_all"):
        r = out[k]
        ok = ok and r["literal_mismatch"] == 0 and r["literal_not_almost"] == 0
        ok = ok and not r.get("kakeya_literal_fail")
    return out, bool(ok)


_CACHE = {}


def _lower_priority():
    try:
        if os.name == "nt":
            import ctypes
            k32 = ctypes.windll.kernel32
            k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)
        else:
            os.nice(10)
    except Exception:
        pass


def _init():
    _lower_priority()


def _ping(x):
    return x + 1


def _geo(q, m):
    if (q, m) not in _CACHE:
        g = I.Geometry(q, m)
        _CACHE[(q, m)] = (g, planar_line_classes(g))
    return _CACHE[(q, m)]


def _work(task):
    if task[0] == "controls":
        try:
            c, ok = run_controls()
            return {"kind": "controls", "controls": c, "controls_ok": ok, "pid": os.getpid()}
        except Exception:
            return {"kind": "controls", "error": traceback.format_exc()[-2000:]}
    _, q, m, T, thr, a, b, i, A, deadline = task
    rec = {"kind": "unit", "a": a, "b": b, "rep_index": i}
    if time.time() >= deadline - 1.0:
        rec["status"] = "not_started"
        return rec
    t0 = time.time()
    try:
        geo, classes = _geo(q, m)
        r = run_unit(geo, classes, tuple(A), a, b, T, thr, I.Deadline(deadline))
        rec.update(r)
        rec["status"] = "done"
    except OutOfTime:
        rec["status"] = "partial"
    except Exception:
        rec["status"] = "error"
        rec["error"] = traceback.format_exc()[-2000:]
    rec["seconds"] = round(time.time() - t0, 2)
    rec["pid"] = os.getpid()
    return rec


def run_parallel(tasks, workers, hard_stop):
    info = {"workers": workers}
    results = []
    pool = None
    try:
        ctx = mp.get_context("spawn")
        pool = ctx.Pool(workers, initializer=_init)
        t0 = time.time()
        pool.apply_async(_ping, (1,)).get(timeout=90)
        info["startup_seconds"] = round(time.time() - t0, 2)
    except Exception:
        info["pool_error"] = traceback.format_exc()[-1500:]
        if pool is not None:
            pool.terminate()
        pool = None
    if pool is None:
        for t in tasks:
            if time.time() >= hard_stop:
                break
            results.append(_work(t))
        return results, "serial", info
    try:
        it = pool.imap_unordered(_work, tasks, chunksize=1)
        for _ in range(len(tasks)):
            left = hard_stop - time.time()
            if left <= 0:
                info["hard_stop_hit"] = True
                break
            try:
                results.append(it.next(timeout=left))
            except mp.TimeoutError:
                info["hard_stop_hit"] = True
                break
    finally:
        pool.terminate()
        pool.join()
    return results, "parallel", info


def gate_run(label, plan, q=5, m=2, T=45, unit_seconds=420.0, stop_seconds=450.0,
             workers=None, controls=True):
    """plan: list of (a, b, index_list or None).  Returns the report (never raises)."""
    t_start = time.time()
    rep = {"label": label, "runner": "k58/kak58",
           "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
           "q": q, "m": m, "T": T, "errors": {}, "plan": [[a, b, r] for a, b, r in plan]}
    try:
        rep["indep52_sha256"] = sha256_of(os.path.join(K52, "indep52.py"))
        rep["kak58_sha256"] = sha256_of(os.path.abspath(__file__))
        thr = threshold(q, m + 1, T)
        rep["thr"] = thr
        rep["cells_all"] = [list(c) for c in I.cell_sizes(q, q ** m, T)]
        rep["cells_kept"] = [list(c) for c in cells58(q, m, T, thr)]
        geo = I.Geometry(q, m)
        group = geo.affine_group()
        rep["group_order"] = len(group)
        deadline = t_start + unit_seconds
        reps = {}
        t0 = time.time()
        for a in sorted({p[0] for p in plan}):
            reps[a] = I.orbit_reps(geo, a, group, I.Deadline(deadline))
        rep["orbit_reps"] = {str(a): len(R) for a, R in reps.items()}
        rep["orbit_seconds"] = round(time.time() - t0, 2)
        tasks = [("controls",)] if controls else []
        for a, b, idx in plan:
            R = reps[a]
            ids = range(len(R)) if idx is None else [i for i in idx if 0 <= i < len(R)]
            for i in ids:
                tasks.append(("unit", q, m, T, thr, a, b, i, list(R[i]), deadline))
        w = workers or max(1, min(6, (os.cpu_count() or 2) - 2))
        results, mode, info = run_parallel(tasks, w, t_start + stop_seconds)
        rep["mode"], rep["pool"] = mode, info
        ctl = [r for r in results if r.get("kind") == "controls"]
        if controls:
            if ctl and "error" not in ctl[0]:
                rep["controls"], rep["controls_ok"] = ctl[0]["controls"], ctl[0]["controls_ok"]
            else:
                rep["controls"], rep["controls_ok"] = (ctl[0] if ctl else None), False
        units = [r for r in results if r.get("kind") == "unit"]
        order = lambda u: (u["a"], u["b"], u["rep_index"])  # noqa: E731
        rep["units"] = sorted([u for u in units if u["status"] == "done"], key=order)
        rep["partial"] = sorted([[u["a"], u["b"], u["rep_index"]] for u in units
                                 if u["status"] == "partial"])
        rep["unit_errors"] = [u for u in units if u["status"] == "error"]
        seen = {(u["a"], u["b"], u["rep_index"]) for u in units
                if u["status"] != "not_started"}
        rep["not_run"] = sorted([[t[5], t[6], t[7]] for t in tasks
                                 if t[0] == "unit" and (t[5], t[6], t[7]) not in seen])
        cells = {}
        for a, b, idx in plan:
            n = len(reps[a])
            mine = [u for u in rep["units"] if (u["a"], u["b"]) == (a, b)]
            done = sorted({u["rep_index"] for u in mine})
            cells["%d,%d" % (a, b)] = {
                "a": a, "b": b, "reps_total": n, "reps_done": len(done),
                "complete": done == list(range(n)),
                "b_sets": sum(u["b_sets"] for u in mine),
                "canonical": sum(u["canonical"] for u in mine),
                "leaves": sum(u["leaves"] for u in mine),
                "below_T": sum(u["below_T"] for u in mine),
                "profile_pass": sum(u["profile_pass"] for u in mine),
                "kakeya": sum(len(u["kakeya"]) for u in mine),
                "kakeya_profile_pass": sum(u["kakeya_profile_pass"] for u in mine),
                "seconds": round(sum(u["seconds"] for u in mine), 2)}
        rep["cells"] = cells
        rep["kakeya_hits"] = [dict(k, a=u["a"], b=u["b"], rep_index=u["rep_index"])
                              for u in rep["units"] for k in u["kakeya"]]
    except Exception:
        rep["errors"]["run"] = traceback.format_exc()[-2500:]
    rep["seconds"] = round(time.time() - t_start, 1)
    return rep
