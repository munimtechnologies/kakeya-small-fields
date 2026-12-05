# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k67: is there a Kakeya set in F_5^3 with only 48 points?  (route 1 at T = 48)

Known (this repository, computer-assisted, not human-checked): every almost Kakeya set in
F_5^3 has at least 45 points (k50-k53); every Kakeya set has at least 47 (k58-k62); the k64 and
k65 searches (two routes) found no 47-point Kakeya set.  The best construction has 53 points
(AlphaEvolve, arXiv:2511.02864).

Why T = 48 alone is enough for K(5,3) >= 49: adding points to a Kakeya set keeps it Kakeya, so a
Kakeya set with at most 48 points would give one with exactly 48.  If this search finds none,
K(5,3) >= 49 (given the almost Kakeya minimum 45, which step (3) uses).  If it finds one, that
48-point set beats the best known 53 and K(5,3) <= 48.

The reduction is k64's (see the docstring of k64/kak64.py), run at T = 48:
(1) double count: some family of parallel planes has slice square sum >= thr = 485
    (31 * 48 + 6 * 48 * 47 = 15024, 15024 / 31 = 484.6);
(2) frame: the two smallest slices are t = 0, 1 (sizes a <= b, every other slice >= b);
    kak58.cells58 keeps 22 cells, the 20 of T = 47 plus (4,11) and (7,9) (495 first-slice orbits);
(3) U = A + B + one line of K per non-horizontal direction; |U| >= 45, so K = U plus
    k = 48 - |U| <= 3 points in slices 2..4.  kak58.leaves (unchanged) lists every such U;
(4) k = 0, 1, 2: k64's cases A, B, C (unchanged code).  k = 3 (case D, new here):
    plus_three.  If U already has a full line in every horizontal direction, every triple of
    outside points works.  Otherwise take the FIRST uncovered horizontal direction class.  K has
    a full line L of that class; L is not in slice 0 or 1 (those slices are U's and the class is
    uncovered in U), so L lies in a slice t >= 2, and the c = |L minus U_t| missing points
    (1 <= c <= 3) all belong to the added triple P.  Add them; the other 3 - c points of P are
    then a plus_two pair (c = 1), a plus_one point (c = 2) or nothing (c = 3, test
    horizontal_ok).  Running over every t and every line L of the class lists every P.
Every Kakeya set found is re-checked literally with coordinates.  A hit is "allowed" when its
profile in this frame has square sum >= thr and every slice t >= 2 has >= b points.

Controls (every leaf checked literally; plus_one, plus_two and plus_three compared with literal
brute force on every leaf): k64's seven controls, plus F_3^2 at 9 and F_5^2 at 18 (both 3 above
the almost Kakeya minimum, so case D is needed; the closure of the hits must equal a brute force
over all subsets) and F_3^3 at 15 (must find allowed hits).

Run: python kak67.py --out DIR [--workers 4] [--hours 11] [--cells "8,8;7,9"] [--reverse]
Each finished unit is written to DIR/units/a-b-i.json at once (resumable); DIR/summary.json,
DIR/controls.json, DIR/progress.log and DIR/done.txt hold the results.
Imports k64/kak64.py (and through it k52, k58, k60), all unchanged."""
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
DIR64 = os.path.join(ROOT, "k64")
for _p in (HERE, DIR64):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kak64 as G  # noqa: E402

I, K, K60 = G.I, G.K, G.K60
nbits = I.nbits
OutOfTime = I.OutOfTime
MADE = G.MADE
Q, M, T48 = 5, 2, 48
KMAX = 3
ORBITS = dict(G.ORBITS)
HAND48 = [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11), (5, 5), (5, 6),
          (5, 7), (5, 8), (5, 9), (5, 10), (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8),
          (7, 9), (8, 8)]


def module_hashes():
    h = G.module_hashes()
    with open(os.path.abspath(__file__), "rb") as fh:
        h["kak67_sha256"] = hashlib.sha256(fh.read()).hexdigest()
    return h


# ---------------------------------------------------------------- case D (new)

def plus_three(slices, ts, classes, n):
    """Every set of three distinct points outside the set, in slices ts, whose addition gives a
    full line in every horizontal direction (frozensets of (t, x))."""
    unc = G.uncovered(slices, classes)
    if not unc:
        return {frozenset(p) for p in itertools.combinations(G.outside_points(slices, ts, n), 3)}
    out = set()
    for t in ts:
        St = slices[t]
        for L in unc[0]:
            miss = L & ~St
            c = nbits(miss)
            if c < 1 or c > 3:
                continue
            first = tuple((t, x) for x in I.members(miss))
            sl2 = list(slices)
            sl2[t] = St | miss
            if c == 1:
                for pair in G.plus_two(sl2, ts, classes, n):
                    out.add(frozenset(first) | pair)
            elif c == 2:
                for p in G.plus_one(sl2, ts, classes, n):
                    out.add(frozenset(first + (p,)))
            elif K.horizontal_ok(sl2, classes):
                out.add(frozenset(first))
    return out


def brute_extra(slices, ts, classes, n, k):
    """Plain brute force: every k-set of outside points (slices ts) that makes horizontal_ok."""
    out = set()
    for P in itertools.combinations(G.outside_points(slices, ts, n), k):
        sl = list(slices)
        for t, x in P:
            sl[t] |= 1 << x
        if K.horizontal_ok(sl, classes):
            out.add(frozenset(P))
    return out


# ---------------------------------------------------------------- one unit

COUNTS = tuple(G.COUNTS) + ("k3", "plus_three_checked", "plus_three_mismatch")


def _new_rec(A):
    rec = {k: 0 for k in COUNTS}
    rec.update({"rep": list(A), "by_total": {}, "hits_by_kind": {"A": 0, "B": 0, "C": 0, "D": 0},
                "hits": [], "out_of_range_examples": []})
    return rec


def _pt(geo, p):
    return (p[0],) + tuple(geo.pts[p[1]])


def _hit(rec, geo, A, B, S, sizes, adds, k, thr, b, T, keep, collect):
    prof = list(sizes)
    for t, _ in adds:
        prof[t] += 1
    pts = set(K.points_of(geo, A, B, S))
    pts |= {_pt(geo, p) for p in adds}
    pts = sorted(pts)
    sq = sum(s * s for s in prof)
    allowed = sq >= thr and min(prof[2:]) >= b
    lit = K.is_kakeya(geo.q, geo.m + 1, pts) and len(pts) == T
    kind = "ABCD"[k]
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


def run_unit67(geo, classes, A, a, b, T, thr, deadline, literal=False, keep=50, collect=None):
    """First slice A, second slices of b points: every leaf of at most T points and every way to
    finish it to a T-point Kakeya set (cases A, B, C, D)."""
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
                pts0 = list(K.points_of(geo, A, B, S))
                if not I.is_almost_kakeya(q, m, pts0):
                    rec["literal_not_almost"] += 1
                if K.is_kakeya(q, dim, pts0) != K.horizontal_ok(slices, classes):
                    rec["literal_mismatch"] += 1
            if k < 0 or k > KMAX:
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
                P1 = G.plus_one(slices, ts, classes, n)
                if literal:
                    rec["plus_one_checked"] += 1
                    brute = {p for p in G.outside_points(slices, ts, n)
                             if K.is_kakeya(q, dim, pts0 + [_pt(geo, p)])}
                    if brute != P1:
                        rec["plus_one_mismatch"] += 1
                adds_list = [(p,) for p in sorted(P1)]
            elif k == 2:
                P2 = G.plus_two(slices, ts, classes, n)
                if literal:
                    rec["plus_two_checked"] += 1
                    brute = set()
                    for P in itertools.combinations(G.outside_points(slices, ts, n), 2):
                        if K.is_kakeya(q, dim, pts0 + [_pt(geo, p) for p in P]):
                            brute.add(frozenset(P))
                    if brute != P2:
                        rec["plus_two_mismatch"] += 1
                adds_list = [tuple(sorted(p)) for p in sorted(P2, key=sorted)]
            else:
                P3 = plus_three(slices, ts, classes, n)
                if literal:
                    rec["plus_three_checked"] += 1
                    brute = set()
                    for P in itertools.combinations(G.outside_points(slices, ts, n), 3):
                        if K.is_kakeya(q, dim, pts0 + [_pt(geo, p) for p in P]):
                            brute.add(frozenset(P))
                    if brute != P3:
                        rec["plus_three_mismatch"] += 1
                adds_list = [tuple(sorted(p)) for p in sorted(P3, key=sorted)]
            for adds in adds_list:
                _hit(rec, geo, A, B, S, sizes, adds, k, thr, b, T, keep, collect)
    return rec


# ---------------------------------------------------------------- controls

CONTROL_PLAN = tuple(G.CONTROL_PLAN) + (
    ("F3_2_T9", 3, 1, 9, "brute"),
    ("F5_2_T18", 5, 1, 18, "brute"),
    ("F3_3_T15", 3, 2, 15, "some"),
)
MISMATCH_KEYS = ("literal_mismatch", "literal_not_almost", "plus_one_mismatch",
                 "plus_two_mismatch", "plus_three_mismatch", "hits_literal_fail", "out_of_range")


def run_small67(q, m, T, seconds, literal=True, collect=False):
    """Every kept cell of a small case, serially, every leaf literal."""
    dl = I.Deadline(time.time() + seconds)
    geo = I.Geometry(q, m)
    group = geo.affine_group()
    classes = K.planar_line_classes(geo)
    thr = K.threshold(q, m + 1, T)
    out = {"q": q, "m": m, "T": T, "thr": thr, "complete": False, "cells": [],
           "cells_kept": [list(c) for c in K.cells58(q, m, T, thr)],
           "hits_by_kind": {"A": 0, "B": 0, "C": 0, "D": 0}, "by_total": {}}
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
                r = run_unit67(geo, classes, A, a, b, T, thr, dl, literal=literal, keep=0,
                               collect=hits)
                for k in COUNTS:
                    out[k] += r[k]
                for kd, v in r["hits_by_kind"].items():
                    out["hits_by_kind"][kd] += v
                for kk, v in r["by_total"].items():
                    out["by_total"][kk] = out["by_total"].get(kk, 0) + v
            out["cells"].append([a, b])
        out["complete"] = True
    except OutOfTime:
        pass
    out["seconds"] = round(time.time() - t0, 2)
    return out, hits


def run_control(name, seconds):
    spec = [c for c in CONTROL_PLAN if c[0] == name][0]
    _, q, m, T, expect = spec
    t0 = time.time()
    r, hits = run_small67(q, m, T, seconds, literal=True, collect=(expect == "brute"))
    ok = r["complete"] and all(r[k] == 0 for k in MISMATCH_KEYS)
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
        brute = G.brute_kakeya_masks(q, m + 1, T)
        r["brute_seconds"] = round(time.time() - t1, 2)
        clo = G.closure_masks(allowed, q, m + 1)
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
    out = dict(results)
    out["thr"] = {"q5_T47": K.threshold(5, 3, 47), "q5_T48": K.threshold(5, 3, 48)}
    out["cells_q5_T48"] = [list(c) for c in K.cells58(5, 2, 48, K.threshold(5, 3, 48))]
    full = [list(p) for p in itertools.product(range(5), repeat=3)]
    out["literal_F5_3_all"] = K.is_kakeya(5, 3, full)
    out["literal_F5_3_minus_plane"] = K.is_kakeya(5, 3, [p for p in full if p[0] != 0])
    ok = (out["thr"] == {"q5_T47": 466, "q5_T48": 485}
          and out["cells_q5_T48"] == [list(c) for c in HAND48]
          and out["literal_F5_3_all"] is True and out["literal_F5_3_minus_plane"] is False)
    for name, _, _, _, _ in CONTROL_PLAN:
        r = results.get(name)
        ok = ok and isinstance(r, dict) and bool(r.get("ok"))
    vals = [r for r in results.values() if isinstance(r, dict)]
    out["plus_two_checked_all"] = sum(r.get("plus_two_checked", 0) for r in vals)
    out["plus_three_checked_all"] = sum(r.get("plus_three_checked", 0) for r in vals)
    out["case_D_hits_all"] = sum(r.get("hits_by_kind", {}).get("D", 0) for r in vals)
    ok = ok and out["plus_two_checked_all"] > 0 and out["plus_three_checked_all"] > 0
    ok = ok and out["case_D_hits_all"] > 0
    out["ok"] = bool(ok)
    return out


# ---------------------------------------------------------------- workers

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
                    "error": traceback.format_exc()[-2000:], "seconds": round(time.time() - t0, 2)}
    _, q, m, T, thr, a, b, i, A, deadline, out_dir = task
    rec = {"kind": "unit", "a": a, "b": b, "rep_index": i}
    if time.time() >= deadline - 1.0:
        rec["status"] = "not_started"
        return rec
    t0 = time.time()
    dl = I.Deadline(deadline)
    try:
        geo, classes = G._geo(q, m)
        rec.update(run_unit67(geo, classes, tuple(A), a, b, T, thr, dl))
        rec["status"] = "done"
    except OutOfTime:
        rec["status"] = "partial"
    except Exception:
        rec["status"] = "error"
        rec["error"] = traceback.format_exc()[-2000:]
    rec["seconds"] = round(time.time() - t0, 2)
    rec["steps"] = dl.steps
    if out_dir and rec["status"] == "done":
        rec["T"], rec["thr"], rec["made_with"] = T, thr, MADE
        rec["runner"] = "k67/kak67"
        rec["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        try:
            G._write_json(unit_path(out_dir, a, b, i), rec)
        except Exception:
            rec["write_error"] = traceback.format_exc()[-500:]
    return rec


def unit_path(out_dir, a, b, i):
    return os.path.join(out_dir, "units", "%d-%d-%d.json" % (a, b, i))


def run_parallel(tasks, workers, hard_stop, on_result=None):
    info = {"workers": workers}
    results = []
    pool = None
    try:
        ctx = mp.get_context("spawn") if os.name == "nt" else mp.get_context()
        pool = ctx.Pool(workers, initializer=G._lower_priority)
        t0 = time.time()
        pool.apply_async(G._ping, (1,)).get(timeout=90)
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
            r = _work(t)
            results.append(r)
            if on_result:
                on_result(r)
        return results, info
    info["mode"] = "parallel"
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
    return results, info


def summarize(units, cells, reps_count):
    by_cell = {}
    for a, b in cells:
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


def statement_for(T, controls_ok, by_cell, tot, all_cells):
    if tot["hits_total"] > 0 and tot["hits_literal_fail"] < tot["hits_total"]:
        return ("FOUND: a Kakeya set in F_5^3 with %d points (literal check passed); "
                "re-check by hand before any claim" % T)
    complete = all_cells and all(c["complete"] for c in by_cell.values())
    clean = tot["hits_literal_fail"] == 0 and tot["out_of_range"] == 0
    if complete and controls_ok and clean and tot["hits_allowed"] == 0:
        return ("no Kakeya set in F_5^3 with %d points in any of the %d cells (route 1, kak67); "
                "so K(5,3) >= %d" % (T, len(by_cell), T + 1))
    return "not established by this run"


# ---------------------------------------------------------------- gate batch

def gate_run(label, plan, T=T48, unit_seconds=200.0, stop_seconds=220.0, control_seconds=150.0,
             workers=None, control_names=None):
    """A timed batch.  plan: [(a, b, index list or None)].  Never raises."""
    t_start = time.time()
    rep = {"label": label, "runner": "k67/kak67", "made_with": MADE, "q": Q, "m": M, "T": T,
           "errors": {}, "plan": [[a, b, r] for a, b, r in plan]}
    try:
        rep.update(module_hashes())
        thr = K.threshold(Q, M + 1, T)
        rep["thr"] = thr
        geo = I.Geometry(Q, M)
        group = geo.affine_group()
        deadline = t_start + unit_seconds
        reps = {}
        for a in sorted({p[0] for p in plan}):
            reps[a] = I.orbit_reps(geo, a, group, I.Deadline(deadline))
        rep["orbit_reps"] = {str(a): len(R) for a, R in reps.items()}
        names = list(control_names) if control_names is not None else [c[0] for c in CONTROL_PLAN]
        tasks = [("control", nm, t_start + control_seconds) for nm in names]
        for a, b, idx in plan:
            R = reps[a]
            ids = range(len(R)) if idx is None else [i for i in idx if 0 <= i < len(R)]
            for i in ids:
                tasks.append(("unit", Q, M, T, thr, a, b, i, list(R[i]), deadline, None))
        w = workers or max(1, min(6, (os.cpu_count() or 2) - 2))
        results, info = run_parallel(tasks, w, t_start + stop_seconds)
        rep["pool"] = info
        ctl = {r["name"]: r for r in results if r.get("kind") == "control"}
        rep["control_errors"] = {n: r["error"] for n, r in ctl.items() if r["status"] != "done"}
        rep["controls"] = {n: r["result"] for n, r in ctl.items() if r["status"] == "done"}
        rep["controls_ok"] = (not rep["control_errors"] and len(rep["controls"]) == len(names)
                              and all(r.get("ok") for r in rep["controls"].values()))
        units = [r for r in results if r.get("kind") == "unit"]
        key = lambda u: (u["a"], u["b"], u["rep_index"])  # noqa: E731
        rep["units"] = sorted([u for u in units if u["status"] == "done"], key=key)
        rep["partial"] = sorted([[u["a"], u["b"], u["rep_index"], u.get("seconds")]
                                 for u in units if u["status"] == "partial"])
        rep["unit_errors"] = [u for u in units if u["status"] == "error"]
        cells = [(a, b) for a, b, _ in plan]
        by_cell, tot, hits = summarize(rep["units"], cells, {a: len(R) for a, R in reps.items()})
        rep["cells"], rep["totals"], rep["hits"] = by_cell, tot, hits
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


def write_summary(out_dir, T, cells, reps_count, controls_ok):
    units = []
    for a, b in cells:
        for i in range(reps_count[a]):
            u = G._load(unit_path(out_dir, a, b, i))
            if u and u.get("status") == "done":
                units.append(u)
    by_cell, tot, hits = summarize(units, cells, reps_count)
    thr = K.threshold(Q, M + 1, T)
    all_cells = sorted(cells) == sorted(K.cells58(Q, M, T, thr))
    s = {"made_with": MADE, "runner": "k67/kak67", "q": Q, "m": M, "T": T, "thr": thr,
         "kmax": KMAX, "controls_ok": controls_ok, "all_cells_listed": all_cells,
         "totals": tot, "cells": by_cell, "hits": hits[:200],
         "statement": statement_for(T, controls_ok, by_cell, tot, all_cells),
         "written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        s.update(module_hashes())
    except Exception:
        s["hash_error"] = traceback.format_exc()[-500:]
    G._write_json(os.path.join(out_dir, "summary.json"), s)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description="k67: is there a 48-point Kakeya set in F_5^3?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=11.0)
    ap.add_argument("--T", type=int, default=T48)
    ap.add_argument("--cells", default="", help='e.g. "8,8;7,9" (default: all)')
    ap.add_argument("--reverse", action="store_true", help="largest cells first")
    ap.add_argument("--control-seconds", type=float, default=3600.0)
    ap.add_argument("--summary-only", action="store_true")
    a = ap.parse_args(argv)
    out = os.path.abspath(a.out)
    os.makedirs(os.path.join(out, "units"), exist_ok=True)
    fh = open(os.path.join(out, "progress.log"), "a")
    t_end = time.time() + a.hours * 3600.0
    T = a.T
    thr = K.threshold(Q, M + 1, T)
    all_cells = [tuple(c) for c in K.cells58(Q, M, T, thr)]
    if T == T48 and all_cells != HAND48:
        _log(fh, "CELL LIST MISMATCH at T=48: %s" % all_cells)
        return 6
    cells = list(all_cells)
    if a.cells:
        want = [tuple(int(v) for v in c.split(",")) for c in a.cells.split(";") if c.strip()]
        cells = [c for c in cells if c in want]
    reps_count = {x: ORBITS[x] for x, _ in all_cells}
    _log(fh, "k67 start T=%d thr=%d cells=%d workers=%d hours=%.1f python=%s %s" % (
        T, thr, len(cells), a.workers, a.hours, sys.implementation.name,
        sys.version.split()[0]))
    if a.summary_only:
        c = G._load(os.path.join(out, "controls.json")) or {}
        s = write_summary(out, T, all_cells, reps_count, bool(c.get("ok")))
        _log(fh, "summary: %s" % s["statement"])
        return 0
    c = G._load(os.path.join(out, "controls.json"))
    if not (c and c.get("ok")):
        _log(fh, "controls: running %d cases" % len(CONTROL_PLAN))
        dl = time.time() + a.control_seconds
        res, info = run_parallel([("control", n[0], dl) for n in CONTROL_PLAN],
                                 max(1, min(a.workers, len(CONTROL_PLAN))), dl + 60)
        got = {r["name"]: r["result"] for r in res if r.get("status") == "done"}
        errs = {r["name"]: r.get("error") for r in res if r.get("status") != "done"}
        c = controls_summary(got)
        c["errors"] = errs
        c["ok"] = bool(c["ok"] and not errs)
        c["pool"] = info
        G._write_json(os.path.join(out, "controls.json"), c)
        for n, _, _, _, _ in CONTROL_PLAN:
            r = got.get(n) or {}
            _log(fh, "control %s ok=%s hits=%s allowed=%s D=%s k3=%s p3checked=%s brute=%s "
                     "closure_eq=%s s=%s" % (
                         n, r.get("ok"), r.get("hits_total"), r.get("hits_allowed"),
                         (r.get("hits_by_kind") or {}).get("D"), r.get("k3"),
                         r.get("plus_three_checked"), r.get("brute_sets"),
                         r.get("closure_equals_brute"), r.get("seconds_total")))
        if not c["ok"]:
            _log(fh, "CONTROLS FAILED; stopping. errors=%s" % json.dumps(errs)[:1500])
            write_summary(out, T, all_cells, reps_count, False)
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
        _log(fh, "unit %d,%d #%d %s %.0fs canonical=%s leaves=%s k=%s/%s/%s/%s hits=%s allowed=%s" % (
            r["a"], r["b"], r["rep_index"], r["status"], r.get("seconds", 0), r.get("canonical"),
            r.get("leaves"), r.get("k0"), r.get("k1"), r.get("k2"), r.get("k3"),
            r.get("hits_total"), r.get("hits_allowed")))
        if r["status"] == "error":
            _log(fh, "ERROR %s" % (r.get("error") or "")[-800:])
        if state["n"] % 10 == 0:
            write_summary(out, T, all_cells, reps_count, True)

    if tasks:
        run_parallel(tasks, a.workers, t_end + 30, on_result=on_result)
    s = write_summary(out, T, all_cells, reps_count, True)
    tot = s["totals"]
    _log(fh, "units done %d/%d, cells complete %d/%d, leaves %d (k3 %d), hits %d (allowed %d): %s" % (
        tot["units_done"], tot["units_total"], tot["cells_complete"], len(all_cells),
        tot["leaves"], tot["k3"], tot["hits_total"], tot["hits_allowed"], s["statement"]))
    with open(os.path.join(out, "done.txt"), "w") as dh:
        dh.write("rc=%d %s\n" % (0 if tot["units_done"] == tot["units_total"] else 4,
                                  s["statement"]))
    if tot["units_done"] < tot["units_total"]:
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
