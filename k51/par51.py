# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51 parallel runner: the same work units as driver51 (exact50's inner loop for one
(smallest slice a, second slice b, orbit representative i)), run by W worker processes.

The parent computes the orbit representatives once (exact50.reps_with_zero, deterministic
order) and sends each worker the representative's bit mask, so every worker runs
driver51.run_unit on exactly the same A as a serial run would.  Workers lower their own CPU
priority (Windows: BELOW_NORMAL_PRIORITY_CLASS; elsewhere: nice 10) so they only use spare
cycles.  Every unit carries an absolute deadline; a unit cut off by it is reported as
partial and does not count as done.  If worker processes cannot be started, the same tasks
run serially in this process (mode "serial")."""
import multiprocessing as mp
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import driver51 as D  # noqa: E402

_SP = None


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
    global _SP
    _lower_priority()
    _SP = D.E.Space(D.Q, D.M)


def _ping(x):
    return x + 1


def _work(task):
    """task = ("unit", a, b, i, A, reps_total, deadline) or ("controls", deadline)."""
    global _SP
    if _SP is None:
        _SP = D.E.Space(D.Q, D.M)
    if task[0] == "controls":
        try:
            c, ok = D.controls()
            return {"kind": "controls", "controls": c, "controls_ok": ok, "pid": os.getpid()}
        except Exception:
            return {"kind": "controls", "error": traceback.format_exc()[-2000:]}
    _, a, b, i, A, reps_total, deadline = task
    rec = {"kind": "unit", "a": a, "b": b, "rep": i, "A": A, "reps_total": reps_total}
    if time.time() >= deadline - 1.0:
        rec["status"] = "not_started"
        return rec
    st = {"b_sets": 0, "canonical": 0, "searched_nodes": 0, "found": []}
    clock = D.E.Clock(deadline)
    t0 = time.time()
    try:
        D.run_unit(_SP, A, a, b, clock, st)
        rec["status"] = "done"
    except D.E.Timeout:
        rec["status"] = "partial"
    except Exception:
        rec["status"] = "error"
        rec["error"] = traceback.format_exc()[-2000:]
    rec.update(st)
    rec["seconds"] = round(time.time() - t0, 2)
    rec["pid"] = os.getpid()
    return rec


def make_tasks(plan, reps, deadline):
    """plan: list of (a, b, rep_list or None).  Returns unit tasks in plan order."""
    tasks = []
    for a, b, rep_list in plan:
        R = reps.get(a)
        idx = list(range(len(R))) if rep_list is None else [i for i in rep_list
                                                             if 0 <= i < len(R)]
        for i in idx:
            tasks.append(("unit", a, b, i, R[i], len(R), deadline))
    return tasks


def run_parallel(tasks, workers, hard_stop):
    """Runs tasks; returns (results, mode, info).  hard_stop: absolute time after which the
    pool is terminated whatever happens (results gathered so far are kept)."""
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
        mode = "serial"
        _init_serial()
        for t in tasks:
            if time.time() >= hard_stop:
                break
            results.append(_work(t))
        return results, mode, info
    mode = "parallel"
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
    return results, mode, info


def _init_serial():
    global _SP
    _SP = D.E.Space(D.Q, D.M)


def default_workers():
    n = os.cpu_count() or 2
    return max(1, min(6, n - 2))


K50_66 = (11856, 1976)  # cell (6,6): b_sets, canonical, as recorded by exact50.search at k50


def gate_run(label, plan, unit_seconds=465.0, stop_seconds=500.0, workers=None):
    """One timed gate batch.  Runs the controls and the 27 units of cell (6,6) (whose summed
    counts must equal k50's) together with the plan's units, in parallel.  Returns the report
    dict (the caller writes it before asserting)."""
    t_start = time.time()
    rep = {"label": label, "made_with": "AI agents working in MV2's name; not checked by a "
           "human mathematician", "errors": {}, "plan": [[a, b, r] for a, b, r in plan]}
    try:
        rep["exact50_sha256"] = D.exact50_sha256()
        reps = D.Reps(D.E.Space(D.Q, D.M))
        for a in sorted({6} | {p[0] for p in plan}):
            reps.get(a)
        rep["reps_info"] = {str(k): v for k, v in reps.info.items()}
        deadline = t_start + unit_seconds
        tasks = [("controls", deadline)] + make_tasks([(6, 6, None)] + list(plan), reps,
                                                       deadline)
        w = workers or default_workers()
        results, mode, info = run_parallel(tasks, w, t_start + stop_seconds)
        rep["mode"], rep["pool"] = mode, info
        units = [r for r in results if r.get("kind") == "unit"]
        ctl = [r for r in results if r.get("kind") == "controls"]
        if ctl and "error" not in ctl[0]:
            rep["controls"], rep["controls_ok"] = ctl[0]["controls"], ctl[0]["controls_ok"]
        else:
            rep["controls"], rep["controls_ok"] = (ctl[0] if ctl else None), False
        u66 = [u for u in units if (u["a"], u["b"]) == (6, 6) and u["status"] == "done"]
        rep["reproduction"] = {"6,6": {
            "units": len(u66), "b_sets": sum(u["b_sets"] for u in u66),
            "canonical": sum(u["canonical"] for u in u66),
            "found": sum(len(u["found"]) for u in u66),
            "k50_b_sets": K50_66[0], "k50_canonical": K50_66[1]}}
        key = lambda u: (u["a"], u["b"], u["rep"])  # noqa: E731
        work = [u for u in units if (u["a"], u["b"]) != (6, 6)]
        rep["units"] = sorted([u for u in work if u["status"] == "done"], key=key)
        rep["partial"] = sorted([u for u in work if u["status"] == "partial"], key=key)
        rep["unit_errors"] = [u for u in units if u["status"] == "error"]
        seen = {key(u) for u in units}
        rep["not_run"] = sorted([list(t[1:4]) for t in tasks
                                 if t[0] == "unit" and tuple(t[1:4]) not in seen
                                 and (t[1], t[2]) != (6, 6)])
        rep["not_run"] += sorted([list(key(u)) for u in units if u["status"] == "not_started"
                                  and (u["a"], u["b"]) != (6, 6)])
        rep["not_run"].sort()
        cells = {}
        for u in rep["units"]:
            c = cells.setdefault("%d,%d" % (u["a"], u["b"]), {"done": 0, "seconds": 0.0})
            c["done"] += 1
            c["seconds"] = round(c["seconds"] + u["seconds"], 2)
        rep["cells_summary"] = cells
    except Exception:
        rep["errors"]["run"] = traceback.format_exc()[-2500:]
    rep["seconds"] = round(time.time() - t_start, 1)
    return rep
