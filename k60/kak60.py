# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k60: is there a Kakeya set in F_5^3 with only 46 points?

Known (k50-k52, k58, k59; two independent programs each): every almost Kakeya set in F_5^3 has
at least 45 points, and no Kakeya set has exactly 45.  So K(5,3) >= 46.  k60 asks whether 46
is attained.  The best construction known has 53 points (AlphaEvolve, arXiv:2511.02864).

The reduction (q = 5, T = 46; the code is written for any q, m and T with the almost Kakeya
minimum equal to T - 1, which is what the controls exercise).

(1) Double count.  Let K be a Kakeya set with |K| = T.  Over the N = q^2 + q + 1 families of
    parallel planes, sum_F sum_i s_i(F)^2 = N T + (q + 1) T (T - 1), so some family F* has
    sum_i s_i(F*)^2 >= thr = ceil of that over N.  For T = 46: 31 * 46 + 6 * 46 * 45 = 13846,
    thr = 447 (the most even profile, 9+9+9+9+10, gives only 4 * 81 + 100 = 424).
(2) Frame.  An affine map sends F* to the planes t = const; K stays Kakeya, so it is almost
    Kakeya in this frame with a slice profile whose squares sum to >= thr.  As in k58, move
    the two smallest slices to t = 0, 1 (sizes a <= b, every other slice >= b) and normalise
    S_0 up to AGL(2, q), S_1 up to translation.  Only cells (a, b) whose largest possible
    square sum reaches thr survive: for T = 46 these are the 16 cells of k58 plus (6,9) and
    (8,8); dropped are (5,10), (6,10), (7,9), (8,9), (9,9) (kak58.cells58 with thr = 447).
(3) Unions of lines.  Pick one line of K in each of the q^2 non-horizontal directions of this
    frame; the union U is an almost Kakeya subset of K with the same S_0 and S_1, so
    T - 1 <= |U| <= T.
    Case A: every such choice gives |U| = T, i.e. U = K.  Then K is exactly the union the
    enumeration kak58.leaves picks (its shortcut, taking a line that adds nothing when one
    exists, is one such choice), and its bound (every later slice >= b) holds for K.  So K is
    a leaf of kak58.leaves with budget T - a - b and exactly T points, and its profile has
    square sum >= thr.  The leaf is tested for the q + 1 horizontal directions.
    Case B: some choice gives |U| = T - 1.  Then U is a (T-1)-point almost Kakeya set in this
    frame (a leaf of the same enumeration, since budget T - a - b >= T - 1 - a - b and U's
    later slices are >= b), and K = U + p for one point p.  If p lies in the slice of U of
    size s, K's square sum is U's plus 2 s + 1, which must reach thr.  So for every leaf with
    T - 1 points and every slice t with sq(U) + 2 s_t + 1 >= thr, we ask whether adding one
    point of slice t gives a full line in every horizontal direction (plus_one_points: for
    each direction not yet covered by a full line in some slice, the points that complete a
    line of that direction in slice t; the candidates must have a common point).
    For T = 46 the only qualifying U-profiles are (6,9,9,9,12) with p in the 12-slice and
    (8,8,8,8,13) with p in the 13-slice: every other profile of a 45-point almost Kakeya set
    (all lie in the six cells k58 dropped at 45) has square sum + 2 max + 1 < 447.
(4) If no leaf in the 18 cells is Kakeya (Case A) and no (T-1)-leaf plus one point is Kakeya
    (Case B), then no T-point Kakeya set exists and K(5,3) >= 47.  Every hit, if any, is
    re-checked literally with coordinates and would be a Kakeya set of at most 46 points,
    which would settle K(5,3) = 46.

Side products: every leaf with fewer than T - 1 points would contradict k50-k52 (counted as
below_T1); every leaf with T - 1 points in one of k58's 16 cells would contradict k58/k59
(at_T1 per cell).  Imports kak58.py (k58) and indep52.py (k52), both unchanged."""
import hashlib
import itertools
import multiprocessing as mp
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
K58 = os.path.join(os.path.dirname(HERE), "k58")
K52 = os.path.join(os.path.dirname(HERE), "k52")
for _p in (HERE, K58, K52):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import indep52 as I  # noqa: E402
import kak58 as K  # noqa: E402

OutOfTime = I.OutOfTime
nbits = I.nbits
MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def sha256_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def plus_one_points(slices, t, classes):
    """Plane points x (bit indices) such that adding (t, x) to the set whose slice masks are
    `slices` gives a full line in every horizontal direction.  Returns None if the set already
    has them all (then any point works), [] if no single point does."""
    St = slices[t]
    cand = None
    for cls in classes:
        if any((L & S) == L for S in slices for L in cls):
            continue
        c = 0
        for L in cls:
            miss = L & ~St
            if miss and not (miss & (miss - 1)):
                c |= miss
        cand = c if cand is None else cand & c
        if not cand:
            return []
    if cand is None:
        return None
    return list(I.members(cand))


def _record_hit(rec, kind, geo, A, B, S, sizes, t, x, thr, keep):
    pts = K.points_of(geo, A, B, S)
    prof = list(sizes)
    added = None
    if kind == "B":
        pts = sorted(set(pts) | {(t,) + tuple(geo.pts[x])})
        prof[t] += 1
        added = [t] + list(geo.pts[x])
    sq = sum(s * s for s in prof)
    lit = K.is_kakeya(geo.q, geo.m + 1, pts)
    rec["hits_total"] += 1
    if sq >= thr:
        rec["hits_profile_pass"] += 1
    if not lit:
        rec["hits_literal_fail"] += 1
    if len(rec["hits"]) < keep:
        rec["hits"].append({"kind": kind, "size": len(pts), "profile": prof,
                            "square_sum": sq, "profile_pass": sq >= thr,
                            "point_added": added, "literal_kakeya": lit,
                            "points": [list(p) for p in pts]})


def run_unit(geo, classes, A, a, b, T, thr, deadline, literal=False, keep=20):
    """One first slice A, second slices of b points: every leaf of at most T points.  Leaves
    with T points are tested for the horizontal directions (Case A); leaves with T - 1 points
    are tested with one extra point in each slice (Case B; counted as 'checked' only for the
    slices the threshold allows).  literal=True (controls) also checks every leaf, the fast
    horizontal test and the plus-one test against literal coordinate brute force."""
    q, m = geo.q, geo.m
    dim = m + 1
    rec = {"rep": list(A), "b_sets": 0, "canonical": 0, "leaves": 0, "by_total": {},
           "below_T1": 0, "below_examples": [], "at_T1": 0, "at_T": 0, "profile_pass": 0,
           "u_kakeya": 0, "caseA_kakeya": 0, "caseA_profile_pass": 0,
           "caseB_slices_checked": 0, "caseB_kakeya": 0, "caseB_profile_pass": 0,
           "hits_total": 0, "hits_profile_pass": 0, "hits_literal_fail": 0, "hits": [],
           "literal_mismatch": 0, "literal_not_almost": 0, "plus_one_mismatch": 0}
    budget = T - a - b
    Amask = I.mask_of(A)
    for B in I.admissible_B(geo, A, b, deadline):
        rec["b_sets"] += 1
        if not I.is_canonical(geo, B):
            continue
        rec["canonical"] += 1
        seen = set()
        for S in K.leaves(geo, A, B, b, budget, deadline):
            if S in seen:
                continue
            seen.add(S)
            sizes = [a, b] + [nbits(x) for x in S]
            tot = sum(sizes)
            rec["leaves"] += 1
            key = str(tot)
            rec["by_total"][key] = rec["by_total"].get(key, 0) + 1
            slices = [Amask, B] + list(S)
            sq = sum(s * s for s in sizes)
            hz = K.horizontal_ok(slices, classes)
            if literal:
                pts = K.points_of(geo, A, B, S)
                if not I.is_almost_kakeya(q, m, pts):
                    rec["literal_not_almost"] += 1
                if K.is_kakeya(q, dim, pts) != hz:
                    rec["literal_mismatch"] += 1
            if tot < T - 1:
                rec["below_T1"] += 1
                if len(rec["below_examples"]) < 3:
                    pts = K.points_of(geo, A, B, S)
                    rec["below_examples"].append(
                        {"size": len(pts), "almost_ok": I.is_almost_kakeya(q, m, pts),
                         "points": [list(p) for p in pts]})
            elif tot == T - 1:
                rec["at_T1"] += 1
                if hz:
                    rec["u_kakeya"] += 1
                    _record_hit(rec, "U", geo, A, B, S, sizes, None, None, thr, keep)
                for t in range(q):
                    allowed = sq + 2 * sizes[t] + 1 >= thr
                    if allowed:
                        rec["caseB_slices_checked"] += 1
                    xs = plus_one_points(slices, t, classes)
                    if literal:
                        pts0 = K.points_of(geo, A, B, S)
                        outside = [x for x in range(geo.n) if not (slices[t] >> x) & 1]
                        brute = [x for x in outside
                                 if K.is_kakeya(q, dim, pts0 + [(t,) + tuple(geo.pts[x])])]
                        fast = outside if xs is None else sorted(xs)
                        if sorted(brute) != sorted(fast):
                            rec["plus_one_mismatch"] += 1
                    if xs:
                        for x in xs:
                            rec["caseB_kakeya"] += 1
                            if allowed:
                                rec["caseB_profile_pass"] += 1
                            _record_hit(rec, "B", geo, A, B, S, sizes, t, x, thr, keep)
            else:
                rec["at_T"] += 1
                passes = sq >= thr
                if passes:
                    rec["profile_pass"] += 1
                if hz:
                    rec["caseA_kakeya"] += 1
                    if passes:
                        rec["caseA_profile_pass"] += 1
                    _record_hit(rec, "A", geo, A, B, S, sizes, None, None, thr, keep)
    return rec


SUMS = ("leaves", "below_T1", "at_T1", "at_T", "profile_pass", "u_kakeya", "caseA_kakeya",
        "caseA_profile_pass", "caseB_slices_checked", "caseB_kakeya", "caseB_profile_pass",
        "hits_total", "hits_profile_pass", "hits_literal_fail", "literal_mismatch",
        "literal_not_almost", "plus_one_mismatch")


def run_small(q, m, T, seconds, literal=True):
    """Every kept cell of the (small) case q, m, T with thr = threshold, serially."""
    dl = I.Deadline(time.time() + seconds)
    geo = I.Geometry(q, m)
    group = geo.affine_group()
    classes = K.planar_line_classes(geo)
    thr = K.threshold(q, m + 1, T)
    out = {"q": q, "m": m, "T": T, "thr": thr, "complete": False, "cells": [],
           "cells_all": [list(c) for c in I.cell_sizes(q, q ** m, T)], "hit_examples": []}
    for k in SUMS:
        out[k] = 0
    reps = {}
    try:
        for a, b in K.cells58(q, m, T, thr):
            if a not in reps:
                reps[a] = I.orbit_reps(geo, a, group, dl)
            for A in reps[a]:
                r = run_unit(geo, classes, A, a, b, T, thr, dl, literal=literal, keep=2)
                for k in SUMS:
                    out[k] += r[k]
                if len(out["hit_examples"]) < 2:
                    out["hit_examples"] += r["hits"][:2 - len(out["hit_examples"])]
            out["cells"].append([a, b])
        out["complete"] = True
    except OutOfTime:
        pass
    return out


def run_controls(seconds=240.0):
    """Positive controls (the method must find a hit where a Kakeya set of T points exists
    and T - 1 is the almost Kakeya minimum): F_3^2 at 7, F_3^3 at 13.  Negative controls
    (no hit): F_3^2 at 6, F_3^3 at 12, F_5^2 at 16 (planar minimum 17).  Every leaf, the
    horizontal test and the plus-one test are checked against literal brute force."""
    out = {}
    t0 = time.time()
    out["thr"] = {"q5_T46": K.threshold(5, 3, 46), "q5_T45": K.threshold(5, 3, 45),
                  "q3_T13": K.threshold(3, 3, 13), "q3m1_T7": K.threshold(3, 2, 7)}
    out["cells_q5_T46"] = [list(c) for c in K.cells58(5, 2, 46, K.threshold(5, 3, 46))]
    out["cells_q5_T46_all"] = [list(c) for c in I.cell_sizes(5, 25, 46)]
    full = [list(p) for p in itertools.product(range(5), repeat=3)]
    out["literal_F5_3_all"] = K.is_kakeya(5, 3, full)
    out["literal_F5_3_minus_plane"] = K.is_kakeya(5, 3, [p for p in full if p[0] != 0])
    plan = (("F3_2_T7", 3, 1, 7, 0.08), ("F3_2_T6", 3, 1, 6, 0.08),
            ("F3_3_T13", 3, 2, 13, 0.3), ("F3_3_T12", 3, 2, 12, 0.3),
            ("F5_2_T16", 5, 1, 16, 0.24))
    for name, q, m, T, share in plan:
        out[name] = run_small(q, m, T, seconds * share)
    out["seconds"] = round(time.time() - t0, 2)
    ok = (out["thr"]["q5_T46"] == 447 and out["thr"]["q5_T45"] == 429
          and out["literal_F5_3_all"] is True and out["literal_F5_3_minus_plane"] is False)
    for name in ("F3_2_T7", "F3_3_T13"):
        r = out[name]
        ok = ok and r["complete"] and r["hits_total"] > 0 and r["hits_profile_pass"] > 0
    for name in ("F3_2_T6", "F3_3_T12", "F5_2_T16"):
        r = out[name]
        ok = ok and r["complete"] and r["hits_total"] == 0
    for name, _, _, _, _ in plan:
        r = out[name]
        ok = ok and r["literal_mismatch"] == 0 and r["literal_not_almost"] == 0
        ok = ok and r["plus_one_mismatch"] == 0 and r["hits_literal_fail"] == 0
        ok = ok and r["below_T1"] == 0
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


def _ping(x):
    return x + 1


def _geo(q, m):
    if (q, m) not in _CACHE:
        g = I.Geometry(q, m)
        _CACHE[(q, m)] = (g, K.planar_line_classes(g))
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
        pool = ctx.Pool(workers, initializer=_lower_priority)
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


CELL_SUMS = ("b_sets", "canonical", "leaves", "below_T1", "at_T1", "at_T", "profile_pass",
             "u_kakeya", "caseA_kakeya", "caseA_profile_pass", "caseB_slices_checked",
             "caseB_kakeya", "caseB_profile_pass", "hits_total", "hits_profile_pass",
             "hits_literal_fail")


def gate_run(label, plan, q=5, m=2, T=46, unit_seconds=420.0, stop_seconds=450.0,
             workers=None, controls=True):
    """plan: list of (a, b, index_list or None).  Returns the report (never raises)."""
    t_start = time.time()
    rep = {"label": label, "runner": "k60/kak60", "made_with": MADE,
           "q": q, "m": m, "T": T, "errors": {}, "plan": [[a, b, r] for a, b, r in plan]}
    try:
        rep["indep52_sha256"] = sha256_of(os.path.join(K52, "indep52.py"))
        rep["kak58_sha256"] = sha256_of(os.path.join(K58, "kak58.py"))
        rep["kak60_sha256"] = sha256_of(os.path.abspath(__file__))
        thr = K.threshold(q, m + 1, T)
        rep["thr"] = thr
        rep["cells_all"] = [list(c) for c in I.cell_sizes(q, q ** m, T)]
        rep["cells_kept"] = [list(c) for c in K.cells58(q, m, T, thr)]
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
            want = list(range(n)) if idx is None else sorted(i for i in idx if 0 <= i < n)
            mine = [u for u in rep["units"] if (u["a"], u["b"]) == (a, b)]
            done = sorted({u["rep_index"] for u in mine})
            c = {"a": a, "b": b, "reps_total": n, "reps_planned": len(want),
                 "reps_done": len(done), "planned_done": done == want,
                 "complete": done == list(range(n)),
                 "seconds": round(sum(u["seconds"] for u in mine), 2)}
            for k in CELL_SUMS:
                c[k] = sum(u[k] for u in mine)
            cells["%d,%d" % (a, b)] = c
        rep["cells"] = cells
        rep["hits"] = [dict(h, a=u["a"], b=u["b"], rep_index=u["rep_index"])
                       for u in rep["units"] for h in u["hits"]]
    except Exception:
        rep["errors"]["run"] = traceback.format_exc()[-2500:]
    rep["seconds"] = round(time.time() - t_start, 1)
    return rep
