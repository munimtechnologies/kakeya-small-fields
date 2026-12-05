# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k68 route 2: the independent k65 route (k65/route48.py, built only on k50/exact50.py) run at
any T = 48 ... 52, as a second check of kak68.py (route 1, built on k52/k58/k60/k64).

route48.py is imported unchanged (its sha256 is recorded).  Its argument (see its docstring) is
written for any T; only module settings are changed here, at import time and again in every
worker task, so every process gets them:

  * KMAX = T - 45: a union of lines U has |U| >= 45, so K = U plus k <= T - 45 points.
    route48's finishing step is plain brute force over all k-subsets of the points outside U
    in slices 2..4, so larger k needs no new code (only time);
  * COUNTS gains "k3" ... "k7" (the per-k counters);
  * CONTROL_PLAN gains F_3^2 at 9, F_5^2 at 18 and 19 (hits closed under AGL(2, q) must equal
    route48's brute force over one line per direction) and F_3^3 at 15 and 16 (must find allowed
    hits).

Cells and threshold come from route48.cells / route48.threshold at T.  Cross-check with route 1:
per cell, the number of canonical second slices is an invariant, so kak68 and this file must
report the same per-cell totals.  For a = 9 (cell (9,9), T >= 51) the orbit representatives
come from exact50.reps_with_zero and their number is compared with route 1's.

Run: python route2_t.py --out DIR --T 49 [--workers 4] [--hours 11] [--cells "8,8"] [--reverse]"""
import argparse
import hashlib
import multiprocessing as mp
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR65 = os.path.join(ROOT, "k65")
for _p in (HERE, DIR65):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import route48 as R  # noqa: E402

E = R.E
MADE = R.MADE
Q, M = 5, 2
ALMOST_MIN = 45
EXTRA_CONTROLS = (
    ("F3_2_T9", 3, 1, 9, "brute"),
    ("F5_2_T18", 5, 1, 18, "brute"),
    ("F3_3_T15", 3, 2, 15, "some"),
    ("F5_2_T19", 5, 1, 19, "brute"),
    ("F3_3_T16", 3, 2, 16, "some"),
)
THR = {48: 485, 49: 505, 50: 525, 51: 545, 52: 566}
STATE = {"T": 49}


def patch(T=None):
    """Apply the settings for T (idempotent).  KMAX is never below 4, so the k = 4 controls run."""
    if T is not None:
        STATE["T"] = T
    R.KMAX = max(4, STATE["T"] - ALMOST_MIN)
    have = set(R.COUNTS)
    R.COUNTS = tuple(R.COUNTS) + tuple("k%d" % k for k in range(3, 8) if "k%d" % k not in have)
    names = {c[0] for c in R.CONTROL_PLAN}
    R.CONTROL_PLAN = tuple(R.CONTROL_PLAN) + tuple(c for c in EXTRA_CONTROLS if c[0] not in names)


patch()


def module_hashes():
    h = R.module_hashes()
    with open(os.path.abspath(__file__), "rb") as fh:
        h["route2_t_sha256"] = hashlib.sha256(fh.read()).hexdigest()
    return h


def controls_summary(results, T):
    out = R.controls_summary(results)          # k65's seven controls and the T = 47 facts
    thr = R.threshold(5, 3, T)
    out["thr_q5_T%d" % T] = thr
    out["cells_q5_T%d" % T] = [list(c) for c in R.cells(5, 2, T, thr)]
    out["kmax"] = R.KMAX
    ok = bool(out["ok"]) and thr == THR[T] and R.KMAX == max(4, T - ALMOST_MIN)
    for name, _, _, _, _ in EXTRA_CONTROLS:
        r = results.get(name)
        ok = ok and isinstance(r, dict) and bool(r.get("ok"))
    vals = [r for r in results.values() if isinstance(r, dict)]
    for k in range(3, 8):
        out["k%d_all" % k] = sum(r.get("k%d" % k, 0) for r in vals)
    out["ok"] = bool(ok)
    return out


def work_t(task):
    if task[0] == "unit":
        patch(task[3])
    else:
        patch()
    return R.work(task)


def run_pool(tasks, workers, hard_stop, on_result=None):
    info = {"workers": workers}
    results = []
    pool = None
    try:
        ctx = mp.get_context("spawn") if os.name == "nt" else mp.get_context()
        pool = ctx.Pool(workers, initializer=R._low_priority)
        t0 = time.time()
        pool.apply_async(R._ping, (1,)).get(timeout=90)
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
            r = work_t(t)
            results.append(r)
            if on_result:
                on_result(r)
        return results, info
    info["mode"] = "parallel"
    try:
        it = pool.imap_unordered(work_t, tasks, chunksize=1)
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


def statement(T, controls_ok, by_cell, tot, cl_all):
    if tot["hits_total"] > 0 and tot["hits_literal_fail"] < tot["hits_total"]:
        return ("FOUND: a %d-point Kakeya set in F_5^3 (literal check passed); re-check by hand"
                % T)
    complete = sorted((c["a"], c["b"]) for c in by_cell.values()) == sorted(cl_all) and all(
        c["complete"] for c in by_cell.values())
    if (complete and controls_ok and tot["hits_allowed"] == 0 and tot["out_of_range"] == 0
            and tot["hits_literal_fail"] == 0 and tot["survivor_without_union"] == 0):
        return ("no Kakeya set in F_5^3 with %d points in any of the %d cells (route 2, "
                "route48 at KMAX %d); so K(5,3) >= %d" % (T, len(cl_all), R.KMAX, T + 1))
    return "not established by this run"


def write_summary(out_dir, T, controls_ok, reps_count, cl_all):
    units = []
    for a, b in cl_all:
        for i in range(reps_count[a]):
            u = R._load(R.unit_path(out_dir, a, b, i))
            if u and u.get("status") == "done":
                units.append(u)
    by_cell, tot, hits = R.summarize(units, cl_all, reps_count)
    s = {"made_with": MADE, "runner": "k68/route2_t (k65/route48 at KMAX T-45)", "q": Q, "m": M,
         "T": T, "thr": R.threshold(Q, M + 1, T), "kmax": R.KMAX,
         "reps_count": {str(x): v for x, v in reps_count.items()},
         "controls_ok": controls_ok, "totals": tot, "cells": by_cell, "hits": hits[:200],
         "statement": statement(T, controls_ok, by_cell, tot, cl_all),
         "written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    s.update(module_hashes())
    R.write_json(os.path.join(out_dir, "summary.json"), s)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description="k68 route 2: is there a T-point Kakeya set in F_5^3?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--T", type=int, default=49)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=11.0)
    ap.add_argument("--cells", default="")
    ap.add_argument("--reverse", action="store_true")
    ap.add_argument("--control-seconds", type=float, default=3600.0)
    a = ap.parse_args(argv)
    T = a.T
    if T not in THR:
        print("T=%d not supported" % T, flush=True)
        return 7
    patch(T)
    out = os.path.abspath(a.out)
    os.makedirs(os.path.join(out, "units"), exist_ok=True)
    fh = open(os.path.join(out, "progress.log"), "a")
    t_end = time.time() + a.hours * 3600.0
    R._log(fh, "k68 route 2 start T=%d KMAX=%d workers=%d hours=%.1f python=%s %s" % (
        T, R.KMAX, a.workers, a.hours, sys.implementation.name, sys.version.split()[0]))
    thr = R.threshold(Q, M + 1, T)
    cl_all = [tuple(c) for c in R.cells(Q, M, T, thr)]
    R._log(fh, "thr=%d cells=%d %s" % (thr, len(cl_all), cl_all))
    if thr != THR[T]:
        R._log(fh, "THRESHOLD MISMATCH")
        return 6
    cs = R._load(os.path.join(out, "controls.json"))
    if not (cs and cs.get("ok")):
        dl = time.time() + a.control_seconds
        res, info = run_pool([("control", c[0], dl) for c in R.CONTROL_PLAN],
                             max(1, min(a.workers, len(R.CONTROL_PLAN))), dl + 60)
        got = {r["name"]: r["result"] for r in res if r.get("status") == "done"}
        errs = {r["name"]: r.get("error") for r in res if r.get("status") != "done"}
        for name, _, _, _, _ in R.CONTROL_PLAN:
            r = got.get(name) or {}
            R._log(fh, "control %s ok=%s hits=%s allowed=%s k3=%s k4=%s brute=%s closure_eq=%s "
                       "s=%s" % (name, r.get("ok"), r.get("hits_total"), r.get("hits_allowed"),
                                 r.get("k3"), r.get("k4"), r.get("brute_sets"),
                                 r.get("closure_equals_brute"), r.get("seconds_total")))
        cs = controls_summary(got, T)
        cs["errors"] = errs
        cs["pool"] = info
        cs["ok"] = bool(cs["ok"] and not errs)
        R.write_json(os.path.join(out, "controls.json"), cs)
        if not cs["ok"]:
            R._log(fh, "CONTROLS FAILED; stopping")
            return 2
    R._log(fh, "controls ok")
    cl = list(cl_all)
    if a.cells:
        want = [tuple(int(v) for v in c.split(",")) for c in a.cells.split(";") if c.strip()]
        cl = [c for c in cl if c in want]
    if a.reverse:
        cl = cl[::-1]
    sp = E.Space(Q, M)
    gens = sp.gl_generators()
    reps = {}
    for aa in sorted({c[0] for c in cl_all}):
        t0 = time.time()
        reps[aa] = E.reps_with_zero(sp, aa, gens)
        R._log(fh, "reps a=%d: %d (%.0fs)" % (aa, len(reps[aa]), time.time() - t0))
        if aa in R.ORBITS25 and len(reps[aa]) != R.ORBITS25[aa]:
            R._log(fh, "ORBIT COUNT MISMATCH a=%d" % aa)
            return 5
    tasks = []
    for aa, bb in cl:
        for i, A in enumerate(reps[aa]):
            if not os.path.exists(R.unit_path(out, aa, bb, i)):
                tasks.append(("unit", Q, M, T, thr, aa, bb, i, A, t_end, out))
    R._log(fh, "units to run: %d" % len(tasks))
    state = {"n": 0}
    reps_count = {aa: len(Rr) for aa, Rr in reps.items()}

    def on_result(r):
        state["n"] += 1
        R._log(fh, "unit %d,%d #%d %s %.0fs canonical=%s survivors=%s unions=%s k3=%s k4=%s "
                   "hits=%s allowed=%s" % (r["a"], r["b"], r["rep_index"], r["status"],
                                           r.get("seconds", 0), r.get("canonical"),
                                           r.get("survivors"), r.get("unions"), r.get("k3"),
                                           r.get("k4"), r.get("hits_total"),
                                           r.get("hits_allowed")))
        if r["status"] == "error":
            R._log(fh, "ERROR %s" % (r.get("error") or "")[-800:])
        if state["n"] % 10 == 0:
            write_summary(out, T, True, reps_count, cl_all)

    run_pool(tasks, a.workers, t_end + 30, on_result=on_result)
    s = write_summary(out, T, True, reps_count, cl_all)
    tot = s["totals"]
    R._log(fh, "summary: units %d/%d unions %d hits %d allowed %d; %s" % (
        tot["units_done"], tot["units_total"], tot["unions"], tot["hits_total"],
        tot["hits_allowed"], s["statement"]))
    with open(os.path.join(out, "done.txt"), "w") as dh:
        dh.write("rc=%d %s\n" % (0 if tot["units_done"] == tot["units_total"] else 4,
                                  s["statement"]))
    return 0 if tot["units_done"] == tot["units_total"] else 4


if __name__ == "__main__":
    sys.exit(main())
