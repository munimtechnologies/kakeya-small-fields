# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k72 route 4: route 2 (k68/route2_t.py = k65/route48.py at KMAX T - 45, built only on
k50/exact50.py) with the profile prune, written independently of route 1 / k71.

Route 2 decides each (A, B) in two steps: exact50.best_rest (is there ANY union of one line per
non-horizontal direction within the budget?) and, for the rare survivors, route48.all_unions
(every such union, no shortcut).  Both cut a partial union only when the summed lower bounds on
its upper slices exceed T - a - b.  Route 4 adds ONE cut to both, the same idea as k71 but
coded afresh here:

  Let K be a T-point Kakeya set framed as in route48 step (2): slice square sum >= thr(T), the
  two smallest slices at t = 0, 1 with sizes a <= b, every slice t >= 2 of size >= b.  The
  sorted vector (s_2 <= ... <= s_(q-1)) of its upper slice sizes is then an ADMISSIBLE PROFILE
  of the cell: each entry in [b, q^m], sum T - a - b, a^2 + b^2 + sum s^2 >= thr.  K's union U
  (one line of K per direction) has U_t <= K_t slice by slice.  At every node of either
  enumeration, the vector v_t = max(lower bound on the final |U_t|, b) satisfies v_t <= |K_t|
  for every completion inside K (the lower bound counts points already placed plus remaining
  directions whose candidate points in slice t are pairwise disjoint and disjoint from what is
  placed: each must add a fresh point).  If v <= w slice by slice then sorted(v) <= sorted(w)
  componentwise.  So sorted(v) is dominated componentwise by K's admissible profile, and a node
  whose sorted(v) is dominated by NO admissible profile cannot lie on the path to K's union.
  Cutting it is sound.  The old budget rule is implied (sum v <= sum of the profile = budget).

The shortcut inside best_rest (an option that adds no new point is taken alone) is unchanged:
that line lies inside the current partial union, which lies inside K on K's path.

Everything else (orbit representatives, second slices, canonical test, brute-force finishing,
literal checks, the 12 controls, unit files, summary) is route2_t / route48 unchanged.  The
controls run THROUGH the pruned functions: F_5^2 at 17, 18, 19 (three upper slices, where the
prune bites) must still give hits whose AGL(2,5) closure equals a separate brute force.

Spawn-safe: the pool runs work4 (defined here), which installs the prune in every worker
process before each task, so it holds under fork, forkserver (Python 3.14 default on Linux)
and spawn.  Every unit record carries prune_cuts (cuts made in that unit) and pruned = True.

Extra options for cost samples (never a claim): --sample N (first N and the last orbit of each
cell) and --unit-cap SECONDS (a unit stopped by the cap is written to DIR/partial/, never to
DIR/units/).

Run: python route4.py --out DIR --T 52 [--workers 4] [--hours 11] [--cells "9,9;8,9"]
                      [--reverse] [--sample N] [--unit-cap SECONDS]"""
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
DIR68 = os.path.join(ROOT, "k68")
for _p in (HERE, DIR68):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import route2_t as R2  # noqa: E402

R = R2.R          # k65/route48.py (unchanged)
E = R.E           # k50/exact50.py (unchanged)
MADE = R.MADE
Q, M = 5, 2
STATE = {"cuts": 0, "installed": False}
_PROFILES = {}
ORIGINAL = {"best_rest": E.best_rest, "all_unions": R.all_unions}


def module_hash():
    with open(os.path.abspath(__file__), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def profiles_for(q, m, a, b, T):
    """Admissible profiles of cell (a, b) at T in F_q^(m+1): sorted tuples of q - 2 sizes in
    [b, q^m] with sum T - a - b and a^2 + b^2 + sum s^2 >= thr(T) (route48.threshold)."""
    key = (q, m, a, b, T)
    if key not in _PROFILES:
        n = q ** m
        out = []
        nt = q - 2
        rest = T - a - b
        thr = R.threshold(q, m + 1, T)
        if nt == 0:
            out = [()] if rest == 0 and a * a + b * b >= thr else []
        else:
            for p in itertools.combinations_with_replacement(range(b, n + 1), nt):
                if sum(p) == rest and a * a + b * b + sum(s * s for s in p) >= thr:
                    out.append(p)
        _PROFILES[key] = out
    return _PROFILES[key]


def admissible(v, profiles):
    """v: per-slice values (already raised to >= b).  True when sorted(v) <= some profile
    componentwise."""
    w = sorted(v)
    for p in profiles:
        for x, y in zip(w, p):
            if x > y:
                break
        else:
            return True
    return False


# ---------------------------------------------------------------- pruned best_rest

def best_rest4(sp, A_els, B, budget, b, clock):
    """exact50.best_rest with the profile cut (same return convention: None means no union
    of one line per direction fits; otherwise (total, base choices, masks))."""
    q, N = sp.q, sp.N
    a = len(A_els)
    T = budget + a + b
    profiles = profiles_for(q, sp.m, a, b, T)
    if not profiles:
        return None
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
            return None
        cand.append(lst)
    F = [[0] * N for _ in ts]
    for u in range(N):
        for x, pts in cand[u]:
            for i in range(nt):
                F[i][u] |= pts[i]
    order = sorted(range(N), key=lambda u: len(cand[u]))
    best = [budget + 1, None, None]
    choice = [None] * N

    def lower(masks, cnts, k):
        vec = []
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
            vec.append(v if v > b else b)
        return vec

    def go(k, masks, cnts):
        clock.tick()
        vec = lower(masks, cnts, k)
        if sum(vec) >= best[0]:
            return
        if not admissible(vec, profiles):
            STATE["cuts"] += 1
            return
        if k == N:
            tot = sum(cnts)
            if tot < best[0]:
                best[0], best[1], best[2] = tot, list(choice), list(masks)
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
            choice[u] = x
            go(k + 1, nm, nc)

    go(0, [0] * nt, [0] * nt)
    if best[1] is None:
        return None
    return best[0], best[1], best[2]


# ---------------------------------------------------------------- pruned all_unions

def all_unions4(sp, A_els, B, b, budget, clock):
    """route48.all_unions with the profile cut: every distinct (U_2, ..., U_(q-1)) that is the
    union of one line per direction u (through some x in A with x + u in B) whose sorted
    max(|U_t|, b) is dominated by an admissible profile.  Returns (sorted list, states)."""
    q, N = sp.q, sp.N
    a = len(A_els)
    T = budget + a + b
    profiles = profiles_for(q, sp.m, a, b, T)
    if not profiles:
        return [], 0
    ts = list(range(2, q))
    nt = len(ts)
    add, smul = sp.add, sp.smul
    popcount = R.popcount
    cand = []
    for u in range(N):
        lst = set()
        for x in A_els:
            if (B >> add[x][u]) & 1:
                lst.add(tuple(1 << add[x][smul[t][u]] for t in ts))
        if not lst:
            return [], 0
        cand.append(sorted(lst))
    order = sorted(range(N), key=lambda u: (len(cand[u]), u))
    C = [cand[u] for u in order]
    F = [[0] * N for _ in ts]
    for j in range(N):
        for pts in C[j]:
            for i in range(nt):
                F[i][j] |= pts[i]
    out = set()
    seen = set()

    def bound(k, masks):
        vec = []
        for i in range(nt):
            Mk = masks[i]
            Fi = F[i]
            used = c = 0
            for j in range(k, N):
                f = Fi[j]
                if not f & Mk and not f & used:
                    used |= f
                    c += 1
            v = popcount(Mk) + c
            vec.append(v if v > b else b)
        return vec

    def go(k, masks):
        clock.tick()
        key = (k,) + masks
        if key in seen:
            return
        seen.add(key)
        vec = bound(k, masks)
        if sum(vec) > budget:
            return
        if not admissible(vec, profiles):
            STATE["cuts"] += 1
            return
        if k == N:
            out.add(masks)
            return
        for pts in C[k]:
            go(k + 1, tuple(masks[i] | pts[i] for i in range(nt)))

    go(0, tuple([0] * nt))
    return sorted(out), len(seen)


# ---------------------------------------------------------------- install, workers

def install():
    """Route48 calls E.best_rest and the module global all_unions at call time."""
    E.best_rest = best_rest4
    R.all_unions = all_unions4
    STATE["installed"] = True


install()


def work4(task):
    install()
    if task[0] == "unit":
        R2.patch(task[3])
        cap = float(os.environ.get("MV2_ROUTE4_UNIT_CAP", "0") or 0)
        if cap > 0:
            task = task[:9] + (min(task[9], time.time() + cap),) + task[10:]
    else:
        R2.patch()
    c0 = STATE["cuts"]
    r = R.work(task)
    r["prune_cuts"] = STATE["cuts"] - c0
    r["pruned"] = E.best_rest is best_rest4 and R.all_unions is all_unions4
    r["runner"] = "k72/route4"
    r["pid"] = os.getpid()
    if task[0] == "unit" and r.get("status") == "done" and task[10]:
        try:   # route48.work wrote the unit file before these fields existed: write it again
            R.write_json(R.unit_path(task[10], task[5], task[6], task[7]), r)
        except Exception:
            r["write_error"] = traceback.format_exc()[-500:]
    return r


def run_pool(tasks, workers, hard_stop, on_result=None):
    info = {"workers": workers}
    results = []
    pool = None
    try:
        ctx = mp.get_context("spawn") if os.name == "nt" else mp.get_context()
        info["start_method"] = ctx.get_start_method()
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
            r = work4(t)
            results.append(r)
            if on_result:
                on_result(r)
        return results, info
    info["mode"] = "parallel"
    try:
        it = pool.imap_unordered(work4, tasks, chunksize=1)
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


# ---------------------------------------------------------------- summary

def statement(T, controls_ok, by_cell, tot, cl_all, sample):
    if tot["hits_total"] > 0 and tot["hits_literal_fail"] < tot["hits_total"]:
        return ("FOUND: a %d-point Kakeya set in F_5^3 (literal check passed); re-check by hand"
                % T)
    if sample:
        return "cost sample only (no claim)"
    complete = sorted((c["a"], c["b"]) for c in by_cell.values()) == sorted(cl_all) and all(
        c["complete"] for c in by_cell.values())
    if (complete and controls_ok and tot["hits_allowed"] == 0 and tot["out_of_range"] == 0
            and tot["hits_literal_fail"] == 0 and tot["survivor_without_union"] == 0):
        return ("no Kakeya set in F_5^3 with %d points in any of the %d cells (route 4: route48 "
                "at KMAX %d with the profile prune); so K(5,3) >= %d" % (T, len(cl_all), R.KMAX,
                                                                         T + 1))
    return "not established by this run"


def write_summary(out_dir, T, controls_ok, reps_count, cl_all, sample):
    units = []
    for a, b in cl_all:
        for i in range(reps_count[a]):
            u = R._load(R.unit_path(out_dir, a, b, i))
            if u and u.get("status") == "done":
                units.append(u)
    by_cell, tot, hits = R.summarize(units, cl_all, reps_count)
    for key, c in by_cell.items():
        mine = [u for u in units if "%d,%d" % (u["a"], u["b"]) == key]
        c["prune_cuts"] = sum(u.get("prune_cuts", 0) for u in mine)
        c["all_pruned"] = all(u.get("pruned") for u in mine)
    tot["prune_cuts"] = sum(c["prune_cuts"] for c in by_cell.values())
    tot["all_pruned"] = all(c["all_pruned"] for c in by_cell.values())
    s = {"made_with": MADE, "runner": "k72/route4 (k65/route48 at KMAX T-45 + profile prune)",
         "q": Q, "m": M, "T": T, "thr": R.threshold(Q, M + 1, T), "kmax": R.KMAX,
         "reps_count": {str(x): v for x, v in reps_count.items()},
         "controls_ok": controls_ok, "totals": tot, "cells": by_cell, "hits": hits[:200],
         "statement": statement(T, controls_ok, by_cell, tot, cl_all, sample),
         "written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    s.update(R2.module_hashes())
    s["route4_sha256"] = module_hash()
    R.write_json(os.path.join(out_dir, "summary.json"), s)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(description="k72 route 4: route 2 with the profile prune")
    ap.add_argument("--out", required=True)
    ap.add_argument("--T", type=int, default=49)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=11.0)
    ap.add_argument("--cells", default="")
    ap.add_argument("--reverse", action="store_true")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--unit-cap", type=float, default=0.0)
    ap.add_argument("--control-seconds", type=float, default=3600.0)
    a = ap.parse_args(argv)
    T = a.T
    if T not in R2.THR:
        print("T=%d not supported" % T, flush=True)
        return 7
    install()
    R2.patch(T)
    if a.unit_cap > 0:
        os.environ["MV2_ROUTE4_UNIT_CAP"] = str(a.unit_cap)   # inherited by every worker
    sample = a.sample > 0 or a.unit_cap > 0
    out = os.path.abspath(a.out)
    os.makedirs(os.path.join(out, "units"), exist_ok=True)
    os.makedirs(os.path.join(out, "partial"), exist_ok=True)
    fh = open(os.path.join(out, "progress.log"), "a")
    t_end = time.time() + a.hours * 3600.0
    R._log(fh, "k72 route 4 start T=%d KMAX=%d workers=%d hours=%.1f sample=%d cap=%.0f "
               "route4=%s python=%s %s" % (T, R.KMAX, a.workers, a.hours, a.sample, a.unit_cap,
                                           module_hash()[:12], sys.implementation.name,
                                           sys.version.split()[0]))
    thr = R.threshold(Q, M + 1, T)
    cl_all = [tuple(c) for c in R.cells(Q, M, T, thr)]
    R._log(fh, "thr=%d cells=%d %s" % (thr, len(cl_all), cl_all))
    if thr != R2.THR[T]:
        R._log(fh, "THRESHOLD MISMATCH")
        return 6
    for c in cl_all:
        R._log(fh, "profiles %d,%d: %s" % (c[0], c[1], profiles_for(Q, M, c[0], c[1], T)))
    cs = R._load(os.path.join(out, "controls.json"))
    if not (cs and cs.get("ok")):
        dl = time.time() + a.control_seconds
        res, info = run_pool([("control", c[0], dl) for c in R.CONTROL_PLAN],
                             max(1, min(a.workers, len(R.CONTROL_PLAN))), dl + 60)
        got = {r["name"]: r["result"] for r in res if r.get("status") == "done"}
        errs = {r["name"]: r.get("error") for r in res if r.get("status") != "done"}
        cuts = {r["name"]: r.get("prune_cuts") for r in res}
        pruned = {r["name"]: r.get("pruned") for r in res}
        for name, _, _, _, _ in R.CONTROL_PLAN:
            r = got.get(name) or {}
            R._log(fh, "control %s ok=%s hits=%s allowed=%s k3=%s k4=%s brute=%s closure_eq=%s "
                       "cuts=%s pruned=%s s=%s" % (
                           name, r.get("ok"), r.get("hits_total"), r.get("hits_allowed"),
                           r.get("k3"), r.get("k4"), r.get("brute_sets"),
                           r.get("closure_equals_brute"), cuts.get(name), pruned.get(name),
                           r.get("seconds_total")))
        cs = R2.controls_summary(got, T)
        cs["errors"] = errs
        cs["pool"] = info
        cs["prune_cuts"] = cuts
        cs["pruned"] = pruned
        cs["ok"] = bool(cs["ok"] and not errs and all(pruned.get(c[0]) for c in R.CONTROL_PLAN))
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
        ids = list(range(len(reps[aa])))
        if a.sample > 0:
            ids = sorted(set(ids[:a.sample] + ids[-1:]))
        for i in ids:
            if not os.path.exists(R.unit_path(out, aa, bb, i)):
                tasks.append(("unit", Q, M, T, thr, aa, bb, i, reps[aa][i], t_end, out))
    R._log(fh, "units to run: %d" % len(tasks))
    state = {"n": 0}
    reps_count = {aa: len(Rr) for aa, Rr in reps.items()}

    def on_result(r):
        state["n"] += 1
        R._log(fh, "unit %d,%d #%d %s %.0fs canonical=%s survivors=%s unions=%s k3=%s k4=%s "
                   "hits=%s allowed=%s cuts=%s pruned=%s" % (
                       r["a"], r["b"], r["rep_index"], r["status"], r.get("seconds", 0),
                       r.get("canonical"), r.get("survivors"), r.get("unions"), r.get("k3"),
                       r.get("k4"), r.get("hits_total"), r.get("hits_allowed"),
                       r.get("prune_cuts"), r.get("pruned")))
        if r["status"] == "partial":
            try:
                R.write_json(os.path.join(out, "partial", "%d-%d-%d.json" % (
                    r["a"], r["b"], r["rep_index"])), r)
            except Exception:
                pass
        if r["status"] == "error":
            R._log(fh, "ERROR %s" % (r.get("error") or "")[-800:])
        if state["n"] % 10 == 0:
            write_summary(out, T, True, reps_count, cl_all, sample)

    info = {}
    if tasks:
        _, info = run_pool(tasks, a.workers, t_end + 30, on_result=on_result)
    R._log(fh, "pool %s" % json.dumps(info)[:400])
    s = write_summary(out, T, True, reps_count, cl_all, sample)
    tot = s["totals"]
    R._log(fh, "summary: units %d/%d unions %d hits %d allowed %d cuts %d; %s" % (
        tot["units_done"], tot["units_total"], tot["unions"], tot["hits_total"],
        tot["hits_allowed"], tot["prune_cuts"], s["statement"]))
    with open(os.path.join(out, "done.txt"), "w") as dh:
        dh.write("rc=%d %s\n" % (0 if tot["units_done"] == tot["units_total"] else 4,
                                  s["statement"]))
    return 0 if tot["units_done"] == tot["units_total"] else 4


if __name__ == "__main__":
    sys.exit(main())
