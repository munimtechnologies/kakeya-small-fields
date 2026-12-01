# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 parallel runner: runs indep52.run_rep (unchanged) for many (cell, orbit) work units in
worker processes at lowered CPU priority, for the F_5^3 question with target 44.

Like indep52 it imports nothing from k50/k51.  The parent builds AGL(2,5) explicitly, takes
the orbit representatives from indep52.orbit_reps and computes each one's orbit key (the
smallest bit mask in its orbit, an invariant that does not depend on which representative a
program picks).  A work unit is (a, b, i): first slice = the i-th representative of a-point
sets, second slices of b points.  Only units that finish inside the window are counted; a unit
cut off by the deadline is reported as partial without counts.  The controls (proved minima in
F_3^3 and F_5^2) run as one extra task."""
import hashlib
import multiprocessing as mp
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import indep52 as I  # noqa: E402

Q, M, T = 5, 2, 44
_GEO = None


def indep52_sha256():
    with open(os.path.join(HERE, "indep52.py"), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _lower_priority():
    try:
        if os.name == "nt":
            import ctypes
            k32 = ctypes.windll.kernel32
            k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00004000)  # BELOW_NORMAL
        else:
            os.nice(10)
    except Exception:
        pass


def _init():
    global _GEO
    _lower_priority()
    _GEO = I.Geometry(Q, M)


def _ping(x):
    return x + 1


def run_controls():
    out = {}
    for q, m, t in ((3, 2, 11), (3, 2, 12), (5, 1, 14), (5, 1, 15)):
        r = I.full_search(q, m, t, 60.0)
        out["q%d_m%d_T%d" % (q, m, t)] = {"complete": r["complete"], "best": r["best"],
                                          "literal_ok": r["literal_ok"]}
    ok = (out["q3_m2_T11"]["complete"] and out["q3_m2_T11"]["best"] is None
          and out["q3_m2_T12"]["best"] == 12 and out["q3_m2_T12"]["literal_ok"] is True
          and out["q5_m1_T14"]["complete"] and out["q5_m1_T14"]["best"] is None
          and out["q5_m1_T15"]["best"] == 15 and out["q5_m1_T15"]["literal_ok"] is True)
    return out, bool(ok)


def _work(task):
    """("controls", deadline) or ("unit", a, b, i, A, deadline)."""
    global _GEO
    if _GEO is None:
        _GEO = I.Geometry(Q, M)
    if task[0] == "controls":
        try:
            c, ok = run_controls()
            return {"kind": "controls", "controls": c, "controls_ok": ok, "pid": os.getpid()}
        except Exception:
            return {"kind": "controls", "error": traceback.format_exc()[-2000:]}
    _, a, b, i, A, deadline = task
    rec = {"kind": "unit", "a": a, "b": b, "rep_index": i, "rep": list(A)}
    if time.time() >= deadline - 1.0:
        rec["status"] = "not_started"
        return rec
    dl = I.Deadline(deadline)
    t0 = time.time()
    try:
        r = I.run_rep(_GEO, tuple(A), a, b, T, dl)
        rec["status"] = "done"
        rec["b_sets"] = r["b_sets"]
        rec["canonical"] = r["canonical"]
        rec["found"] = r["found"]
    except I.OutOfTime:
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
        global _GEO
        _GEO = I.Geometry(Q, M)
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


def gate_run(label, plan, unit_seconds=400.0, stop_seconds=430.0, workers=None):
    """plan: list of (a, b, index_list or None).  Returns the report dict (never raises)."""
    t_start = time.time()
    rep = {"label": label, "runner": "k52/par53",
           "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
           "errors": {}, "plan": [[a, b, r] for a, b, r in plan]}
    try:
        rep["indep52_sha256"] = indep52_sha256()
        geo = I.Geometry(Q, M)
        group = geo.affine_group()
        rep["group_order"] = len(group)
        deadline = t_start + unit_seconds
        reps, keys = {}, {}
        t0 = time.time()
        for a in sorted({p[0] for p in plan}):
            reps[a] = I.orbit_reps(geo, a, group, I.Deadline(deadline))
            keys[a] = [I.orbit_key(A, group) for A in reps[a]]
        rep["orbit_reps"] = {str(a): len(R) for a, R in reps.items()}
        rep["orbit_seconds"] = round(time.time() - t0, 2)
        tasks = [("controls", deadline)]
        for a, b, idx in plan:
            R = reps[a]
            ids = range(len(R)) if idx is None else [i for i in idx if 0 <= i < len(R)]
            for i in ids:
                tasks.append(("unit", a, b, i, list(R[i]), deadline))
        w = workers or max(1, min(6, (os.cpu_count() or 2) - 2))
        results, mode, info = run_parallel(tasks, w, t_start + stop_seconds)
        rep["mode"], rep["pool"] = mode, info
        ctl = [r for r in results if r.get("kind") == "controls"]
        if ctl and "error" not in ctl[0]:
            rep["controls"], rep["controls_ok"] = ctl[0]["controls"], ctl[0]["controls_ok"]
        else:
            rep["controls"], rep["controls_ok"] = (ctl[0] if ctl else None), False
        units = [r for r in results if r.get("kind") == "unit"]
        for u in units:
            u["orbit_key"] = keys[u["a"]][u["rep_index"]]
        order = lambda u: (u["a"], u["b"], u["rep_index"])  # noqa: E731
        rep["units"] = sorted([u for u in units if u["status"] == "done"], key=order)
        rep["partial"] = sorted([u for u in units if u["status"] == "partial"], key=order)
        rep["unit_errors"] = [u for u in units if u["status"] == "error"]
        seen = {(u["a"], u["b"], u["rep_index"]) for u in units
                if u["status"] != "not_started"}
        rep["not_run"] = sorted([list(t[1:4]) for t in tasks
                                 if t[0] == "unit" and (t[1], t[2], t[3]) not in seen])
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
                "found": sum(len(u["found"]) for u in mine),
                "seconds": round(sum(u["seconds"] for u in mine), 2)}
        rep["cells"] = cells
    except Exception:
        rep["errors"]["run"] = traceback.format_exc()[-2500:]
    rep["seconds"] = round(time.time() - t_start, 1)
    return rep
