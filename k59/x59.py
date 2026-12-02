# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k59: a second, independent check that F_5^3 has no Kakeya set with 45 points.

k58 (kak58.py, built on the k52 program indep52.py) listed every union of non-horizontal
lines of at most 45 points in the 16 slice-size cells that a 45-point Kakeya set would have
to occupy, and found none at all: 0 leaves in every cell.  So in those cells there is not
even an almost Kakeya set with at most 45 points.  k59 checks exactly that statement with the
OTHER program, the main program k50/exact50.py (unchanged; it imports nothing from k52 or
k58), and re-derives the cell list from scratch.

The statement checked.  For each cell (a, b) of KEPT below, each AGL(2,5) orbit
representative A of a-point first slices (exact50.reps_with_zero) and each admissible second
slice B of b points (exact50.enum_B, canonical up to translation by
exact50.canonical_translate), exact50.best_rest(A, B, budget = 45 - a - b, b) decides whether
three more slices, each of at least b points, complete A and B to an almost Kakeya set of at
most 45 points.  If it never does, no almost Kakeya set in F_5^3 with at most 45 points has
its two smallest slices of sizes (a, b) in a kept cell (exact50's reduction: an affine change
of the slice index moves the two smallest slices to t = 0, 1; (t, x) -> (t, L x + p + t w)
normalises S_0 up to AGL(2,5) and S_1 up to translation).

Why that rules out 45-point Kakeya sets (the k58 argument, re-checked here by brute force).
Let K be a Kakeya set in F_5^3 with |K| = 45.  For each of the 31 families of parallel planes
(normal n, planes n.x = c), let s_c be the number of points of K on plane c.  Counting ordered
pairs of points that share a plane,
    sum over families of sum_c s_c^2 = 31 * 45 + 6 * 45 * 44 = 13275,
because two distinct points share a plane exactly for the 6 normals orthogonal to their
difference.  So some family has sum_c s_c^2 >= ceil(13275 / 31) = 429.  An affine map sends
that family to the planes t = const; K stays Kakeya, hence almost Kakeya, with 45 points and a
slice profile whose squares sum to at least 429.  Every profile of 45 points into 5 slices
with pairwise products >= 25 (needed: the line in direction u is fixed by its points in two
slices) is listed by brute force below; those with square sum >= 429 have their two smallest
slices in exactly the 16 cells KEPT.  If none of those cells holds an almost Kakeya set with
at most 45 points, no 45-point Kakeya set exists, and since every Kakeya set is almost Kakeya
(k50-k52: at least 45 points), the smallest Kakeya set in F_5^3 has at least 46 points.

Controls, all run by the same code: the double-count identity on Dvir's set and on random
sets of several sizes in F_5^3 and F_3^3 (literal coordinates, all plane families); the cell
list by brute force against exact50's own cell loop; exact50.search at the known minima of
F_3^3 (12) and F_5^2 (15) and one below; best_rest re-finding Dvir's last three slices from
his first two; the literal Kakeya checker on F_3^2 (brute force: 7 is the minimum), the full
space, the space minus a point and minus a plane, and Dvir's set (almost Kakeya, not Kakeya)."""
import hashlib
import itertools
import multiprocessing as mp
import os
import random
import sys
import time
import traceback
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
K50 = os.path.join(os.path.dirname(HERE), "k50")
for _p in (HERE, K50):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import exact50 as E  # noqa: E402

Q, M, T = 5, 2, 45
KEPT = [(3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7), (5, 8),
        (5, 9), (6, 6), (6, 7), (6, 8), (7, 7), (7, 8)]
DROPPED = [(5, 10), (6, 9), (7, 9), (8, 8), (8, 9), (9, 9)]
BURNSIDE = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58}
# (admissible second slices, translation classes) per cell: k50-k52, both programs.
KNOWN = {
    (3, 9): (0, 0), (3, 10): (1256, 132),
    (4, 7): (7, 1), (4, 8): (288, 36), (4, 9): (10827, 1203), (4, 10): (157890, 15817),
    (5, 5): (631, 135), (5, 6): (7650, 1275), (5, 7): (47404, 6772),
    (5, 8): (226888, 28361), (5, 9): (980019, 108891),
    (6, 6): (11856, 1976), (6, 7): (150010, 21430), (6, 8): (1212192, 151524),
    (7, 7): (1096207, 156601), (7, 8): (6476288, 809536),
}
MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def sha256_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ---------------------------------------------------------------- geometry, literal checks

def proj_points(q, dim):
    return [v for v in itertools.product(range(q), repeat=dim)
            if any(v) and [x for x in v if x][0] == 1]


def plane_square_sums(q, dim, pts):
    """For every family of parallel hyperplanes (normal n): sum over its planes of the
    squared number of points of pts on the plane."""
    out = []
    for n in proj_points(q, dim):
        cnt = [0] * q
        for p in pts:
            cnt[sum(a * b for a, b in zip(n, p)) % q] += 1
        out.append(sum(c * c for c in cnt))
    return out


def double_count(q, dim, size):
    N = (q ** dim - 1) // (q - 1)
    c = (q ** (dim - 1) - 1) // (q - 1)
    return N * size + c * size * (size - 1)


def is_kakeya_literal(q, dim, pts):
    P = set(tuple(p) for p in pts)
    for d in proj_points(q, dim):
        if not any(all(tuple((x[j] + s * d[j]) % q for j in range(dim)) in P
                       for s in range(q)) for x in P):
            return False
    return True


def dvir_points(sp):
    S = E.dvir_slices(sp)
    return [(t,) + sp.co[x] for t in range(sp.q) for x in E.bits(S[t])]


# ---------------------------------------------------------------- cells by brute force

def profiles(q, n_plane, total):
    """Every non-decreasing q-tuple of slice sizes (1..n_plane) with the given total whose
    pairwise products are all >= n_plane."""
    out = []

    def rec(prefix, lo, left, k):
        if k == 0:
            if left == 0:
                out.append(tuple(prefix))
            return
        for s in range(lo, min(left, n_plane) + 1):
            if prefix and prefix[0] * s < n_plane:
                continue
            rec(prefix + [s], s, left - s, k - 1)

    rec([], 1, total, q)
    return [p for p in out if all(p[i] * p[j] >= n_plane
                                  for i in range(q) for j in range(i + 1, q))]


def cells_by_brute_force(q, m, total):
    n_plane = q ** m
    N = (q ** (m + 1) - 1) // (q - 1)
    thr = -(-double_count(q, m + 1, total) // N)
    allc, best = set(), {}
    for p in profiles(q, n_plane, total):
        ab = (p[0], p[1])
        allc.add(ab)
        sq = sum(s * s for s in p)
        best[ab] = max(best.get(ab, 0), sq)
    kept = sorted(ab for ab in allc if best[ab] >= thr)
    return {"thr": thr, "cells_all": sorted(allc), "kept": kept,
            "dropped": sorted(allc - set(kept)),
            "max_square_sum": {"%d,%d" % ab: best[ab] for ab in sorted(allc)}}


def cells_exact50_loop(q, m, total):
    """The (a, b) cells exact50.search visits for this total (its own loop, re-stated)."""
    N = q ** m
    out = []
    for a in range(1, total // q + 1):
        b = max(a, -(-N // a))
        while a + (q - 1) * b <= total:
            out.append((a, b))
            b += 1
    return out


# ---------------------------------------------------------------- controls

def run_controls():
    t0 = time.time()
    out = {"errors": {}}
    try:
        rng = random.Random(59)
        rows = []
        sp = E.Space(5, 2)
        cube5 = list(itertools.product(range(5), repeat=3))
        cube3 = list(itertools.product(range(3), repeat=3))
        sets = [("dvir_F5_3", 5, dvir_points(sp))]
        for k in (1, 2, 13, 45, 45, 45, 46, 60, 125):
            sets.append(("random_F5_3_%d" % k, 5, rng.sample(cube5, k)))
        for k in (5, 12, 13, 27):
            sets.append(("random_F3_3_%d" % k, 3, rng.sample(cube3, k)))
        for name, q, P in sets:
            s = plane_square_sums(q, 3, P)
            rows.append({"name": name, "size": len(P), "families": len(s), "total": sum(s),
                         "expected": double_count(q, 3, len(P)), "max": max(s)})
        out["double_count"] = rows
        out["double_count_ok"] = all(r["total"] == r["expected"] for r in rows)
        dv = plane_square_sums(5, 3, dvir_points(sp))
        out["dvir_square_sums"] = sorted(dv)
    except Exception:
        out["errors"]["double_count"] = traceback.format_exc()[-2000:]
    try:
        bf = cells_by_brute_force(5, 2, 45)
        out["cells"] = {"thr": bf["thr"], "kept": [list(c) for c in bf["kept"]],
                        "dropped": [list(c) for c in bf["dropped"]],
                        "max_square_sum": bf["max_square_sum"]}
        loop = cells_exact50_loop(5, 2, 45)
        out["cells"]["exact50_loop"] = [list(c) for c in loop]
        out["cells_ok"] = (bf["thr"] == 429 and bf["kept"] == KEPT
                           and bf["dropped"] == sorted(DROPPED)
                           and sorted(loop) == bf["cells_all"])
        bf3 = cells_by_brute_force(3, 2, 13)
        out["cells_F3_3_T13"] = {"thr": bf3["thr"], "kept": [list(c) for c in bf3["kept"]],
                                 "all": [list(c) for c in bf3["cells_all"]]}
    except Exception:
        out["errors"]["cells"] = traceback.format_exc()[-2000:]
    try:
        sr = {}
        for q, m, mn in ((3, 2, 12), (5, 1, 15)):
            for t in (mn - 1, mn):
                r = E.search(q, m, t, max_seconds=40.0)
                sr["q%d_m%d_T%d" % (q, m, t)] = {
                    "complete": r["complete"], "best_found": r["best_found"],
                    "literal_size": r.get("literal_size"), "literal_ok": r.get("literal_ok")}
        out["search"] = sr
        out["search_ok"] = all(
            sr["q%d_m%d_T%d" % (q, m, mn - 1)]["complete"]
            and sr["q%d_m%d_T%d" % (q, m, mn - 1)]["best_found"] is None
            and sr["q%d_m%d_T%d" % (q, m, mn)]["complete"]
            and sr["q%d_m%d_T%d" % (q, m, mn)]["best_found"] == mn
            and sr["q%d_m%d_T%d" % (q, m, mn)]["literal_ok"] is True
            for q, m, mn in ((3, 2, 12), (5, 1, 15)))
    except Exception:
        out["errors"]["search"] = traceback.format_exc()[-2000:]
    try:
        sp = E.Space(5, 2)
        S = E.dvir_slices(sp)
        res = E.best_rest(sp, E.bits(S[0]), S[1], 27, 9, E.Clock(time.time() + 60))
        res26 = E.best_rest(sp, E.bits(S[0]), S[1], 26, 9, E.Clock(time.time() + 60))
        P = dvir_points(sp)
        out["dvir"] = {"slice_sizes": [E.popcount(s) for s in S],
                       "rest_budget27": None if res is None else res[0],
                       "rest_budget26": None if res26 is None else res26[0],
                       "almost_literal": E.literal_check(5, 2, P),
                       "kakeya_literal": is_kakeya_literal(5, 3, P)}
        full = list(itertools.product(range(5), repeat=3))
        plane3 = list(itertools.product(range(3), repeat=2))
        out["kakeya_checker"] = {
            "F3_2_size6": sum(1 for S6 in itertools.combinations(plane3, 6)
                              if is_kakeya_literal(3, 2, S6)),
            "F3_2_size7": sum(1 for S7 in itertools.combinations(plane3, 7)
                              if is_kakeya_literal(3, 2, S7)),
            "F5_3_full": is_kakeya_literal(5, 3, full),
            "F5_3_minus_point": is_kakeya_literal(5, 3, full[1:]),
            "F5_3_minus_plane": is_kakeya_literal(5, 3, [p for p in full if p[0] != 0])}
        kc, d = out["kakeya_checker"], out["dvir"]
        out["checker_ok"] = (kc["F3_2_size6"] == 0 and kc["F3_2_size7"] > 0
                             and kc["F5_3_full"] and kc["F5_3_minus_point"]
                             and not kc["F5_3_minus_plane"]
                             and d["slice_sizes"] == [9, 9, 9, 9, 9]
                             and d["rest_budget27"] == 27 and d["rest_budget26"] is None
                             and d["almost_literal"] and not d["kakeya_literal"])
    except Exception:
        out["errors"]["checker"] = traceback.format_exc()[-2000:]
    out["ok"] = bool(not out["errors"] and out.get("double_count_ok") and out.get("cells_ok")
                     and out.get("search_ok") and out.get("checker_ok"))
    out["seconds"] = round(time.time() - t0, 2)
    return out


# ---------------------------------------------------------------- the search units

_SP = {}


def _space():
    if "sp" not in _SP:
        _SP["sp"] = E.Space(Q, M)
    return _SP["sp"]


def run_unit(a, b, A, deadline, keep=20):
    sp = _space()
    clock = E.Clock(deadline)
    A_els = E.bits(A)
    need = []
    for u in range(sp.N):
        mk = 0
        for x in A_els:
            mk |= 1 << sp.add[x][u]
        need.append(mk)
    rec = {"A": [list(sp.co[x]) for x in A_els], "b_sets": 0, "canonical": 0,
           "found": 0, "found_examples": [], "nodes": 0}
    budget = T - a - b
    n0 = clock.nodes
    for B in E.enum_B(sp.N, b, need, clock):
        rec["b_sets"] += 1
        if not E.canonical_translate(sp, B):
            continue
        rec["canonical"] += 1
        res = E.best_rest(sp, A_els, B, budget, b, clock)
        if res is None:
            continue
        rec["found"] += 1
        if len(rec["found_examples"]) < keep:
            pts = set((0,) + sp.co[x] for x in A_els)
            pts |= set((1,) + sp.co[x] for x in E.bits(B))
            for i, Mk in enumerate(res[2]):
                pts |= set((i + 2,) + sp.co[x] for x in E.bits(Mk))
            pts = sorted(pts)
            prof = [sum(1 for p in pts if p[0] == t) for t in range(Q)]
            rec["found_examples"].append({
                "total": a + b + res[0], "literal_size": len(pts), "profile": prof,
                "square_sum": sum(s * s for s in prof),
                "almost_literal": E.literal_check(Q, M, pts),
                "kakeya_literal": is_kakeya_literal(Q, M + 1, pts),
                "points": [list(p) for p in pts]})
    rec["nodes"] = clock.nodes - n0
    return rec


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


def _work(task):
    if task[0] == "controls":
        try:
            return {"kind": "controls", "controls": run_controls(), "pid": os.getpid()}
        except Exception:
            return {"kind": "controls", "error": traceback.format_exc()[-2000:]}
    _, a, b, i, A, deadline = task
    out = {"kind": "unit", "a": a, "b": b, "rep_index": i}
    if time.time() >= deadline - 1.0:
        out["status"] = "not_started"
        return out
    t0 = time.time()
    try:
        out.update(run_unit(a, b, A, deadline))
        out["status"] = "done"
    except E.Timeout:
        out["status"] = "partial"
    except Exception:
        out["status"] = "error"
        out["error"] = traceback.format_exc()[-2000:]
    out["seconds"] = round(time.time() - t0, 2)
    out["pid"] = os.getpid()
    return out


def run_parallel(tasks, workers, hard_stop):
    info = {"workers": workers}
    results = []
    pool = None
    try:
        pool = mp.get_context("spawn").Pool(workers, initializer=_lower_priority)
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


def orbit_reps(a, deadline):
    sp = _space()
    return E.reps_with_zero(sp, a, sp.gl_generators(), E.Clock(deadline))


def k58_signatures(k58_reports):
    """Per cell: the multiset of (b_sets, canonical) over k58's finished units.  Both numbers
    are invariant on an AGL(2,5) orbit of first slices, so the multisets must agree with
    k59's although the two programs pick different representatives."""
    sig = {}
    for rep in k58_reports:
        for u in rep.get("units", []):
            if u.get("status") == "done":
                sig.setdefault("%d,%d" % (u["a"], u["b"]), Counter())[
                    (u["b_sets"], u["canonical"])] += 1
    return sig


def gate_run(label, plan, controls=True, unit_seconds=420.0, stop_seconds=450.0,
             workers=None, k58_reports=()):
    """plan: list of (a, b, index_list or None).  Never raises; returns the report."""
    t_start = time.time()
    rep = {"label": label, "runner": "k59/x59", "made_with": MADE, "q": Q, "m": M, "T": T,
           "errors": {}, "plan": [[a, b, r] for a, b, r in plan]}
    try:
        rep["exact50_sha256"] = sha256_of(os.path.join(K50, "exact50.py"))
        rep["x59_sha256"] = sha256_of(os.path.abspath(__file__))
        deadline = t_start + unit_seconds
        t0 = time.time()
        reps = {a: orbit_reps(a, deadline) for a in sorted({p[0] for p in plan})}
        rep["orbit_reps"] = {str(a): len(R) for a, R in reps.items()}
        rep["orbit_seconds"] = round(time.time() - t0, 2)
        tasks = [("controls",)] if controls else []
        for a, b, idx in plan:
            R = reps[a]
            ids = range(len(R)) if idx is None else [i for i in idx if 0 <= i < len(R)]
            for i in ids:
                tasks.append(("unit", a, b, i, R[i], deadline))
        w = workers or max(1, min(6, (os.cpu_count() or 2) - 2))
        results, mode, info = run_parallel(tasks, w, t_start + stop_seconds)
        rep["mode"], rep["pool"] = mode, info
        if controls:
            ctl = [r for r in results if r.get("kind") == "controls"]
            if ctl and "error" not in ctl[0]:
                rep["controls"] = ctl[0]["controls"]
                rep["controls_ok"] = ctl[0]["controls"]["ok"]
            else:
                rep["controls"], rep["controls_ok"] = (ctl[0] if ctl else None), False
        units = [r for r in results if r.get("kind") == "unit"]
        key = lambda u: (u["a"], u["b"], u["rep_index"])  # noqa: E731
        rep["units"] = sorted([u for u in units if u["status"] == "done"], key=key)
        rep["partial"] = sorted([list(key(u)) for u in units if u["status"] == "partial"])
        rep["unit_errors"] = [u for u in units if u["status"] == "error"]
        seen = {key(u) for u in units if u["status"] != "not_started"}
        rep["not_run"] = sorted([[t[1], t[2], t[3]] for t in tasks
                                 if t[0] == "unit" and (t[1], t[2], t[3]) not in seen])
        sig58 = k58_signatures(k58_reports)
        cells = {}
        for a, b, idx in plan:
            n = len(reps[a])
            want = list(range(n)) if idx is None else sorted(i for i in idx if 0 <= i < n)
            mine = [u for u in rep["units"] if (u["a"], u["b"]) == (a, b)]
            done = sorted({u["rep_index"] for u in mine})
            k = "%d,%d" % (a, b)
            sig59 = Counter((u["b_sets"], u["canonical"]) for u in mine)
            c = {"a": a, "b": b, "reps_total": n, "reps_planned": len(want),
                 "reps_done": len(done), "planned_done": done == want,
                 "complete": done == list(range(n)),
                 "b_sets": sum(u["b_sets"] for u in mine),
                 "canonical": sum(u["canonical"] for u in mine),
                 "found": sum(u["found"] for u in mine),
                 "seconds": round(sum(u["seconds"] for u in mine), 2)}
            if k in sig58:
                c["k58_orbits"] = sum(sig58[k].values())
                c["signature_subset_of_k58"] = not (sig59 - sig58[k])
                c["signature_equal_k58"] = sig59 == sig58[k]
            if c["complete"]:
                c["known"] = list(KNOWN[(a, b)])
                c["known_equal"] = (c["b_sets"], c["canonical"]) == KNOWN[(a, b)]
            cells[k] = c
        rep["cells"] = cells
        rep["found_examples"] = [dict(f, a=u["a"], b=u["b"], rep_index=u["rep_index"])
                                 for u in rep["units"] for f in u["found_examples"]]
        rep["check"] = {
            "orbit_counts_ok": all(len(reps[a]) == BURNSIDE[a] for a in reps),
            "found_total": sum(c["found"] for c in cells.values()),
            "complete_cells": sorted(k for k, c in cells.items() if c["complete"]),
            "planned_done_cells": sorted(k for k, c in cells.items() if c["planned_done"]),
            "known_mismatch": sorted(k for k, c in cells.items()
                                     if c["complete"] and not c["known_equal"]),
            "k58_signature_mismatch": sorted(
                k for k, c in cells.items()
                if ("signature_subset_of_k58" in c and not c["signature_subset_of_k58"])
                or (c["complete"] and "signature_equal_k58" in c
                    and not c["signature_equal_k58"])),
            "found_literal_ok": all(f["almost_literal"] and f["literal_size"] == f["total"]
                                    for f in rep["found_examples"])}
    except Exception:
        rep["errors"]["run"] = traceback.format_exc()[-2500:]
    rep["seconds"] = round(time.time() - t_start, 1)
    return rep
