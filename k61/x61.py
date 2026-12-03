# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k61: a second, independent check that F_5^3 has no Kakeya set with 46 points.

k60 (kak60.py, built on kak58.py and the k52 program indep52.py) listed every union of
non-horizontal lines with at most 46 points in the 18 slice-size cells a 46-point Kakeya set
would have to occupy.  In every unit it has finished so far it found no leaf at all, that is
not even an almost Kakeya set with at most 46 points.  If that holds in all 18 cells, the
Case A / Case B split of kak60 is not even needed: the statement below suffices.  k61 checks
that statement with the OTHER program, the main program k50/exact50.py (unchanged; it imports
nothing from k52, k58 or k60), exactly as k59/x59.py did at 45 points.

The statement checked.  For each cell (a, b) of KEPT, each AGL(2,5) orbit representative A of
a-point first slices (exact50.reps_with_zero) and each admissible second slice B of b points
(exact50.enum_B, canonical up to translation by exact50.canonical_translate),
exact50.best_rest(A, B, budget = 46 - a - b, b) decides whether three more slices, each of at
least b points, complete A and B to an almost Kakeya set of at most 46 points.

Why that rules out 46-point Kakeya sets.  Let K be a Kakeya set in F_5^3 with |K| = 46.
Counting ordered pairs of points of K that share a plane, over the 31 families of parallel
planes, gives sum over families of sum_c s_c^2 = 31 * 46 + 6 * 46 * 45 = 13846, so some family
has square sum >= ceil(13846 / 31) = 447.  An affine map sends that family to the planes
t = const; K is then almost Kakeya with 46 points and a slice profile of square sum >= 447.
Listing every 46-point profile by brute force (x59.cells_by_brute_force), the two smallest
slices of such a profile lie in one of the 18 cells KEPT.  exact50's reduction moves the two
smallest slices to t = 0, 1 and normalises S_0 up to AGL(2,5) and S_1 up to translation, with
every later slice at least |S_1|.  So if best_rest never succeeds in a kept cell, no almost
Kakeya set with at most 46 points has such a profile, K cannot exist, and (with k50-k59) every
Kakeya set in F_5^3 has at least 47 points.

Controls (all run by this code): x59's own controls (double count, the 45-point cells, the
exact50 search at the known minima 12 of F_3^3 and 15 of F_5^2, Dvir's set, the literal
Kakeya checker); the 46-point cells and threshold by brute force against exact50's own cell
loop; and full end-to-end sweeps with THIS module's unit code on small spaces: every cell of
F_3^3 at 11 (must find nothing) and 12 (must find 12), every cell of F_5^2 at 14 (nothing) and
15 (15), the Kakeya-kept cells of F_3^3 at 13 (a 13-point Kakeya set exists, so something
must be found) and at 12 (kak60's controls found no leaf there; agreement is required)."""
import hashlib
import multiprocessing as mp
import os
import sys
import time
import traceback
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
K50 = os.path.join(os.path.dirname(HERE), "k50")
K59 = os.path.join(os.path.dirname(HERE), "k59")
for _p in (HERE, K59, K50):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import exact50 as E  # noqa: E402
import x59 as X59  # noqa: E402

Q, M, T = 5, 2, 46
KEPT = [(3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7), (5, 8),
        (5, 9), (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8), (8, 8)]
DROPPED = [(5, 10), (6, 10), (7, 9), (8, 9), (9, 9)]
BURNSIDE = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}
# (admissible second slices, translation classes) per cell: k50-k52, both programs.
KNOWN = {
    (3, 9): (0, 0), (3, 10): (1256, 132),
    (4, 7): (7, 1), (4, 8): (288, 36), (4, 9): (10827, 1203), (4, 10): (157890, 15817),
    (5, 5): (631, 135), (5, 6): (7650, 1275), (5, 7): (47404, 6772),
    (5, 8): (226888, 28361), (5, 9): (980019, 108891),
    (6, 6): (11856, 1976), (6, 7): (150010, 21430), (6, 8): (1212192, 151524),
    (6, 9): (5630130, 625570),
    (7, 7): (1096207, 156601), (7, 8): (6476288, 809536),
    (8, 8): (21939440, 2742430),
}
# Kakeya-kept cells of F_3^3 as kak60's controls computed them (ya-v1).
F33_KEPT = {13: [(2, 5), (3, 3), (3, 4)], 12: [(2, 5), (3, 3)]}
MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def sha256_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ---------------------------------------------------------------- one unit, any space

def run_unit_sp(sp, total, a, b, A, clock, keep=20):
    """First slice A (mask, contains 0), every admissible canonical second slice B of b
    points: does best_rest complete them within total - a - b?"""
    q, m, N = sp.q, sp.m, sp.N
    A_els = E.bits(A)
    need = []
    for u in range(N):
        mk = 0
        for x in A_els:
            mk |= 1 << sp.add[x][u]
        need.append(mk)
    rec = {"A": [list(sp.co[x]) for x in A_els], "b_sets": 0, "canonical": 0, "found": 0,
           "best": None, "found_examples": [], "nodes": 0}
    budget = total - a - b
    n0 = clock.nodes
    for B in E.enum_B(N, b, need, clock):
        rec["b_sets"] += 1
        if not E.canonical_translate(sp, B):
            continue
        rec["canonical"] += 1
        res = E.best_rest(sp, A_els, B, budget, b, clock)
        if res is None:
            continue
        rec["found"] += 1
        tot = a + b + res[0]
        if rec["best"] is None or tot < rec["best"]:
            rec["best"] = tot
        if len(rec["found_examples"]) < keep:
            pts = set((0,) + sp.co[x] for x in A_els)
            pts |= set((1,) + sp.co[x] for x in E.bits(B))
            for i, Mk in enumerate(res[2]):
                pts |= set((i + 2,) + sp.co[x] for x in E.bits(Mk))
            pts = sorted(pts)
            prof = [sum(1 for p in pts if p[0] == t) for t in range(q)]
            rec["found_examples"].append({
                "total": tot, "literal_size": len(pts), "profile": prof,
                "square_sum": sum(s * s for s in prof),
                "almost_literal": E.literal_check(q, m, pts),
                "kakeya_literal": X59.is_kakeya_literal(q, m + 1, pts),
                "points": [list(p) for p in pts]})
    rec["nodes"] = clock.nodes - n0
    return rec


def sweep(q, m, total, cells, seconds):
    """Every orbit of first slices in each given cell, serially (small spaces only)."""
    clock = E.Clock(time.time() + seconds)
    sp = E.Space(q, m)
    gens = sp.gl_generators()
    out = {"q": q, "m": m, "T": total, "cells": [list(c) for c in cells], "complete": False,
           "reps": {}, "units": 0, "b_sets": 0, "canonical": 0, "found": 0, "best": None,
           "examples": []}
    t0 = time.time()
    try:
        reps = {}
        for a, b in cells:
            if a not in reps:
                reps[a] = E.reps_with_zero(sp, a, gens, clock)
                out["reps"][str(a)] = len(reps[a])
            for A in reps[a]:
                r = run_unit_sp(sp, total, a, b, A, clock, keep=2)
                out["units"] += 1
                for k in ("b_sets", "canonical", "found"):
                    out[k] += r[k]
                if r["best"] is not None and (out["best"] is None or r["best"] < out["best"]):
                    out["best"] = r["best"]
                for f in r["found_examples"]:
                    if len(out["examples"]) < 2:
                        out["examples"].append(f)
        out["complete"] = True
    except E.Timeout:
        pass
    out["seconds"] = round(time.time() - t0, 2)
    return out


# ---------------------------------------------------------------- controls

def run_controls():
    t0 = time.time()
    out = {"errors": {}}
    try:
        c59 = X59.run_controls()
        out["x59_controls_ok"] = bool(c59.get("ok"))
        out["x59_controls_errors"] = c59.get("errors")
    except Exception:
        out["errors"]["x59"] = traceback.format_exc()[-2000:]
    try:
        bf = X59.cells_by_brute_force(5, 2, 46)
        loop = X59.cells_exact50_loop(5, 2, 46)
        out["cells46"] = {"thr": bf["thr"], "kept": [list(c) for c in bf["kept"]],
                          "dropped": [list(c) for c in bf["dropped"]],
                          "max_square_sum": bf["max_square_sum"],
                          "exact50_loop": [list(c) for c in loop],
                          "double_count": X59.double_count(5, 3, 46)}
        out["cells46_ok"] = (bf["thr"] == 447 and bf["kept"] == KEPT
                             and bf["dropped"] == sorted(DROPPED)
                             and sorted(loop) == bf["cells_all"]
                             and X59.double_count(5, 3, 46) == 13846)
        k13 = X59.cells_by_brute_force(3, 2, 13)
        k12 = X59.cells_by_brute_force(3, 2, 12)
        out["cells_F3_3"] = {"T13": [list(c) for c in k13["kept"]], "thr13": k13["thr"],
                             "T12": [list(c) for c in k12["kept"]], "thr12": k12["thr"]}
        out["cells_F3_3_ok"] = (k13["kept"] == F33_KEPT[13] and k12["kept"] == F33_KEPT[12])
    except Exception:
        out["errors"]["cells"] = traceback.format_exc()[-2000:]
    try:
        sw = {}
        for name, q, m, tot, cells in (
                ("F3_3_all_T11", 3, 2, 11, X59.cells_exact50_loop(3, 2, 11)),
                ("F3_3_all_T12", 3, 2, 12, X59.cells_exact50_loop(3, 2, 12)),
                ("F5_2_all_T14", 5, 1, 14, X59.cells_exact50_loop(5, 1, 14)),
                ("F5_2_all_T15", 5, 1, 15, X59.cells_exact50_loop(5, 1, 15)),
                ("F3_3_kept_T13", 3, 2, 13, F33_KEPT[13]),
                ("F3_3_kept_T12", 3, 2, 12, F33_KEPT[12])):
            sw[name] = sweep(q, m, tot, cells, 40.0)
        out["sweeps"] = sw

        def clean(r):
            return r["complete"] and r["found"] == 0

        def hit(r, best):
            return (r["complete"] and r["found"] > 0 and r["best"] == best
                    and len(r["examples"]) > 0
                    and all(f["almost_literal"] and f["literal_size"] == f["total"]
                            for f in r["examples"]))
        out["sweeps_ok"] = (clean(sw["F3_3_all_T11"]) and hit(sw["F3_3_all_T12"], 12)
                            and clean(sw["F5_2_all_T14"]) and hit(sw["F5_2_all_T15"], 15)
                            and sw["F3_3_kept_T13"]["complete"]
                            and sw["F3_3_kept_T13"]["found"] > 0
                            and all(f["almost_literal"] and f["literal_size"] == f["total"]
                                    for f in sw["F3_3_kept_T13"]["examples"])
                            and clean(sw["F3_3_kept_T12"]))
    except Exception:
        out["errors"]["sweeps"] = traceback.format_exc()[-2000:]
    try:
        sp = E.Space(5, 2)
        S = E.dvir_slices(sp)
        r28 = E.best_rest(sp, E.bits(S[0]), S[1], 28, 9, E.Clock(time.time() + 60))
        out["dvir_budget28"] = None if r28 is None else r28[0]
        out["dvir_ok"] = out["dvir_budget28"] == 27
    except Exception:
        out["errors"]["dvir"] = traceback.format_exc()[-2000:]
    out["ok"] = bool(not out["errors"] and out.get("x59_controls_ok") and out.get("cells46_ok")
                     and out.get("cells_F3_3_ok") and out.get("sweeps_ok")
                     and out.get("dvir_ok"))
    out["seconds"] = round(time.time() - t0, 2)
    return out


# ---------------------------------------------------------------- the search units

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
        out.update(run_unit_sp(_space(), T, a, b, A, E.Clock(deadline)))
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


def k60_signatures(k60_reports):
    """Per cell: the multiset of (b_sets, canonical) over kak60's finished units, and the set
    of orbit indices it finished.  Both numbers are invariant on an AGL(2,5) orbit of first
    slices, so a cell's multiset must agree with k61's though the representatives differ."""
    sig, done = {}, {}
    for rep in k60_reports:
        for u in rep.get("units", []):
            if u.get("status") == "done":
                k = "%d,%d" % (u["a"], u["b"])
                sig.setdefault(k, Counter())[(u["b_sets"], u["canonical"])] += 1
                done.setdefault(k, set()).add(u["rep_index"])
    return sig, done


def gate_run(label, plan, controls=True, unit_seconds=420.0, stop_seconds=450.0,
             workers=None, k60_reports=()):
    """plan: list of (a, b, index_list or None).  Never raises; returns the report."""
    t_start = time.time()
    rep = {"label": label, "runner": "k61/x61", "made_with": MADE, "q": Q, "m": M, "T": T,
           "errors": {}, "plan": [[a, b, r] for a, b, r in plan]}
    try:
        rep["exact50_sha256"] = sha256_of(os.path.join(K50, "exact50.py"))
        rep["x59_sha256"] = sha256_of(os.path.join(K59, "x59.py"))
        rep["x61_sha256"] = sha256_of(os.path.abspath(__file__))
        deadline = t_start + unit_seconds
        t0 = time.time()
        sp = _space()
        gens = sp.gl_generators()
        reps = {a: E.reps_with_zero(sp, a, gens, E.Clock(deadline))
                for a in sorted({p[0] for p in plan})}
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
        sig60, done60 = k60_signatures(k60_reports)
        cells = {}
        for a, b, idx in plan:
            n = len(reps[a])
            want = list(range(n)) if idx is None else sorted(i for i in idx if 0 <= i < n)
            mine = [u for u in rep["units"] if (u["a"], u["b"]) == (a, b)]
            done = sorted({u["rep_index"] for u in mine})
            k = "%d,%d" % (a, b)
            sig61 = Counter((u["b_sets"], u["canonical"]) for u in mine)
            c = {"a": a, "b": b, "reps_total": n, "reps_planned": len(want),
                 "reps_done": len(done), "planned_done": done == want,
                 "complete": done == list(range(n)),
                 "b_sets": sum(u["b_sets"] for u in mine),
                 "canonical": sum(u["canonical"] for u in mine),
                 "found": sum(u["found"] for u in mine),
                 "seconds": round(sum(u["seconds"] for u in mine), 2)}
            k60_complete = len(done60.get(k, ())) == BURNSIDE[a]
            c["k60_orbits_done"] = len(done60.get(k, ()))
            c["k60_complete"] = k60_complete
            if k60_complete:
                c["signature_subset_of_k60"] = not (sig61 - sig60[k])
                c["signature_equal_k60"] = sig61 == sig60[k]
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
            "k60_signature_mismatch": sorted(
                k for k, c in cells.items()
                if ("signature_subset_of_k60" in c and not c["signature_subset_of_k60"])
                or (c["complete"] and "signature_equal_k60" in c
                    and not c["signature_equal_k60"])),
            "found_literal_ok": all(f["almost_literal"] and f["literal_size"] == f["total"]
                                    for f in rep["found_examples"])}
    except Exception:
        rep["errors"]["run"] = traceback.format_exc()[-2500:]
    rep["seconds"] = round(time.time() - t_start, 1)
    return rep
