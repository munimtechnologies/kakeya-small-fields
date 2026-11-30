# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51 split runner: like par51, but a work unit (a, b, i) can be cut into K sub-units.

Sub-unit (a, b, i, k, K) walks exactly the same enumeration as driver51.run_unit (exact50's
enum_B and canonical_translate, unchanged) and counts every admissible and every canonical
second slice, but runs exact50.best_rest only on the canonical slices whose position c in
that enumeration has c % K == k.  So the K sub-units of a unit share the work of the slow
completion step, each repeats only the cheap enumeration, and

  * every sub-unit of a unit must report the same b_sets and canonical totals, and
  * their 'mine' counts must add up to canonical;

a unit counts as finished only when all K sub-units finished and pass both checks.  With
K = 1 a sub-unit is exactly driver51.run_unit.  Each batch also runs cell (6,6) split with
K = 2, whose summed counts must equal k50's 11856 / 1976."""
import multiprocessing as mp
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import driver51 as D  # noqa: E402

E = D.E
_SP = None
K50_66 = (11856, 1976)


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
    _SP = E.Space(D.Q, D.M)


def _ping(x):
    return x + 1


def run_subunit(sp, A, a, b, k, K, clock, st):
    A_els = E.bits(A)
    need = []
    for u in range(sp.N):
        mk = 0
        for x in A_els:
            mk |= 1 << sp.add[x][u]
        need.append(mk)
    budget = D.T - a - b
    for B in E.enum_B(sp.N, b, need, clock):
        st["b_sets"] += 1
        if not E.canonical_translate(sp, B):
            continue
        c = st["canonical"]
        st["canonical"] = c + 1
        if c % K != k:
            continue
        st["mine"] += 1
        n0 = clock.nodes
        res = E.best_rest(sp, A_els, B, budget, b, clock)
        st["searched_nodes"] += clock.nodes - n0
        if res is not None:
            st["found"].append(D.found_record(sp, A, B, res, a, b))


def _work(task):
    """("controls", deadline) or ("sub", a, b, i, A, reps_total, k, K, deadline)."""
    global _SP
    if _SP is None:
        _SP = E.Space(D.Q, D.M)
    if task[0] == "controls":
        try:
            c, ok = D.controls()
            return {"kind": "controls", "controls": c, "controls_ok": ok, "pid": os.getpid()}
        except Exception:
            return {"kind": "controls", "error": traceback.format_exc()[-2000:]}
    _, a, b, i, A, reps_total, k, K, deadline = task
    rec = {"kind": "sub", "a": a, "b": b, "rep": i, "A": A, "reps_total": reps_total,
           "k": k, "K": K}
    if time.time() >= deadline - 1.0:
        rec["status"] = "not_started"
        return rec
    st = {"b_sets": 0, "canonical": 0, "mine": 0, "searched_nodes": 0, "found": []}
    clock = E.Clock(deadline)
    t0 = time.time()
    try:
        run_subunit(_SP, A, a, b, k, K, clock, st)
        rec["status"] = "done"
    except E.Timeout:
        rec["status"] = "partial"
    except Exception:
        rec["status"] = "error"
        rec["error"] = traceback.format_exc()[-2000:]
    rec.update(st)
    rec["seconds"] = round(time.time() - t0, 2)
    rec["pid"] = os.getpid()
    return rec


def make_tasks(plan, reps, deadline):
    """plan: list of (a, b, rep_list or None, K)."""
    tasks = []
    for a, b, rep_list, K in plan:
        R = reps.get(a)
        idx = list(range(len(R))) if rep_list is None else [i for i in rep_list
                                                             if 0 <= i < len(R)]
        for i in idx:
            for k in range(K):
                tasks.append(("sub", a, b, i, R[i], len(R), k, K, deadline))
    return tasks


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
        global _SP
        _SP = E.Space(D.Q, D.M)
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


def merge_units(subs, plan_K):
    """Groups finished sub-units by unit.  Returns (finished_units, inconsistent, open)."""
    by = {}
    for s in subs:
        if s.get("kind") == "sub" and s.get("status") == "done":
            by.setdefault((s["a"], s["b"], s["rep"]), []).append(s)
    finished, bad, still = [], [], []
    for key, lst in sorted(by.items()):
        K = lst[0]["K"]
        ks = sorted(s["k"] for s in lst)
        if ks != list(range(K)):
            still.append({"a": key[0], "b": key[1], "rep": key[2], "K": K, "k_done": ks})
            continue
        tot = {(s["b_sets"], s["canonical"]) for s in lst}
        mine = sum(s["mine"] for s in lst)
        if len(tot) != 1 or mine != lst[0]["canonical"]:
            bad.append({"a": key[0], "b": key[1], "rep": key[2], "K": K,
                        "totals": sorted(tot), "mine_sum": mine})
            continue
        finished.append({"a": key[0], "b": key[1], "rep": key[2], "A": lst[0]["A"],
                         "reps_total": lst[0]["reps_total"], "K": K, "status": "done",
                         "b_sets": lst[0]["b_sets"], "canonical": lst[0]["canonical"],
                         "searched_nodes": sum(s["searched_nodes"] for s in lst),
                         "found": [f for s in lst for f in s["found"]],
                         "seconds": round(sum(s["seconds"] for s in lst), 2),
                         "max_sub_seconds": max(s["seconds"] for s in lst)})
    return finished, bad, still


def gate_run(label, plan, unit_seconds=400.0, stop_seconds=430.0, workers=None, repro_K=2):
    t_start = time.time()
    rep = {"label": label, "runner": "par52",
           "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
           "errors": {}, "plan": [[a, b, r, K] for a, b, r, K in plan]}
    try:
        rep["exact50_sha256"] = D.exact50_sha256()
        reps = D.Reps(E.Space(D.Q, D.M))
        for a in sorted({6} | {p[0] for p in plan}):
            reps.get(a)
        rep["reps_info"] = {str(k): v for k, v in reps.info.items()}
        deadline = t_start + unit_seconds
        tasks = ([("controls", deadline)]
                 + make_tasks([(6, 6, None, repro_K)] + list(plan), reps, deadline))
        w = workers or max(1, min(6, (os.cpu_count() or 2) - 2))
        results, mode, info = run_parallel(tasks, w, t_start + stop_seconds)
        rep["mode"], rep["pool"] = mode, info
        ctl = [r for r in results if r.get("kind") == "controls"]
        if ctl and "error" not in ctl[0]:
            rep["controls"], rep["controls_ok"] = ctl[0]["controls"], ctl[0]["controls_ok"]
        else:
            rep["controls"], rep["controls_ok"] = (ctl[0] if ctl else None), False
        subs = [r for r in results if r.get("kind") == "sub"]
        finished, bad, still = merge_units(subs, None)
        f66 = [u for u in finished if (u["a"], u["b"]) == (6, 6)]
        rep["reproduction"] = {"6,6": {
            "K": repro_K, "units": len(f66), "b_sets": sum(u["b_sets"] for u in f66),
            "canonical": sum(u["canonical"] for u in f66),
            "found": sum(len(u["found"]) for u in f66),
            "k50_b_sets": K50_66[0], "k50_canonical": K50_66[1]}}
        key = lambda u: (u["a"], u["b"], u["rep"])  # noqa: E731
        rep["units"] = sorted([u for u in finished if (u["a"], u["b"]) != (6, 6)], key=key)
        rep["inconsistent"] = bad
        rep["units_open"] = [s for s in still if (s["a"], s["b"]) != (6, 6)]
        rep["subs"] = sorted([{k2: v for k2, v in s.items() if k2 != "found"}
                              for s in subs if (s["a"], s["b"]) != (6, 6)],
                             key=lambda s: (s["a"], s["b"], s["rep"], s["k"]))
        rep["sub_found"] = [f for s in subs for f in s.get("found", [])]
        rep["unit_errors"] = [s for s in subs if s.get("status") == "error"]
        seen = {(s["a"], s["b"], s["rep"], s["k"]) for s in subs
                if s.get("status") != "not_started"}
        rep["not_run"] = sorted([list(t[1:4]) + [t[6]] for t in tasks
                                 if t[0] == "sub" and (t[1], t[2]) != (6, 6)
                                 and (t[1], t[2], t[3], t[6]) not in seen])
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
