# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k64: is there a Kakeya set in F_5^3 with only 47 points?

Known (this repository, two independent routes each; computer-assisted, not human-checked):
every almost Kakeya set in F_5^3 has at least 45 points (k50-k53) and every Kakeya set has at
least 47 (k58-k62, release v1.56.0).  The best construction has 53 points (AlphaEvolve,
arXiv:2511.02864).  k64 asks whether 47 is attained.  If not, K(5,3) >= 48.

The reduction (written for any q, m, T with T - 2 <= the almost Kakeya minimum; T = 47 here).

(1) Double count.  Let K be a Kakeya set with |K| = T.  Over the N = q^2 + q + 1 families of
    parallel planes, sum_F sum_i s_i(F)^2 = N T + (q + 1) T (T - 1), so some family has slice
    square sum >= thr = ceil of that over N.  T = 47: 31 * 47 + 6 * 47 * 46 = 14429, thr = 466.
(2) Frame.  An affine map sends that family to the planes t = const and the two smallest
    slices to t = 0, 1 (sizes a <= b, every other slice >= b); S_0 = A is normalised up to
    AGL(2, q) and S_1 = B up to translation (kak58 step (2)).  Only cells (a, b) whose largest
    square sum reaches thr survive (kak58.cells58): for T = 47 these are the 18 cells of the
    46-point search plus (3,11) and (5,10), 20 cells, 432 first-slice orbits.
(3) Unions of lines.  Pick one line of K in each of the q^2 non-horizontal directions; each
    passes through A and B.  Let U = A + B + the points of these lines in slices 2..q-1.  U is
    an almost Kakeya subset of K, so |U| >= 45 (k50-k53) and K = U plus k = T - |U| <= 2
    points, all in slices 2..q-1 (U already holds all of K's slices 0 and 1).  kak58.leaves
    (unchanged) lists every such union with slices 2..q-1 summing to at most T - a - b:
    following K's lines, its shortcut (take a line that adds no new point) stays inside K, and
    its bound counts each later slice as max(count, b) <= |K_t|, so it never cuts K's path.
    So U is a leaf with T - 2 <= |U| <= T.
(4) For each leaf with k = T - |U|:
    k = 0 (case A): U = K; test the q + 1 horizontal directions (kak58.horizontal_ok).
    k = 1 (case B): every point p outside U in slices 2..q-1 with U + p Kakeya (plus_one,
          built on kak60.plus_one_points).
    k = 2 (case C): every pair P outside U in slices 2..q-1 with U + P Kakeya (plus_two
          below: the first uncovered horizontal direction must get a full line in some slice
          t >= 2; that line misses one or two points of the slice, which must be in P; if one,
          the other point of P is a plus_one point of U + it).
    Every Kakeya set found is re-checked literally with coordinates.  A hit is "allowed" when
    its profile in this frame has square sum >= thr and every slice t >= 2 has >= b points
    (both hold for K in step (2)).
(5) If no leaf in the 20 cells yields an allowed hit, no 47-point Kakeya set exists and
    K(5,3) >= 48.  Any hit at all would be a 47-point Kakeya set, so K(5,3) = 47.

Controls (run_controls64, every leaf literal): the whole pipeline (cells, normalisation,
leaves, cases A/B/C, allowed filter) must recover EVERY Kakeya set of the given size, checked
by brute force over all subsets and closure under the affine group: F_3^2 at 7 and 8 and
F_5^2 at 17 (the planar minimum, 2 above the almost Kakeya minimum 15, so cases B and C are
needed).  It must find nothing in F_3^2 at 6, F_5^2 at 16 and F_3^3 at 12, and find allowed
hits in F_3^3 at 13.  plus_one and plus_two are compared with literal brute force on every
leaf of the controls.

Run: python kak64.py --out DIR [--workers 4] [--hours 96] [--cells "8,8;5,10"] [--reverse]
Each finished unit (cell, orbit) is written to DIR/units/a-b-i.json at once, so a stopped run
resumes where it was.  DIR/summary.json and DIR/controls.json hold the results.
Imports indep52.py (k52), kak58.py (k58) and kak60.py (k60), all unchanged.

Change log: 2026-12-04 (second filing) the folder constants are now DIR52/DIR58/DIR60; in the
first filing the folder name K60 was shadowed by the imported module kak60 (also named K60),
so the gate batch stopped at its first line.  No search logic changed."""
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
DIR52 = os.path.join(ROOT, "k52")
DIR58 = os.path.join(ROOT, "k58")
DIR60 = os.path.join(ROOT, "k60")
for _p in (HERE, DIR60, DIR58, DIR52):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import indep52 as I  # noqa: E402
import kak58 as K  # noqa: E402
import kak60 as K60  # noqa: E402

OutOfTime = I.OutOfTime
nbits = I.nbits
MADE = "AI agents working in MV2's name; not checked by a human mathematician"
Q, M, T47 = 5, 2, 47
CELLS47 = [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7),
           (5, 8), (5, 9), (5, 10), (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8), (8, 8)]
ORBITS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}  # AGL(2,5) orbits on k-subsets of F_5^2


def sha256_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def module_hashes():
    return {"indep52_sha256": sha256_of(os.path.join(DIR52, "indep52.py")),
            "kak58_sha256": sha256_of(os.path.join(DIR58, "kak58.py")),
            "kak60_sha256": sha256_of(os.path.join(DIR60, "kak60.py")),
            "kak64_sha256": sha256_of(os.path.abspath(__file__))}


# ---------------------------------------------------------------- the additions

def outside_points(slices, ts, n):
    return [(t, x) for t in ts for x in range(n) if not (slices[t] >> x) & 1]


def uncovered(slices, classes):
    return [cls for cls in classes if not any((L & S) == L for S in slices for L in cls)]


def plus_one(slices, ts, classes, n):
    """Every point (t, x), t in ts, x outside slice t, whose addition gives a full line in
    every horizontal direction."""
    out = set()
    for t in ts:
        xs = K60.plus_one_points(slices, t, classes)
        if xs is None:
            xs = [x for x in range(n) if not (slices[t] >> x) & 1]
        for x in xs:
            out.add((t, x))
    return out


def plus_two(slices, ts, classes, n):
    """Every pair {(t, x), (t', x')} of distinct points outside the set, t, t' in ts, whose
    addition gives a full line in every horizontal direction (frozensets)."""
    unc = uncovered(slices, classes)
    if not unc:
        return {frozenset(p) for p in itertools.combinations(outside_points(slices, ts, n), 2)}
    out = set()
    for t in ts:
        St = slices[t]
        for L in unc[0]:
            miss = L & ~St
            c = nbits(miss)
            if c == 1:
                x1 = miss.bit_length() - 1
                sl2 = list(slices)
                sl2[t] = St | miss
                for p2 in plus_one(sl2, ts, classes, n):
                    out.add(frozenset(((t, x1), p2)))
            elif c == 2:
                sl2 = list(slices)
                sl2[t] = St | miss
                if K.horizontal_ok(sl2, classes):
                    x1, x2 = I.members(miss)
                    out.add(frozenset(((t, x1), (t, x2))))
    return out


# ---------------------------------------------------------------- one unit

COUNTS = ("b_sets", "canonical", "leaves", "k0", "k1", "k2", "out_of_range", "hits_total",
          "hits_allowed", "hits_literal_fail", "literal_mismatch", "literal_not_almost",
          "plus_one_checked", "plus_one_mismatch", "plus_two_checked", "plus_two_mismatch")


def _new_rec(A):
    rec = {k: 0 for k in COUNTS}
    rec.update({"rep": list(A), "by_total": {}, "hits_by_kind": {"A": 0, "B": 0, "C": 0},
                "hits": [], "out_of_range_examples": []})
    return rec


def _hit(rec, geo, A, B, S, sizes, adds, k, thr, b, T, keep, collect):
    prof = list(sizes)
    for t, _ in adds:
        prof[t] += 1
    pts = set(K.points_of(geo, A, B, S))
    pts |= {(t,) + tuple(geo.pts[x]) for t, x in adds}
    pts = sorted(pts)
    sq = sum(s * s for s in prof)
    allowed = sq >= thr and min(prof[2:]) >= b
    lit = K.is_kakeya(geo.q, geo.m + 1, pts) and len(pts) == T
    kind = "ABC"[k]
    rec["hits_total"] += 1
    rec["hits_by_kind"][kind] += 1
    if allowed:
        rec["hits_allowed"] += 1
    if not lit:
        rec["hits_literal_fail"] += 1
    if collect is not None:
        collect.append((allowed, pts))
    if len(rec["hits"]) < keep:
        rec["hits"].append({"kind": kind, "size": len(pts), "profile": prof, "square_sum": sq,
                            "allowed": allowed, "literal_kakeya": lit,
                            "added": [[t] + list(geo.pts[x]) for t, x in adds],
                            "points": [list(p) for p in pts]})


def run_unit64(geo, classes, A, a, b, T, thr, deadline, literal=False, keep=50, collect=None):
    """First slice A (sorted tuple of point indices), second slices of b points: every leaf of
    at most T points and every way to finish it to a T-point Kakeya set (cases A, B, C)."""
    q, m, n = geo.q, geo.m, geo.n
    dim = m + 1
    ts = list(range(2, q))
    rec = _new_rec(A)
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
            slices = [Amask, B] + list(S)
            sizes = [nbits(x) for x in slices]
            tot = sum(sizes)
            k = T - tot
            rec["leaves"] += 1
            key = str(tot)
            rec["by_total"][key] = rec["by_total"].get(key, 0) + 1
            pts0 = None
            if literal:
                pts0 = K.points_of(geo, A, B, S)
                if not I.is_almost_kakeya(q, m, pts0):
                    rec["literal_not_almost"] += 1
                if K.is_kakeya(q, dim, pts0) != K.horizontal_ok(slices, classes):
                    rec["literal_mismatch"] += 1
            if k < 0 or k > 2:
                rec["out_of_range"] += 1
                if len(rec["out_of_range_examples"]) < 3:
                    p = K.points_of(geo, A, B, S)
                    rec["out_of_range_examples"].append(
                        {"size": len(p), "almost_ok": I.is_almost_kakeya(q, m, p),
                         "points": [list(x) for x in p]})
                continue
            rec["k%d" % k] += 1
            if k == 0:
                adds_list = [()] if K.horizontal_ok(slices, classes) else []
            elif k == 1:
                P1 = plus_one(slices, ts, classes, n)
                if literal:
                    rec["plus_one_checked"] += 1
                    brute = {p for p in outside_points(slices, ts, n)
                             if K.is_kakeya(q, dim, pts0 + [(p[0],) + tuple(geo.pts[p[1]])])}
                    if brute != P1:
                        rec["plus_one_mismatch"] += 1
                adds_list = [(p,) for p in sorted(P1)]
            else:
                P2 = plus_two(slices, ts, classes, n)
                if literal:
                    rec["plus_two_checked"] += 1
                    brute = set()
                    for p1, p2 in itertools.combinations(outside_points(slices, ts, n), 2):
                        extra = [(p1[0],) + tuple(geo.pts[p1[1]]), (p2[0],) + tuple(geo.pts[p2[1]])]
                        if K.is_kakeya(q, dim, pts0 + extra):
                            brute.add(frozenset((p1, p2)))
                    if brute != P2:
                        rec["plus_two_mismatch"] += 1
                adds_list = [tuple(sorted(p)) for p in sorted(P2, key=sorted)]
            for adds in adds_list:
                _hit(rec, geo, A, B, S, sizes, adds, k, thr, b, T, keep, collect)
    return rec


# ---------------------------------------------------------------- controls

def brute_kakeya_masks(q, dim, T):
    """Every T-subset of F_q^dim with a full line in every direction (as bit masks over the
    points in itertools.product order), by brute force over the complements."""
    g = I.Geometry(q, dim)
    classes = K.planar_line_classes(g)
    N = g.n
    full = (1 << N) - 1
    bit = [1 << i for i in range(N)]
    out = set()
    for C in itertools.combinations(range(N), N - T):
        cm = 0
        for i in C:
            cm |= bit[i]
        ok = True
        for cls in classes:
            for L in cls:
                if not L & cm:
                    break
            else:
                ok = False
                break
        if ok:
            out.add(full & ~cm)
    return out


def closure_masks(masks, q, dim):
    """Union of the orbits of the given point-set masks under AGL(dim, q)."""
    g = I.Geometry(q, dim)
    group = g.affine_group()
    out = set()
    for Mk in masks:
        if Mk in out:
            continue
        els = I.members(Mk)
        for perm in group:
            img = 0
            for x in els:
                img |= 1 << perm[x]
            out.add(img)
    return out


def run_small64(q, m, T, seconds, literal=True, collect=False):
    """Every kept cell of the (small) case q, m, T, serially, every leaf literal."""
    dl = I.Deadline(time.time() + seconds)
    geo = I.Geometry(q, m)
    group = geo.affine_group()
    classes = K.planar_line_classes(geo)
    thr = K.threshold(q, m + 1, T)
    out = {"q": q, "m": m, "T": T, "thr": thr, "complete": False, "cells": [],
           "cells_kept": [list(c) for c in K.cells58(q, m, T, thr)],
           "hits_by_kind": {"A": 0, "B": 0, "C": 0}}
    for k in COUNTS:
        out[k] = 0
    hits = [] if collect else None
    reps = {}
    t0 = time.time()
    try:
        for a, b in K.cells58(q, m, T, thr):
            if a not in reps:
                reps[a] = I.orbit_reps(geo, a, group, dl)
            for A in reps[a]:
                r = run_unit64(geo, classes, A, a, b, T, thr, dl, literal=literal, keep=0,
                               collect=hits)
                for k in COUNTS:
                    out[k] += r[k]
                for kd, v in r["hits_by_kind"].items():
                    out["hits_by_kind"][kd] += v
            out["cells"].append([a, b])
        out["complete"] = True
    except OutOfTime:
        pass
    out["seconds"] = round(time.time() - t0, 2)
    return out, hits


CONTROL_PLAN = (
    # name, q, m, T, expect: "brute" (closure must equal brute force), "none", "some"
    ("F3_2_T6", 3, 1, 6, "none"),
    ("F3_2_T7", 3, 1, 7, "brute"),
    ("F3_2_T8", 3, 1, 8, "brute"),
    ("F5_2_T16", 5, 1, 16, "none"),
    ("F5_2_T17", 5, 1, 17, "brute"),
    ("F3_3_T12", 3, 2, 12, "none"),
    ("F3_3_T13", 3, 2, 13, "some"),
)


def run_control(name, seconds):
    """One control case; returns its record with an "ok" flag."""
    spec = [c for c in CONTROL_PLAN if c[0] == name][0]
    _, q, m, T, expect = spec
    t0 = time.time()
    r, hits = run_small64(q, m, T, seconds, literal=True, collect=(expect == "brute"))
    ok = (r["complete"] and r["literal_mismatch"] == 0 and r["literal_not_almost"] == 0
          and r["plus_one_mismatch"] == 0 and r["plus_two_mismatch"] == 0
          and r["hits_literal_fail"] == 0 and r["out_of_range"] == 0)
    if expect == "none":
        ok = ok and r["hits_total"] == 0
    elif expect == "some":
        ok = ok and r["hits_allowed"] > 0
    elif r["complete"]:
        full = I.Geometry(q, m + 1)
        to_mask = lambda pts: sum(1 << full.index[tuple(p)] for p in pts)  # noqa: E731
        allowed = {to_mask(p) for al, p in hits if al}
        every = {to_mask(p) for _, p in hits}
        t1 = time.time()
        brute = brute_kakeya_masks(q, m + 1, T)
        r["brute_seconds"] = round(time.time() - t1, 2)
        clo = closure_masks(allowed, q, m + 1)
        r["brute_sets"] = len(brute)
        r["hit_sets_distinct"] = len(every)
        r["allowed_sets_distinct"] = len(allowed)
        r["closure_of_allowed"] = len(clo)
        r["closure_equals_brute"] = clo == brute
        r["hits_inside_brute"] = every <= brute
        ok = ok and len(brute) > 0 and clo == brute and every <= brute
    r["expect"] = expect
    r["ok"] = bool(ok)
    r["seconds_total"] = round(time.time() - t0, 2)
    return r


def controls_summary(results):
    """results: {name: record}.  Adds the fixed facts and the overall flag."""
    out = dict(results)
    out["thr"] = {"q5_T46": K.threshold(5, 3, 46), "q5_T47": K.threshold(5, 3, 47)}
    out["cells_q5_T47"] = [list(c) for c in K.cells58(5, 2, 47, K.threshold(5, 3, 47))]
    full = [list(p) for p in itertools.product(range(5), repeat=3)]
    out["literal_F5_3_all"] = K.is_kakeya(5, 3, full)
    out["literal_F5_3_minus_plane"] = K.is_kakeya(5, 3, [p for p in full if p[0] != 0])
    ok = (out["thr"] == {"q5_T46": 447, "q5_T47": 466}
          and out["cells_q5_T47"] == [list(c) for c in CELLS47]
          and out["literal_F5_3_all"] is True and out["literal_F5_3_minus_plane"] is False)
    for name, _, _, _, _ in CONTROL_PLAN:
        r = results.get(name)
        ok = ok and isinstance(r, dict) and bool(r.get("ok"))
    two = sum((results.get(n) or {}).get("plus_two_checked", 0) for n, _, _, _, _ in CONTROL_PLAN)
    out["plus_two_checked_all"] = two
    ok = ok and two > 0
    out["ok"] = bool(ok)
    return out


# ---------------------------------------------------------------- workers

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


def _write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1)
    os.replace(tmp, path)


def unit_path(out_dir, a, b, i):
    return os.path.join(out_dir, "units", "%d-%d-%d.json" % (a, b, i))


def _work(task):
    """("control", name, deadline) or ("unit", q, m, T, thr, a, b, i, A, deadline, out_dir)."""
    if task[0] == "control":
        _, name, deadline = task
        t0 = time.time()
        try:
            r = run_control(name, max(1.0, deadline - time.time()))
            return {"kind": "control", "name": name, "status": "done", "result": r}
        except Exception:
            return {"kind": "control", "name": name, "status": "error",
                    "error": traceback.format_exc()[-2000:],
                    "seconds": round(time.time() - t0, 2)}
    _, q, m, T, thr, a, b, i, A, deadline, out_dir = task
    rec = {"kind": "unit", "a": a, "b": b, "rep_index": i}
    if time.time() >= deadline - 1.0:
        rec["status"] = "not_started"
        return rec
    t0 = time.time()
    dl = I.Deadline(deadline)
    try:
        geo, classes = _geo(q, m)
        r = run_unit64(geo, classes, tuple(A), a, b, T, thr, dl)
        rec.update(r)
        rec["status"] = "done"
    except OutOfTime:
        rec["status"] = "partial"
    except Exception:
        rec["status"] = "error"
        rec["error"] = traceback.format_exc()[-2000:]
    rec["seconds"] = round(time.time() - t0, 2)
    rec["steps"] = dl.steps
    rec["pid"] = os.getpid()
    if out_dir and rec["status"] == "done":
        rec["T"], rec["thr"], rec["made_with"] = T, thr, MADE
        rec["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        try:
            _write_json(unit_path(out_dir, a, b, i), rec)
        except Exception:
            rec["write_error"] = traceback.format_exc()[-500:]
    return rec


def run_parallel(tasks, workers, hard_stop, on_result=None):
    info = {"workers": workers}
    results = []
    pool = None
    try:
        ctx = mp.get_context("spawn") if os.name == "nt" else mp.get_context()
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
            r = _work(t)
            results.append(r)
            if on_result:
                on_result(r)
        return results, "serial", info
    try:
        it = pool.imap_unordered(_work, tasks, chunksize=1)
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
    return results, "parallel", info


UNIT_SUMS = COUNTS


def summarize_units(units, cells, reps_count):
    """units: finished unit records.  cells: [(a, b)].  reps_count: {a: number of orbits}."""
    by_cell = {}
    for a, b in cells:
        mine = [u for u in units if (u["a"], u["b"]) == (a, b)]
        done = sorted({u["rep_index"] for u in mine})
        c = {"a": a, "b": b, "reps_total": reps_count[a], "reps_done": len(done),
             "complete": done == list(range(reps_count[a])),
             "seconds": round(sum(u.get("seconds", 0) for u in mine), 2)}
        for k in UNIT_SUMS:
            c[k] = sum(u.get(k, 0) for u in mine)
        bt = {}
        for u in mine:
            for kk, v in u.get("by_total", {}).items():
                bt[kk] = bt.get(kk, 0) + v
        c["by_total"] = dict(sorted(bt.items()))
        by_cell["%d,%d" % (a, b)] = c
    tot = {k: sum(c[k] for c in by_cell.values()) for k in UNIT_SUMS}
    tot["seconds"] = round(sum(c["seconds"] for c in by_cell.values()), 2)
    tot["cells_complete"] = sum(1 for c in by_cell.values() if c["complete"])
    tot["units_done"] = sum(c["reps_done"] for c in by_cell.values())
    tot["units_total"] = sum(c["reps_total"] for c in by_cell.values())
    hits = [dict(h, a=u["a"], b=u["b"], rep_index=u["rep_index"])
            for u in units for h in u.get("hits", [])]
    return by_cell, tot, hits


def statement_for(T, controls_ok, by_cell, tot, all_cells):
    complete = all_cells and all(c["complete"] for c in by_cell.values())
    clean = (tot["hits_literal_fail"] == 0 and tot["out_of_range"] == 0)
    if tot["hits_total"] > 0 and tot["hits_literal_fail"] < tot["hits_total"]:
        return ("FOUND: a Kakeya set in F_5^3 with %d points (literal check passed); "
                "re-check by hand before any claim" % T)
    if complete and controls_ok and clean and tot["hits_allowed"] == 0:
        return ("no Kakeya set in F_5^3 with %d points in any of the %d cells (route 1, kak64); "
                "with K(5,3) >= %d this gives K(5,3) >= %d" % (T, len(by_cell), T, T + 1))
    return "not established by this run"


# ---------------------------------------------------------------- gate batch

def gate_run(label, plan, T=T47, unit_seconds=470.0, stop_seconds=500.0, control_seconds=420.0,
             workers=None, controls=True):
    """A timed batch on the publish gate.  plan: [(a, b, index list or None)].  Never raises."""
    t_start = time.time()
    rep = {"label": label, "runner": "k64/kak64", "made_with": MADE, "q": Q, "m": M, "T": T,
           "errors": {}, "plan": [[a, b, r] for a, b, r in plan]}
    try:
        rep.update(module_hashes())
        thr = K.threshold(Q, M + 1, T)
        rep["thr"] = thr
        geo = I.Geometry(Q, M)
        group = geo.affine_group()
        deadline = t_start + unit_seconds
        reps = {}
        t0 = time.time()
        for a in sorted({p[0] for p in plan}):
            reps[a] = I.orbit_reps(geo, a, group, I.Deadline(deadline))
        rep["orbit_reps"] = {str(a): len(R) for a, R in reps.items()}
        rep["orbit_seconds"] = round(time.time() - t0, 2)
        tasks = []
        if controls:
            tasks += [("control", c[0], t_start + control_seconds) for c in CONTROL_PLAN]
        for a, b, idx in plan:
            R = reps[a]
            ids = range(len(R)) if idx is None else [i for i in idx if 0 <= i < len(R)]
            for i in ids:
                tasks.append(("unit", Q, M, T, thr, a, b, i, list(R[i]), deadline, None))
        w = workers or max(1, min(6, (os.cpu_count() or 2) - 2))
        results, mode, info = run_parallel(tasks, w, t_start + stop_seconds)
        rep["mode"], rep["pool"] = mode, info
        if controls:
            ctl = {r["name"]: r for r in results if r.get("kind") == "control"}
            rep["control_errors"] = {n: r["error"] for n, r in ctl.items() if r["status"] != "done"}
            cs = controls_summary({n: r["result"] for n, r in ctl.items() if r["status"] == "done"})
            rep["controls"], rep["controls_ok"] = cs, cs["ok"] and not rep["control_errors"]
        units = [r for r in results if r.get("kind") == "unit"]
        order = lambda u: (u["a"], u["b"], u["rep_index"])  # noqa: E731
        rep["units"] = sorted([u for u in units if u["status"] == "done"], key=order)
        rep["partial"] = sorted([[u["a"], u["b"], u["rep_index"], u.get("seconds")]
                                 for u in units if u["status"] == "partial"])
        rep["unit_errors"] = [u for u in units if u["status"] == "error"]
        seen = {(u["a"], u["b"], u["rep_index"]) for u in units if u["status"] != "not_started"}
        rep["not_run"] = sorted([[t[5], t[6], t[7]] for t in tasks
                                 if t[0] == "unit" and (t[5], t[6], t[7]) not in seen])
        cells = [(a, b) for a, b, _ in plan]
        by_cell, tot, hits = summarize_units(rep["units"], cells, {a: len(R) for a, R in reps.items()})
        rep["cells"], rep["totals"], rep["hits"] = by_cell, tot, hits
        rep["timing"] = [[u["a"], u["b"], u["rep_index"], u["seconds"], u["steps"],
                          u["canonical"], u["leaves"]] for u in rep["units"]]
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


def write_summary(out_dir, T, cells, reps_count, controls_ok, extra=None):
    units = []
    for a, b in cells:
        for i in range(reps_count[a]):
            u = _load(unit_path(out_dir, a, b, i))
            if u and u.get("status") == "done":
                units.append(u)
    by_cell, tot, hits = summarize_units(units, cells, reps_count)
    all_cells = sorted(cells) == sorted(CELLS47)
    s = {"made_with": MADE, "runner": "k64/kak64", "q": Q, "m": M, "T": T,
         "thr": K.threshold(Q, M + 1, T), "controls_ok": controls_ok,
         "all_cells_listed": all_cells, "totals": tot, "cells": by_cell, "hits": hits[:200],
         "statement": statement_for(T, controls_ok, by_cell, tot, all_cells),
         "written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        s.update(module_hashes())
    except Exception:
        s["hash_error"] = traceback.format_exc()[-500:]
    if extra:
        s.update(extra)
    _write_json(os.path.join(out_dir, "summary.json"), s)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description="k64: is there a 47-point Kakeya set in F_5^3?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=96.0)
    ap.add_argument("--cells", default="", help='e.g. "8,8;5,10" (default: all 20)')
    ap.add_argument("--reverse", action="store_true", help="largest cells first")
    ap.add_argument("--control-seconds", type=float, default=3600.0)
    ap.add_argument("--summary-only", action="store_true")
    a = ap.parse_args(argv)
    out = os.path.abspath(a.out)
    os.makedirs(os.path.join(out, "units"), exist_ok=True)
    fh = open(os.path.join(out, "run.log"), "a")
    t_end = time.time() + a.hours * 3600.0
    T = T47
    thr = K.threshold(Q, M + 1, T)
    cells = list(CELLS47)
    if a.cells:
        want = [tuple(int(v) for v in c.split(",")) for c in a.cells.split(";") if c.strip()]
        cells = [c for c in cells if c in want]
    _log(fh, "k64 start T=%d thr=%d cells=%d workers=%d hours=%.1f python=%s %s" % (
        T, thr, len(cells), a.workers, a.hours, sys.implementation.name,
        sys.version.split()[0]))
    reps_count = dict(ORBITS)
    if a.summary_only:
        c = _load(os.path.join(out, "controls.json")) or {}
        s = write_summary(out, T, cells, reps_count, bool(c.get("ok")))
        _log(fh, "summary: %s" % s["statement"])
        return 0
    # controls (once)
    c = _load(os.path.join(out, "controls.json"))
    if not (c and c.get("ok")):
        _log(fh, "controls: running %d cases" % len(CONTROL_PLAN))
        dl = time.time() + a.control_seconds
        res, _, info = run_parallel([("control", n[0], dl) for n in CONTROL_PLAN],
                                    max(1, min(a.workers, len(CONTROL_PLAN))), dl + 60)
        got = {r["name"]: r["result"] for r in res if r.get("status") == "done"}
        errs = {r["name"]: r.get("error") for r in res if r.get("status") != "done"}
        c = controls_summary(got)
        c["errors"] = errs
        c["ok"] = bool(c["ok"] and not errs)
        c["pool"] = info
        _write_json(os.path.join(out, "controls.json"), c)
        for n, _, _, _, _ in CONTROL_PLAN:
            r = got.get(n) or {}
            _log(fh, "control %s ok=%s hits=%s allowed=%s brute=%s closure_eq=%s s=%s" % (
                n, r.get("ok"), r.get("hits_total"), r.get("hits_allowed"),
                r.get("brute_sets"), r.get("closure_equals_brute"), r.get("seconds_total")))
        if not c["ok"]:
            _log(fh, "CONTROLS FAILED; stopping. errors=%s" % json.dumps(errs)[:1500])
            write_summary(out, T, cells, reps_count, False)
            return 3
    _log(fh, "controls ok")
    geo = I.Geometry(Q, M)
    group = geo.affine_group()
    reps = {}
    for aa in sorted({c0[0] for c0 in cells}):
        reps[aa] = I.orbit_reps(geo, aa, group, None)
        if len(reps[aa]) != ORBITS[aa]:
            _log(fh, "ORBIT COUNT MISMATCH a=%d: %d != %d" % (aa, len(reps[aa]), ORBITS[aa]))
            return 5
    order = list(reversed(cells)) if a.reverse else cells
    tasks = []
    for aa, bb in order:
        for i in range(ORBITS[aa]):
            if os.path.exists(unit_path(out, aa, bb, i)):
                continue
            tasks.append(("unit", Q, M, T, thr, aa, bb, i, list(reps[aa][i]), t_end, out))
    _log(fh, "units to run: %d (of %d)" % (len(tasks), sum(ORBITS[x] for x, _ in cells)))
    state = {"n": 0}

    def on_result(r):
        state["n"] += 1
        _log(fh, "unit %d,%d #%d %s %.0fs canonical=%s leaves=%s k=%s/%s/%s hits=%s allowed=%s" % (
            r["a"], r["b"], r["rep_index"], r["status"], r.get("seconds", 0), r.get("canonical"),
            r.get("leaves"), r.get("k0"), r.get("k1"), r.get("k2"), r.get("hits_total"),
            r.get("hits_allowed")))
        if r["status"] == "error":
            _log(fh, "ERROR %s" % (r.get("error") or "")[-800:])
        if state["n"] % 10 == 0:
            write_summary(out, T, cells, reps_count, True)

    if tasks:
        run_parallel(tasks, a.workers, t_end + 30, on_result=on_result)
    s = write_summary(out, T, cells, reps_count, True)
    tot = s["totals"]
    _log(fh, "units done %d/%d, cells complete %d/%d, hits %d (allowed %d): %s" % (
        tot["units_done"], tot["units_total"], tot["cells_complete"], len(cells),
        tot["hits_total"], tot["hits_allowed"], s["statement"]))
    if tot["units_done"] < tot["units_total"]:
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
