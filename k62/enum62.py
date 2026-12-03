# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k62: every completion of the one orbit where the second program finds 46-point sets.

Context.  K(5,3) is the least size of a Kakeya set in F_5^3.  46 <= K(5,3) <= 53 (k58/k59,
release v1.55.0; AlphaEvolve arXiv:2511.02864).  Two programs ask whether 46 is attained.
The first, k60/kak60.py, lists every union of lines in the 18 "kept" slice-size cells and
tests each; it found 16 leaves in total, all in orbit 89 of cell (8,8), all with 46 points,
none Kakeya.  The second, k61/x61.py, runs the main program k50/exact50.py: for each first
slice A and second slice B, exact50.best_rest DECIDES whether a completion with at most 46
points exists, and returns one smallest completion.  In orbit 89 of (8,8) it finds that one
translation class of B completes, with 46 points and no fewer.  A decision procedure cannot
say whether one of the completions there is Kakeya, so this module lists all of them, with
exact50's own primitives (it imports nothing from k52, k58 or k60).

The argument with the second program alone (assuming x61 complete in all 18 kept cells, with
completions only in that one class, at 46 points):
(1) No almost Kakeya set with at most 45 points has its two smallest slice sizes in a kept
    cell.  Such a set U is "tight" (a union of lines inside it is almost Kakeya, so has at
    least 45 points by k50-k53, so is U), so best_rest, which follows U's own lines through
    its shortcut and bound, would return a completion of at most 45 points for U's normalised
    (A, B); x61 never does.
(2) Let K be a Kakeya set with 46 points.  In a plane family whose square sum is >= 447
    (the double count, x59/x61), normalise as exact50 does: slices 0 and 1 are the two
    smallest, sizes (a, b) in a kept cell, every other slice has >= b points.  A union U of
    one line of K per non-horizontal direction is almost Kakeya, inside K, with 45 or 46
    points.  If 45, U's slices are K's with one point removed, so U's two smallest sizes are
    (a, b), (a - 1, b) or (a, b - 1), sorted.  The dropped cells (5,10), (6,10), (7,9),
    (8,9), (9,9) plus one in either coordinate give (6,10), (5,11), (7,10), (6,11), (8,9),
    (7,10), (9,9), (8,10), (9,10): each dropped or infeasible for 46 points (infeasible:
    a + 4 b > 46).  So U would lie in a kept cell, against (1).  Hence K is tight.
(3) K is itself an almost Kakeya set of 46 points in a kept cell, so best_rest completes K's
    normalised (A, B): A is orbit 89 of (8,8) and B the one class x61 found.
(4) all_rest() below is best_rest with the threshold fixed at budget + 1 (never lowered) and
    every leaf kept.  Follow K's lines: where some candidate adds no new point, the shortcut
    takes one whose points already lie in the union, hence in K; elsewhere every candidate is
    branched, K's among them.  The union reached is a union of lines of K, which by (2) is K;
    K's later slices have >= b points, so the bound never cuts this path.  So K is a leaf.
(5) If no leaf of orbit 89 is Kakeya, no 46-point Kakeya set exists: K(5,3) >= 47.

So run_part() lists the leaves of every translation class of second slices in orbit 89
(split into parts by class index), and each leaf is tested literally: almost Kakeya, Kakeya
(all 31 directions, x59.is_kakeya_literal), slice profile and its square sum, and the largest
plane-family square sum over all 31 families.

Controls (run by this code): on F_3^3 at 11 and 12 and F_5^2 at 14 and 15, over every cell,
orbit and class: all_rest has a leaf iff best_rest succeeds; best_rest's completion is one of
the leaves; no leaf whose later slices all have >= b points is smaller than best_rest's; every
leaf is literally almost Kakeya with the claimed size; the least leaf is 12 resp. 15 (the known
minima) and nothing exists at 11 resp. 14.  On F_5^3: from Dvir's first two slices, Dvir's own
last three slices must be among the leaves at budget 27, every leaf is almost Kakeya, none is
Kakeya (k58/k59); the literal Kakeya checker accepts the full space and the space minus a
point and rejects Dvir's set."""
import hashlib
import json
import multiprocessing as mp
import os
import sys
import time
import traceback
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
K50 = os.path.join(ROOT, "k50")
K59 = os.path.join(ROOT, "k59")
for _p in (HERE, K59, K50):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import exact50 as E  # noqa: E402
import x59 as X59  # noqa: E402

Q, M, T = 5, 2, 46
CELL = (8, 8)
ORBIT = 89
# exact50.reps_with_zero(Space(5, 2), 8, gl_generators())[89]; the same set is kak60's rep 89
# (k60/results/yn-v1.json) and x61's (k61/results/zf-v1.json, found example, slice t = 0).
A89 = [0, 1, 2, 5, 6, 7, 15, 17]
KNOWN89 = (184208, 23026)  # (admissible second slices, translation classes): kak60 and x61
THR = 447
MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def sha256_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ---------------------------------------------------------------- the enumeration

def all_rest(sp, A_els, B, budget, b, clock, cap=5000):
    """Every leaf of exact50.best_rest's search tree with the threshold held at budget + 1.
    Returns {"paths": leaves reached (with repeats), "leaves": {masks tuple: rest size},
    "overflow": more than cap distinct leaves}.  Same candidates, order, bound and shortcut
    as best_rest; only the threshold never drops and no leaf is discarded."""
    q, N = sp.q, sp.N
    ts = list(range(2, q))
    nt = len(ts)
    add, smul = sp.add, sp.smul
    cand = []
    for u in range(N):
        lst = []
        for x in A_els:
            if (B >> add[x][u]) & 1:
                lst.append((x, tuple(1 << add[x][smul[t][u]] for t in ts)))
        if not lst:
            return {"paths": 0, "leaves": {}, "overflow": False}
        cand.append(lst)
    F = [[0] * N for _ in ts]
    for u in range(N):
        for x, pts in cand[u]:
            for i in range(nt):
                F[i][u] |= pts[i]
    order = sorted(range(N), key=lambda u: len(cand[u]))
    limit = budget + 1
    leaves = {}
    st = {"paths": 0, "overflow": False}

    def lower(masks, cnts, k):
        tot = 0
        for i in range(nt):
            Mk = masks[i]
            Fi = F[i]
            used = c = 0
            for j in range(k, N):
                f = Fi[order[j]]
                if not f & Mk and not f & used:
                    used |= f
                    c += 1
            v = cnts[i] + c
            tot += v if v > b else b
        return tot

    def go(k, masks, cnts):
        clock.tick()
        if lower(masks, cnts, k) >= limit:
            return
        if k == N:
            st["paths"] += 1
            key = tuple(masks)
            if key not in leaves:
                if len(leaves) >= cap:
                    st["overflow"] = True
                else:
                    leaves[key] = sum(E.popcount(x) for x in masks)
            return
        u = order[k]
        opts = []
        for x, pts in cand[u]:
            new = 0
            for i in range(nt):
                if not pts[i] & masks[i]:
                    new += 1
            opts.append((new, x, pts))
        opts.sort(key=lambda o: o[0])
        if opts[0][0] == 0:
            opts = opts[:1]
        for new, x, pts in opts:
            nm, nc = [], []
            for i in range(nt):
                nm.append(masks[i] | pts[i])
                nc.append(cnts[i] + (0 if pts[i] & masks[i] else 1))
            go(k + 1, nm, nc)

    go(0, [0] * nt, [0] * nt)
    return {"paths": st["paths"], "leaves": leaves, "overflow": st["overflow"]}


def leaf_points(sp, A_els, B, masks):
    pts = set((0,) + sp.co[x] for x in A_els)
    pts |= set((1,) + sp.co[x] for x in E.bits(B))
    for i, Mk in enumerate(masks):
        pts |= set((i + 2,) + sp.co[x] for x in E.bits(Mk))
    return sorted(pts)


def describe(sp, A_els, B, masks, rest):
    q, m = sp.q, sp.m
    pts = leaf_points(sp, A_els, B, masks)
    prof = [sum(1 for p in pts if p[0] == t) for t in range(q)]
    b = E.popcount(B)
    return {"total": len(A_els) + b + rest, "literal_size": len(pts), "profile": prof,
            "square_sum": sum(s * s for s in prof),
            "later_slices_at_least_b": min(prof[2:]) >= b,
            "almost_literal": E.literal_check(q, m, pts),
            "kakeya_literal": X59.is_kakeya_literal(q, m + 1, pts),
            "max_family_square_sum": max(X59.plane_square_sums(q, m + 1, pts)),
            "points": [list(p) for p in pts]}


def _need(sp, A_els):
    out = []
    for u in range(sp.N):
        mk = 0
        for x in A_els:
            mk |= 1 << sp.add[x][u]
        out.append(mk)
    return out


def run_part(sp, A, b, budget, j, W, clock, cap=5000):
    """Classes c = j, j + W, j + 2W, ... (in exact50.enum_B order) of second slices for the
    first slice A: every leaf of each."""
    A_els = E.bits(A)
    rec = {"part": j, "parts": W, "b_sets": 0, "canonical": 0, "mine": 0, "paths": 0,
           "classes_with_leaves": [], "nodes": 0, "overflow": False}
    n0 = clock.nodes
    for B in E.enum_B(sp.N, b, _need(sp, A_els), clock):
        rec["b_sets"] += 1
        if not E.canonical_translate(sp, B):
            continue
        c = rec["canonical"]
        rec["canonical"] += 1
        if c % W != j:
            continue
        rec["mine"] += 1
        res = all_rest(sp, A_els, B, budget, b, clock, cap)
        rec["paths"] += res["paths"]
        if res["overflow"]:
            rec["overflow"] = True
        if res["leaves"]:
            br = E.best_rest(sp, A_els, B, budget, b, E.Clock(clock.deadline))
            leaves = [describe(sp, A_els, B, list(k), r)
                      for k, r in sorted(res["leaves"].items(), key=lambda kv: (kv[1], kv[0]))]
            rec["classes_with_leaves"].append({
                "class_index": c, "B": [list(sp.co[x]) for x in E.bits(B)],
                "paths": res["paths"], "overflow": res["overflow"],
                "best_rest_total": None if br is None else len(A_els) + b + br[0],
                "best_rest_masks_among_leaves": br is not None and tuple(br[2]) in res["leaves"],
                "leaves": leaves})
    rec["nodes"] = clock.nodes - n0
    return rec


# ---------------------------------------------------------------- controls

def control_small(deadline):
    out = {}
    for name, q, m, tot, expect in (("F3_3_T11", 3, 2, 11, None), ("F3_3_T12", 3, 2, 12, 12),
                                    ("F5_2_T14", 5, 1, 14, None), ("F5_2_T15", 5, 1, 15, 15)):
        r = {"q": q, "m": m, "T": tot, "pairs": 0, "pairs_found": 0, "leaves": 0, "paths": 0,
             "agree": True, "best_in_leaves": True, "proper_not_below_best": True,
             "literal_ok": True, "overflow": False, "min_total": None, "complete": False,
             "mismatch": []}
        t0 = time.time()
        try:
            clock = E.Clock(deadline)
            sp = E.Space(q, m)
            gens = sp.gl_generators()
            reps = {}
            for a, b in X59.cells_exact50_loop(q, m, tot):
                if a not in reps:
                    reps[a] = E.reps_with_zero(sp, a, gens, clock)
                for A in reps[a]:
                    A_els = E.bits(A)
                    for B in E.enum_B(sp.N, b, _need(sp, A_els), clock):
                        if not E.canonical_translate(sp, B):
                            continue
                        r["pairs"] += 1
                        budget = tot - a - b
                        L = all_rest(sp, A_els, B, budget, b, clock)
                        R = E.best_rest(sp, A_els, B, budget, b, clock)
                        r["paths"] += L["paths"]
                        r["leaves"] += len(L["leaves"])
                        if L["overflow"]:
                            r["overflow"] = True
                        if bool(L["leaves"]) != (R is not None):
                            r["agree"] = False
                            if len(r["mismatch"]) < 5:
                                r["mismatch"].append([a, b, A, B])
                        if R is not None:
                            r["pairs_found"] += 1
                            if tuple(R[2]) not in L["leaves"]:
                                r["best_in_leaves"] = False
                            for k, rest in L["leaves"].items():
                                if all(E.popcount(x) >= b for x in k) and rest < R[0]:
                                    r["proper_not_below_best"] = False
                        for k, rest in L["leaves"].items():
                            pts = leaf_points(sp, A_els, B, k)
                            if len(pts) != a + b + rest or not E.literal_check(q, m, pts):
                                r["literal_ok"] = False
                            if r["min_total"] is None or a + b + rest < r["min_total"]:
                                r["min_total"] = a + b + rest
            r["complete"] = True
        except E.Timeout:
            pass
        r["seconds"] = round(time.time() - t0, 2)
        r["ok"] = bool(r["complete"] and r["agree"] and r["best_in_leaves"]
                       and r["proper_not_below_best"] and r["literal_ok"] and not r["overflow"]
                       and ((r["leaves"] == 0 and r["pairs_found"] == 0) if expect is None
                            else (r["min_total"] == expect and r["pairs_found"] > 0)))
        out[name] = r
    out["ok"] = all(v["ok"] for v in out.values() if isinstance(v, dict))
    return out


def control_dvir(deadline):
    out = {"complete": False}
    t0 = time.time()
    try:
        sp = E.Space(5, 2)
        S = E.dvir_slices(sp)
        A_els = E.bits(S[0])
        dv = leaf_points(sp, A_els, S[1], S[2:])
        out["dvir_size"] = len(dv)
        out["dvir_profile"] = [E.popcount(x) for x in S]
        out["full_space_kakeya"] = X59.is_kakeya_literal(
            5, 3, [(t,) + c for t in range(5) for c in sp.co])
        out["minus_point_kakeya"] = X59.is_kakeya_literal(
            5, 3, [(t,) + c for t in range(5) for c in sp.co if (t,) + c != (0, 0, 0)])
        out["dvir_kakeya"] = X59.is_kakeya_literal(5, 3, dv)
        out["dvir_almost"] = E.literal_check(5, 2, dv)
        L = all_rest(sp, A_els, S[1], 27, 9, E.Clock(deadline), cap=20000)
        out["complete"] = True
        out["paths"], out["leaves"], out["overflow"] = L["paths"], len(L["leaves"]), L["overflow"]
        out["by_total"] = {str(45 - 27 + r): n for r, n in sorted(Counter(L["leaves"].values()).items())}
        out["dvir_is_leaf"] = tuple(S[2:]) in L["leaves"]
        lit, kak, chk = True, 0, 0
        for k, rest in L["leaves"].items():
            if time.time() > deadline:
                break
            pts = leaf_points(sp, A_els, S[1], k)
            chk += 1
            if len(pts) != 18 + rest or not E.literal_check(5, 2, pts):
                lit = False
            if X59.is_kakeya_literal(5, 3, pts):
                kak += 1
        out["leaves_checked"], out["literal_ok"], out["kakeya_leaves"] = chk, lit, kak
    except E.Timeout:
        pass
    except Exception:
        out["error"] = traceback.format_exc()[-1500:]
    out["seconds"] = round(time.time() - t0, 2)
    out["ok"] = bool(out["complete"] and "error" not in out and out.get("dvir_is_leaf")
                     and out.get("literal_ok") and out.get("kakeya_leaves") == 0
                     and out.get("leaves_checked") == out.get("leaves")
                     and not out.get("overflow") and out.get("full_space_kakeya")
                     and out.get("minus_point_kakeya") and out.get("dvir_kakeya") is False
                     and out.get("dvir_almost") and out.get("dvir_size") == 45)
    return out


# ---------------------------------------------------------------- parallel driver

_SP = {}


def _space():
    if "sp" not in _SP:
        _SP["sp"] = E.Space(Q, M)
    return _SP["sp"]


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
    kind = task[0]
    out = {"kind": kind}
    t0 = time.time()
    try:
        if kind == "small":
            out["result"] = control_small(task[1])
            out["status"] = "done"
        elif kind == "dvir":
            out["result"] = control_dvir(task[1])
            out["status"] = "done"
        else:
            _, A, b, budget, j, W, deadline = task
            out.update(run_part(_space(), A, b, budget, j, W, E.Clock(deadline)))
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


def _load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except Exception:
        return None


def other_programs():
    """What kak60 (yn-v1) and x61 (zf-v1) recorded for orbit 89 of (8,8), if present."""
    out = {}
    yn = _load(os.path.join(ROOT, "k60", "results", "yn-v1.json"))
    if yn:
        for u in yn.get("units", []):
            if (u.get("a"), u.get("b"), u.get("rep_index")) == (8, 8, ORBIT):
                out["kak60"] = {"rep": u.get("rep"), "b_sets": u.get("b_sets"),
                                "canonical": u.get("canonical"), "leaves": u.get("leaves"),
                                "by_total": u.get("by_total"),
                                "caseA_kakeya": u.get("caseA_kakeya"),
                                "profile_pass": u.get("profile_pass")}
    zf = _load(os.path.join(ROOT, "k61", "results", "zf-v1.json"))
    if zf:
        for u in zf.get("units", []):
            if (u.get("a"), u.get("b"), u.get("rep_index")) == (8, 8, ORBIT):
                out["x61"] = {"b_sets": u.get("b_sets"), "canonical": u.get("canonical"),
                              "found": u.get("found"), "best": u.get("best"),
                              "A": u.get("A")}
    return out


def gate_run(label, parts=4, unit_seconds=420.0, stop_seconds=450.0, control_seconds=200.0,
             workers=None):
    """Never raises; returns the report."""
    t_start = time.time()
    rep = {"label": label, "runner": "k62/enum62", "made_with": MADE, "q": Q, "m": M, "T": T,
           "cell": list(CELL), "orbit": ORBIT, "errors": {}}
    try:
        rep["exact50_sha256"] = sha256_of(os.path.join(K50, "exact50.py"))
        rep["x59_sha256"] = sha256_of(os.path.join(K59, "x59.py"))
        rep["enum62_sha256"] = sha256_of(os.path.abspath(__file__))
        sp = _space()
        deadline = t_start + unit_seconds
        t0 = time.time()
        reps = E.reps_with_zero(sp, CELL[0], sp.gl_generators(), E.Clock(deadline))
        rep["orbit_reps"] = len(reps)
        rep["orbit_seconds"] = round(time.time() - t0, 2)
        A = reps[ORBIT]
        rep["A"] = E.bits(A)
        rep["A_coords"] = [list(sp.co[x]) for x in E.bits(A)]
        rep["A_matches"] = E.bits(A) == A89
        a, b = CELL
        budget = T - a - b
        tasks = [("small", t_start + control_seconds), ("dvir", t_start + control_seconds)]
        tasks += [("part", A, b, budget, j, parts, deadline) for j in range(parts)]
        w = workers or max(1, min(6, (os.cpu_count() or 2) - 2))
        results, mode, info = run_parallel(tasks, w, t_start + stop_seconds)
        rep["mode"], rep["pool"] = mode, info
        ctl = {r["kind"]: r for r in results if r["kind"] in ("small", "dvir")}
        rep["controls"] = {k: (v.get("result") if v.get("status") == "done" else v)
                           for k, v in ctl.items()}
        rep["controls_ok"] = bool(len(ctl) == 2 and all(
            v.get("status") == "done" and v["result"].get("ok") for v in ctl.values()))
        prt = sorted([r for r in results if r["kind"] == "part"],
                     key=lambda r: r.get("part", -1))
        rep["parts"] = [{k: v for k, v in r.items() if k != "classes_with_leaves"} for r in prt]
        done = [r for r in prt if r.get("status") == "done"]
        rep["unit_errors"] = [r for r in prt if r.get("status") == "error"]
        complete = (len(done) == parts and sorted(r["part"] for r in done) == list(range(parts)))
        classes = sorted([c for r in done for c in r["classes_with_leaves"]],
                         key=lambda c: c["class_index"])
        leaves = [lf for c in classes for lf in c["leaves"]]
        by_total = Counter(lf["total"] for lf in leaves)
        s = {"complete": complete,
             "b_sets_each_part": sorted({r["b_sets"] for r in done}),
             "canonical_each_part": sorted({r["canonical"] for r in done}),
             "classes_searched": sum(r["mine"] for r in done),
             "counts_ok": bool(complete and all(
                 (r["b_sets"], r["canonical"]) == KNOWN89 for r in done)
                 and sum(r["mine"] for r in done) == KNOWN89[1]),
             "classes_with_leaves": len(classes),
             "class_indices_with_leaves": [c["class_index"] for c in classes],
             "leaves": len(leaves),
             "leaf_paths": sum(r["paths"] for r in done),
             "overflow": any(r.get("overflow") for r in done),
             "by_total": {str(k): v for k, v in sorted(by_total.items())},
             "min_total": min(by_total) if by_total else None,
             "almost_ok": all(lf["almost_literal"] and lf["literal_size"] == lf["total"]
                              for lf in leaves),
             "later_slices_at_least_b_all": all(lf["later_slices_at_least_b"] for lf in leaves),
             "kakeya_leaves": sum(1 for lf in leaves if lf["kakeya_literal"]),
             "profile_pass": sum(1 for lf in leaves if lf["square_sum"] >= THR),
             "profiles_sorted": {",".join(map(str, p)): n for p, n in sorted(
                 Counter(tuple(sorted(lf["profile"])) for lf in leaves).items())},
             "max_family_square_sum": max((lf["max_family_square_sum"] for lf in leaves),
                                          default=None),
             "best_rest_agrees": all(
                 c["best_rest_total"] == min(lf["total"] for lf in c["leaves"])
                 and c["best_rest_masks_among_leaves"] for c in classes),
             "nodes": sum(r["nodes"] for r in done)}
        rep["summary"] = s
        rep["classes"] = classes
        rep["other_programs"] = other_programs()
        k6 = rep["other_programs"].get("kak60") or {}
        x6 = rep["other_programs"].get("x61") or {}
        rep["agreement"] = {
            "counts_equal_kak60": (k6.get("b_sets"), k6.get("canonical")) == KNOWN89,
            "counts_equal_x61": (x6.get("b_sets"), x6.get("canonical")) == KNOWN89,
            "classes_equal_x61_found": x6.get("found") == len(classes),
            "min_equal_x61_best": x6.get("best") == s["min_total"],
            "leaves_equal_kak60": k6.get("leaves") == len(leaves),
            "by_total_equal_kak60": k6.get("by_total") == s["by_total"]}
        rep["statement"] = (
            "orbit 89 of cell (8,8): every completion listed; none is Kakeya"
            if (complete and rep["controls_ok"] and rep["A_matches"] and s["counts_ok"]
                and not s["overflow"] and s["almost_ok"] and s["kakeya_leaves"] == 0)
            else "not established by this run")
    except Exception:
        rep["errors"]["run"] = traceback.format_exc()[-2500:]
    rep["seconds"] = round(time.time() - t_start, 1)
    return rep


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="k62: list every completion of orbit 89 of (8,8)")
    ap.add_argument("--label", default="local")
    ap.add_argument("--out", default=".")
    ap.add_argument("--seconds", type=float, default=3600.0)
    ap.add_argument("--workers", type=int, default=0)
    ns = ap.parse_args()
    r = gate_run(ns.label, unit_seconds=ns.seconds, stop_seconds=ns.seconds + 30,
                 control_seconds=min(ns.seconds, 600.0), workers=ns.workers or None)
    os.makedirs(ns.out, exist_ok=True)
    with open(os.path.join(ns.out, ns.label + ".json"), "w") as fh:
        json.dump(r, fh, indent=1)
    print(r.get("statement"), r.get("summary", {}).get("by_total"), r.get("errors"))
