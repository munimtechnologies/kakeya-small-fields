# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k68: is there a Kakeya set in F_5^3 with only T points, for T = 48 ... 52?  (route 1)

Known (this repository, computer-assisted, not human-checked): every almost Kakeya set in F_5^3
has at least 45 points (k50-k53); every Kakeya set has at least 47 (k58-k62).  The best
construction has 53 points (AlphaEvolve, arXiv:2511.02864).

Why one value of T is enough: adding points to a Kakeya set keeps it Kakeya, so a Kakeya set
with at most T points gives one with exactly T.  If this search finds none at T, then
K(5,3) >= T + 1 directly (given only the almost Kakeya minimum 45, used in step (3)); it does
not need the result at T - 1.  At T = 52 an empty search would give K(5,3) = 53: the
AlphaEvolve set would be optimal.  A hit is a T-point set below the best known 53.

The reduction is k64's (see k64/kak64.py), run at T:
(1) double count: some family of parallel planes has slice square sum >= thr(T)
    = ceil((31 T + 6 T (T - 1)) / 31)  (466, 485, 505, 525, 545, 566 for T = 47 ... 52);
(2) frame: the two smallest slices are t = 0, 1 (sizes a <= b, every other slice >= b);
    kak58.cells58 lists the cells (a, b); for T = 48, 49, 50, 52 they must equal the hand lists
    below (derived by hand from: a b >= 25, T - a - b >= 3 b, max square sum >= thr);
(3) U = A + B + one line of K per non-horizontal direction is an almost Kakeya set, so
    |U| >= 45 and K = U plus k = T - |U| <= KMAX = T - 45 points in slices 2..4.
    kak58.leaves (unchanged) lists every such U;
(4) finishing, for any k: plus_k.  If U already has a full line in every horizontal direction,
    every k-set of outside points works.  Otherwise take the FIRST uncovered horizontal
    direction class.  K has a full line L of that class; L is not in slice 0 or 1 (nothing is
    added there and the class is uncovered in U), so L lies in a slice t >= 2, and its
    c = |L minus U_t| missing points (1 <= c <= k) all belong to the added set P.  Add them;
    the other k - c points of P are a finishing set of the same kind for the larger set
    (recursion; k = 0 means: test horizontal_ok).  Running over every t and every line L of
    the class lists every P.  plus_generic is exactly this recursion down to k = 0; plus_k is
    the same recursion but uses k64's plus_one / plus_two (published, tested) for k <= 2.
    For k = 3 this is the same argument as k67's plus_three (tested against it).
Every Kakeya set found is re-checked literally with coordinates.  A hit is "allowed" when its
profile in this frame has square sum >= thr and every slice t >= 2 has >= b points.

Controls (every leaf checked literally; every finishing step compared with literal brute force
on every leaf): k64's seven, k67's three (F_3^2 at 9, F_5^2 at 18, F_3^3 at 15), and F_5^2 at
19 (4 above the almost Kakeya minimum: k = 4; hits closed under AGL(2,5) must equal a brute
force over all 19-subsets) and F_3^3 at 16 (must find allowed hits).

Run: python kak68.py --out DIR --T 49 [--workers 4] [--hours 11] [--cells "8,8;7,9"]
                     [--reverse] [--sample N] [--unit-cap SECONDS]
Each finished unit is written to DIR/units/a-b-i.json at once (resumable); DIR/summary.json,
DIR/controls.json, DIR/progress.log and DIR/done.txt hold the results.  --sample N runs only
the first N and the last orbit of each cell; --unit-cap stops each unit after that many
seconds (partial units go to DIR/partial/, never to DIR/units/): a cost estimate, never a
claim.  Imports k64/kak64.py (and through it k52, k58, k60), all unchanged."""
import argparse
import hashlib
import itertools
import json
import math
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
Q, M = 5, 2
ALMOST_MIN = 45
KMAX_CODE = 7                     # counters exist for k <= 7, i.e. T <= 52
T_DEFAULT = 49
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven"}
HAND = {
    48: [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11), (5, 5), (5, 6),
         (5, 7), (5, 8), (5, 9), (5, 10), (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8),
         (7, 9), (8, 8)],
    49: [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11), (5, 5), (5, 6),
         (5, 7), (5, 8), (5, 9), (5, 10), (5, 11), (6, 6), (6, 7), (6, 8), (6, 9), (6, 10),
         (7, 7), (7, 8), (7, 9), (8, 8)],
    50: [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11), (5, 5), (5, 6),
         (5, 7), (5, 8), (5, 9), (5, 10), (5, 11), (6, 6), (6, 7), (6, 8), (6, 9), (6, 10),
         (7, 7), (7, 8), (7, 9), (8, 8), (8, 9)],
    52: [(3, 9), (3, 10), (3, 11), (3, 12), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11), (4, 12),
         (5, 5), (5, 6), (5, 7), (5, 8), (5, 9), (5, 10), (5, 11), (6, 6), (6, 7), (6, 8),
         (6, 9), (6, 10), (6, 11), (7, 7), (7, 8), (7, 9), (7, 10), (8, 8), (8, 9), (9, 9)],
}
THR = {47: 466, 48: 485, 49: 505, 50: 525, 51: 545, 52: 566}
ORBITS = dict(G.ORBITS)           # AGL(2,5) orbits on a-subsets, a = 3..8; a = 9 is computed


def kmax_for(T):
    return T - ALMOST_MIN


def module_hashes():
    h = G.module_hashes()
    with open(os.path.abspath(__file__), "rb") as fh:
        h["kak68_sha256"] = hashlib.sha256(fh.read()).hexdigest()
    return h


# ---------------------------------------------------------------- finishing, any k

def plus_generic(slices, ts, classes, n, k):
    """Every set of k distinct points outside the set, in slices ts, whose addition gives a full
    line in every horizontal direction (frozensets of (t, x)); the recursion of step (4) only."""
    if k == 0:
        return {frozenset()} if K.horizontal_ok(slices, classes) else set()
    unc = G.uncovered(slices, classes)
    if not unc:
        return {frozenset(p) for p in itertools.combinations(G.outside_points(slices, ts, n), k)}
    out = set()
    for t in ts:
        St = slices[t]
        for L in unc[0]:
            miss = L & ~St
            c = nbits(miss)
            if c < 1 or c > k:
                continue
            first = frozenset((t, x) for x in I.members(miss))
            sl2 = list(slices)
            sl2[t] = St | miss
            for rest in plus_generic(sl2, ts, classes, n, k - c):
                out.add(first | rest)
    return out


def plus_k(slices, ts, classes, n, k):
    """Same set as plus_generic; k <= 2 use k64's plus_one / plus_two."""
    if k == 0:
        return {frozenset()} if K.horizontal_ok(slices, classes) else set()
    if k == 1:
        return {frozenset((p,)) for p in G.plus_one(slices, ts, classes, n)}
    if k == 2:
        return set(G.plus_two(slices, ts, classes, n))
    unc = G.uncovered(slices, classes)
    if not unc:
        return {frozenset(p) for p in itertools.combinations(G.outside_points(slices, ts, n), k)}
    out = set()
    for t in ts:
        St = slices[t]
        for L in unc[0]:
            miss = L & ~St
            c = nbits(miss)
            if c < 1 or c > k:
                continue
            first = frozenset((t, x) for x in I.members(miss))
            sl2 = list(slices)
            sl2[t] = St | miss
            for rest in plus_k(sl2, ts, classes, n, k - c):
                out.add(first | rest)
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

_EXTRA = []
for _k in range(3, KMAX_CODE + 1):
    _EXTRA += ["k%d" % _k, "plus_%s_checked" % WORDS[_k], "plus_%s_mismatch" % WORDS[_k]]
COUNTS = tuple(G.COUNTS) + tuple(_EXTRA) + ("kakeya_leaves",)
KINDS = "ABCDEFGH"                # kind of a hit = letter of k (A: k = 0, ..., H: k = 7)
MISMATCH_KEYS = (("literal_mismatch", "literal_not_almost", "hits_literal_fail", "out_of_range")
                 + tuple("plus_%s_mismatch" % WORDS[k] for k in range(1, KMAX_CODE + 1)))
REP_CAP = 100000                  # production only: a Kakeya leaf is a hit; list at most one


def _new_rec(A):
    rec = {k: 0 for k in COUNTS}
    rec.update({"rep": list(A), "by_total": {}, "hits_by_kind": {c: 0 for c in KINDS},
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
    kind = KINDS[k]
    rec["hits_total"] += 1
    rec["hits_by_kind"][kind] += 1
    if allowed:
        rec["hits_allowed"] += 1
    if not lit:
        rec["hits_literal_fail"] += 1
    if collect is not None:
        collect.append((allowed, pts))
    if len(rec["hits"]) < keep:
        rec["hits"].append({"kind": kind, "k": k, "size": len(pts), "profile": prof,
                            "square_sum": sq, "allowed": allowed, "literal_kakeya": lit,
                            "added": [[t] + list(geo.pts[x]) for t, x in adds],
                            "points": [list(p) for p in pts]})


def run_unit68(geo, classes, A, a, b, T, thr, deadline, literal=False, keep=50, collect=None):
    """First slice A, second slices of b points: every leaf of at most T points and every way to
    finish it to a T-point Kakeya set (k = T - |leaf| = 0 .. T - 45)."""
    q, m, n = geo.q, geo.m, geo.n
    dim = m + 1
    ts = list(range(2, q))
    kmax = kmax_for(T) if q == 5 and m == 2 else KMAX_CODE
    kmax = min(kmax, KMAX_CODE)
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
            if k < 0 or k > kmax:
                rec["out_of_range"] += 1
                if len(rec["out_of_range_examples"]) < 3:
                    p = K.points_of(geo, A, B, S)
                    rec["out_of_range_examples"].append(
                        {"size": len(p), "almost_ok": I.is_almost_kakeya(q, m, p),
                         "points": [list(x) for x in p]})
                continue
            rec["k%d" % k] += 1
            if k >= 1 and not literal and not G.uncovered(slices, classes):
                # The leaf is itself Kakeya with T - k points: every k outside points give a
                # T-point Kakeya set.  List them unless there are too many; then list one.
                rec["kakeya_leaves"] += 1
                outs = G.outside_points(slices, ts, n)
                if math.comb(len(outs), k) > REP_CAP:
                    P = {frozenset(outs[:k])}
                else:
                    P = plus_k(slices, ts, classes, n, k)
            else:
                P = plus_k(slices, ts, classes, n, k)
            if literal and k >= 1:
                rec["plus_%s_checked" % WORDS[k]] += 1
                brute = set()
                for C in itertools.combinations(G.outside_points(slices, ts, n), k):
                    if K.is_kakeya(q, dim, pts0 + [_pt(geo, p) for p in C]):
                        brute.add(frozenset(C))
                if brute != P:
                    rec["plus_%s_mismatch" % WORDS[k]] += 1
            for adds in sorted((tuple(sorted(p)) for p in P)):
                _hit(rec, geo, A, B, S, sizes, adds, k, thr, b, T, keep, collect)
    return rec


# ---------------------------------------------------------------- controls

CONTROL_PLAN = tuple(G.CONTROL_PLAN) + (
    ("F3_2_T9", 3, 1, 9, "brute"),
    ("F5_2_T18", 5, 1, 18, "brute"),
    ("F3_3_T15", 3, 2, 15, "some"),
    ("F5_2_T19", 5, 1, 19, "brute"),
    ("F3_3_T16", 3, 2, 16, "some"),
)


def run_small68(q, m, T, seconds, literal=True, collect=False):
    """Every kept cell of a small case, serially, every leaf literal."""
    dl = I.Deadline(time.time() + seconds)
    geo = I.Geometry(q, m)
    group = geo.affine_group()
    classes = K.planar_line_classes(geo)
    thr = K.threshold(q, m + 1, T)
    out = {"q": q, "m": m, "T": T, "thr": thr, "complete": False, "cells": [],
           "cells_kept": [list(c) for c in K.cells58(q, m, T, thr)],
           "hits_by_kind": {c: 0 for c in KINDS}, "by_total": {}}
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
                r = run_unit68(geo, classes, A, a, b, T, thr, dl, literal=literal, keep=0,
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
    r, hits = run_small68(q, m, T, seconds, literal=True, collect=(expect == "brute"))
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


def controls_summary(results, T):
    out = dict(results)
    out["thr"] = {"q5_T%d" % t: K.threshold(5, 3, t) for t in sorted(THR)}
    out["cells_q5_T%d" % T] = [list(c) for c in K.cells58(5, 2, T, K.threshold(5, 3, T))]
    full = [list(p) for p in itertools.product(range(5), repeat=3)]
    out["literal_F5_3_all"] = K.is_kakeya(5, 3, full)
    out["literal_F5_3_minus_plane"] = K.is_kakeya(5, 3, [p for p in full if p[0] != 0])
    ok = (out["thr"] == {"q5_T%d" % t: v for t, v in sorted(THR.items())}
          and out["literal_F5_3_all"] is True and out["literal_F5_3_minus_plane"] is False)
    # The cell list is checked against the hand list in main (a full run stops on a mismatch).
    out["cells_match_hand"] = (out["cells_q5_T%d" % T] == [list(c) for c in HAND[T]]
                               if T in HAND else None)
    for name, _, _, _, _ in CONTROL_PLAN:
        r = results.get(name)
        ok = ok and isinstance(r, dict) and bool(r.get("ok"))
    vals = [r for r in results.values() if isinstance(r, dict)]
    for k in range(1, 5):
        out["plus_%s_checked_all" % WORDS[k]] = sum(
            r.get("plus_%s_checked" % WORDS[k], 0) for r in vals)
    for c in KINDS[:5]:
        out["hits_%s_all" % c] = sum(r.get("hits_by_kind", {}).get(c, 0) for r in vals)
    ok = ok and all(out["plus_%s_checked_all" % WORDS[k]] > 0 for k in range(1, 5))
    out["ok"] = bool(ok)
    return out


# ---------------------------------------------------------------- workers

def _work(task):
    """("control", name, deadline) or
    ("unit", q, m, T, thr, a, b, i, A, deadline, out_dir, unit_cap)."""
    if task[0] == "control":
        _, name, deadline = task
        t0 = time.time()
        try:
            r = run_control(name, max(1.0, deadline - time.time()))
            return {"kind": "control", "name": name, "status": "done", "result": r}
        except Exception:
            return {"kind": "control", "name": name, "status": "error",
                    "error": traceback.format_exc()[-2000:], "seconds": round(time.time() - t0, 2)}
    _, q, m, T, thr, a, b, i, A, deadline, out_dir, cap = task
    rec = {"kind": "unit", "a": a, "b": b, "rep_index": i}
    if time.time() >= deadline - 1.0:
        rec["status"] = "not_started"
        return rec
    t0 = time.time()
    end = deadline if not cap else min(deadline, t0 + cap)
    dl = I.Deadline(end)
    try:
        geo, classes = G._geo(q, m)
        rec.update(run_unit68(geo, classes, tuple(A), a, b, T, thr, dl))
        rec["status"] = "done"
    except OutOfTime:
        rec["status"] = "partial"
    except Exception:
        rec["status"] = "error"
        rec["error"] = traceback.format_exc()[-2000:]
    rec["seconds"] = round(time.time() - t0, 2)
    rec["steps"] = dl.steps
    rec["T"], rec["thr"], rec["made_with"] = T, thr, MADE
    rec["runner"] = "k68/kak68"
    rec["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if out_dir and rec["status"] in ("done", "partial"):
        sub = "units" if rec["status"] == "done" else "partial"
        try:
            G._write_json(os.path.join(out_dir, sub, "%d-%d-%d.json" % (a, b, i)), rec)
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
        return ("no Kakeya set in F_5^3 with %d points in any of the %d cells (route 1, kak68); "
                "so K(5,3) >= %d" % (T, len(by_cell), T + 1))
    return "not established by this run"


# ---------------------------------------------------------------- long run (resumable)

def _log(fh, msg):
    line = "%s %s" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), msg)
    print(line, flush=True)
    if fh:
        fh.write(line + "\n")
        fh.flush()


def write_summary(out_dir, T, cells, reps_count, controls_ok, sample=False):
    units = []
    for a, b in cells:
        for i in range(reps_count[a]):
            u = G._load(unit_path(out_dir, a, b, i))
            if u and u.get("status") == "done":
                units.append(u)
    by_cell, tot, hits = summarize(units, cells, reps_count)
    thr = K.threshold(Q, M + 1, T)
    all_cells = sorted(cells) == sorted(K.cells58(Q, M, T, thr))
    s = {"made_with": MADE, "runner": "k68/kak68", "q": Q, "m": M, "T": T, "thr": thr,
         "kmax": kmax_for(T), "controls_ok": controls_ok, "all_cells_listed": all_cells,
         "sample": bool(sample), "reps_count": {str(x): v for x, v in reps_count.items()},
         "totals": tot, "cells": by_cell, "hits": hits[:200],
         "statement": ("cost sample only; no claim" if sample else
                       statement_for(T, controls_ok, by_cell, tot, all_cells)),
         "written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        s.update(module_hashes())
    except Exception:
        s["hash_error"] = traceback.format_exc()[-500:]
    G._write_json(os.path.join(out_dir, "summary.json"), s)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description="k68: is there a T-point Kakeya set in F_5^3?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=11.0)
    ap.add_argument("--T", type=int, default=T_DEFAULT)
    ap.add_argument("--cells", default="", help='e.g. "8,8;7,9" (default: all)')
    ap.add_argument("--reverse", action="store_true", help="largest cells first")
    ap.add_argument("--sample", type=int, default=0, help="first N and the last orbit per cell")
    ap.add_argument("--unit-cap", type=float, default=0.0, help="seconds per unit (sample)")
    ap.add_argument("--control-seconds", type=float, default=3600.0)
    ap.add_argument("--summary-only", action="store_true")
    a = ap.parse_args(argv)
    out = os.path.abspath(a.out)
    os.makedirs(os.path.join(out, "units"), exist_ok=True)
    os.makedirs(os.path.join(out, "partial"), exist_ok=True)
    fh = open(os.path.join(out, "progress.log"), "a")
    t_end = time.time() + a.hours * 3600.0
    T = a.T
    if not (48 <= T <= ALMOST_MIN + KMAX_CODE):
        _log(fh, "T=%d not supported" % T)
        return 7
    thr = K.threshold(Q, M + 1, T)
    all_cells = [tuple(c) for c in K.cells58(Q, M, T, thr)]
    sample = a.sample > 0 or a.unit_cap > 0
    if thr != THR[T] or (T in HAND and all_cells != HAND[T]):
        _log(fh, "CELL LIST / THRESHOLD MISMATCH at T=%d: thr=%d cells=%s" % (T, thr, all_cells))
        if not sample:
            return 6
    cells = list(all_cells)
    if a.cells:
        want = [tuple(int(v) for v in c.split(",")) for c in a.cells.split(";") if c.strip()]
        cells = [c for c in cells if c in want]
    _log(fh, "k68 start T=%d thr=%d kmax=%d cells=%d/%d workers=%d hours=%.1f sample=%d cap=%.0f "
             "python=%s %s" % (T, thr, kmax_for(T), len(cells), len(all_cells), a.workers,
                               a.hours, a.sample, a.unit_cap, sys.implementation.name,
                               sys.version.split()[0]))
    geo = I.Geometry(Q, M)
    group = None
    reps = {}

    def reps_for(x):
        nonlocal group
        if x not in reps:
            if group is None:
                group = geo.affine_group()
            t0 = time.time()
            reps[x] = I.orbit_reps(geo, x, group, None)
            _log(fh, "orbit reps a=%d: %d (%.0fs)" % (x, len(reps[x]), time.time() - t0))
            if x in ORBITS and len(reps[x]) != ORBITS[x]:
                raise RuntimeError("ORBIT COUNT MISMATCH a=%d: %d != %d" % (
                    x, len(reps[x]), ORBITS[x]))
            if x not in ORBITS:
                bo = I.burnside_orbits(geo.n, x, group)
                _log(fh, "burnside orbits a=%d: %d" % (x, bo))
                if bo != len(reps[x]):
                    raise RuntimeError("ORBIT COUNT MISMATCH a=%d: reps %d, burnside %d" % (
                        x, len(reps[x]), bo))
        return reps[x]

    try:
        reps_count = {x: len(reps_for(x)) for x in sorted({c0[0] for c0 in all_cells})}
    except Exception:
        _log(fh, "ORBITS FAILED: %s" % traceback.format_exc()[-800:])
        return 5
    if a.summary_only:
        c = G._load(os.path.join(out, "controls.json")) or {}
        s = write_summary(out, T, all_cells, reps_count, bool(c.get("ok")), sample)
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
        c = controls_summary(got, T)
        c["errors"] = errs
        c["ok"] = bool(c["ok"] and not errs)
        c["pool"] = info
        G._write_json(os.path.join(out, "controls.json"), c)
        for n, _, _, _, _ in CONTROL_PLAN:
            r = got.get(n) or {}
            _log(fh, "control %s ok=%s hits=%s allowed=%s kinds=%s k3=%s k4=%s p3=%s p4=%s "
                     "brute=%s closure_eq=%s s=%s" % (
                         n, r.get("ok"), r.get("hits_total"), r.get("hits_allowed"),
                         r.get("hits_by_kind"), r.get("k3"), r.get("k4"),
                         r.get("plus_three_checked"), r.get("plus_four_checked"),
                         r.get("brute_sets"), r.get("closure_equals_brute"),
                         r.get("seconds_total")))
        if not c["ok"]:
            _log(fh, "CONTROLS FAILED; stopping. errors=%s" % json.dumps(errs)[:1500])
            write_summary(out, T, all_cells, reps_count, False, sample)
            return 3
    _log(fh, "controls ok")
    order = list(reversed(cells)) if a.reverse else cells
    tasks = []
    for aa, bb in order:
        R = reps_for(aa)
        ids = list(range(len(R)))
        if a.sample > 0:
            ids = sorted(set(ids[:a.sample] + ids[-1:]))
        for i in ids:
            if os.path.exists(unit_path(out, aa, bb, i)):
                continue
            tasks.append(("unit", Q, M, T, thr, aa, bb, i, list(R[i]), t_end, out, a.unit_cap))
    _log(fh, "units to run: %d (cells %d)" % (len(tasks), len(cells)))
    state = {"n": 0}

    def on_result(r):
        state["n"] += 1
        ks = "/".join(str(r.get("k%d" % k)) for k in range(0, kmax_for(T) + 1))
        _log(fh, "unit %d,%d #%d %s %.0fs b_sets=%s canonical=%s leaves=%s k=%s hits=%s "
                 "allowed=%s" % (r["a"], r["b"], r["rep_index"], r["status"], r.get("seconds", 0),
                                 r.get("b_sets"), r.get("canonical"), r.get("leaves"), ks,
                                 r.get("hits_total"), r.get("hits_allowed")))
        if r["status"] == "error":
            _log(fh, "ERROR %s" % (r.get("error") or "")[-800:])
        if state["n"] % 10 == 0:
            write_summary(out, T, all_cells, reps_count, True, sample)

    if tasks:
        run_parallel(tasks, a.workers, t_end + 30, on_result=on_result)
    s = write_summary(out, T, all_cells, reps_count, True, sample)
    tot = s["totals"]
    nparts = len([f for f in os.listdir(os.path.join(out, "partial")) if f.endswith(".json")])
    _log(fh, "units done %d/%d, partial files %d, cells complete %d/%d, leaves %d, hits %d "
             "(allowed %d): %s" % (tot["units_done"], tot["units_total"], nparts,
                                   tot["cells_complete"], len(all_cells), tot["leaves"],
                                   tot["hits_total"], tot["hits_allowed"], s["statement"]))
    with open(os.path.join(out, "done.txt"), "w") as dh:
        dh.write("rc=%d %s\n" % (0 if tot["units_done"] == tot["units_total"] else 4,
                                  s["statement"]))
    if tot["units_done"] < tot["units_total"]:
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
