# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name.  Not checked by a human mathematician.
"""k73 route 5 (experiment): the T-point Kakeya question in F_q^3 (q prime), one CP-SAT model
per unit.  A unit is (a, b, i): the two smallest slices of the heavy plane family have a <= b
points and the smallest slice is the i-th AGL(2,q) orbit representative (k50/exact50.py, the
same list and order as routes 1-4).

Reduction (same as k69/RESULT49.md, steps 1-2, nothing else is used):
  1. a T-point set has a family of parallel planes with slice square sum >= thr(T); a linear
     map sends it to the planes t = const;
  2. AGL(1,q) on t is sharply 2-transitive, so the smallest slice is t = 0 and the second
     smallest is t = 1; every other slice has at least b points;
  3. a * b >= q^2 (each non-horizontal direction needs its own pair of points in slices 0, 1);
  4. AGL(2,q) acting on every slice puts slice 0 on its orbit representative; the shear
     (v, t) -> (v + t w, t) fixes slice 0 and moves a point of slice 1 to the origin.
The model has one 0/1 variable per point and per line, 'exactly one marked line per direction',
'marked line => its points', the slice sizes, and a table of the slice-size triples that reach
thr.  INFEASIBLE is a solver claim (no certificate is kept): this is a cost experiment and an
independent cross-check, not a proof by itself."""
import argparse
import itertools
import json
import multiprocessing as mp
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def idx(v, q):
    return sum(c * q ** j for j, c in enumerate(v))


def directions(q, n):
    out = []
    for v in itertools.product(range(q), repeat=n):
        nz = [c for c in v if c]
        if nz and nz[0] == 1:
            out.append(v)
    return out


def lines(q, n):
    pts = list(itertools.product(range(q), repeat=n))
    L = {}
    for d in directions(q, n):
        seen, ls = set(), []
        for p in pts:
            ln = frozenset(idx(tuple((p[j] + lam * d[j]) % q for j in range(n)), q)
                           for lam in range(q))
            if ln not in seen:
                seen.add(ln)
                ls.append(sorted(ln))
        L[d] = ls
    return L


def is_kakeya(S, L):
    S = set(S)
    return all(any(all(p in S for p in ln) for ln in ls) for ls in L.values())


def thr(q, T):
    F = q * q + q + 1
    return -(-(F * T + (q + 1) * T * (T - 1)) // F)


def triples(q, T, a, b):
    need = thr(q, T) - a * a - b * b
    out = []
    for s in itertools.product(range(b, q * q + 1), repeat=q - 2):
        if sum(s) == T - a - b and sum(v * v for v in s) >= need:
            out.append(tuple(s))
    return out


def cells(q, T):
    out = []
    for a in range(1, q * q + 1):
        for b in range(a, q * q + 1):
            if a * b >= q * q and a + b * (q - 1) <= T and triples(q, T, a, b):
                out.append((a, b))
    return out


def orbit_reps(q, a):
    sys.path.insert(0, os.path.join(HERE, "k50"))
    import exact50 as E
    sp = E.Space(q, 2)
    reps = E.reps_with_zero(sp, a, sp.gl_generators())
    out = []
    for r in reps:
        if isinstance(r, int):
            out.append([i for i in range(q * q) if r >> i & 1])
        else:
            out.append(sorted(int(i) for i in r))
    return out


def solve_unit(q, T, a, b, A, limit, workers):
    from ortools.sat.python import cp_model
    L = lines(q, 3)
    n2, N = q * q, q ** 3
    A = set(A)
    tr = triples(q, T, a, b)
    m = cp_model.CpModel()
    x = [m.NewBoolVar("x%d" % p) for p in range(N)]
    for p in range(n2):
        m.Add(x[p] == (1 if p in A else 0))
    m.Add(x[n2] == 1)
    m.Add(sum(x[n2:2 * n2]) == b)
    s = []
    for t in range(2, q):
        st = m.NewIntVar(b, n2, "s%d" % t)
        m.Add(sum(x[t * n2:(t + 1) * n2]) == st)
        s.append(st)
    m.AddAllowedAssignments(s, tr)
    k = 0
    for d, ls in L.items():
        lv = []
        for ln in ls:
            if any(p < n2 and p not in A for p in ln):
                continue
            v = m.NewBoolVar("l%d" % k)
            k += 1
            for p in ln:
                if p >= n2:
                    m.AddImplication(v, x[p])
            lv.append(v)
        if not lv:
            return {"status": "INFEASIBLE", "seconds": 0.0, "reason": "no line fits slice 0",
                    "direction": list(d)}
        m.AddExactlyOne(lv)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(limit)
    try:
        solver.parameters.num_workers = int(workers)
    except Exception:
        solver.parameters.num_search_workers = int(workers)
    t0 = time.time()
    st = solver.Solve(m)
    name = solver.StatusName(st)
    res = {"status": name, "seconds": round(time.time() - t0, 2),
           "conflicts": int(solver.NumConflicts()), "branches": int(solver.NumBranches())}
    if name in ("OPTIMAL", "FEASIBLE"):
        K = [p for p in range(N) if solver.Value(x[p])]
        res.update({"set": K, "size": len(K), "literal_kakeya": is_kakeya(K, L),
                    "slice_sizes": [sum(1 for p in K if p // n2 == t) for t in range(q)]})
    return res


def solve_global(q, n, limit, workers):
    """Smallest Kakeya set in F_q^n with no reduction at all (small controls only)."""
    from ortools.sat.python import cp_model
    L = lines(q, n)
    N = q ** n
    m = cp_model.CpModel()
    x = [m.NewBoolVar("x%d" % p) for p in range(N)]
    k = 0
    for d, ls in L.items():
        lv = []
        for ln in ls:
            v = m.NewBoolVar("l%d" % k)
            k += 1
            for p in ln:
                m.AddImplication(v, x[p])
            lv.append(v)
        m.AddExactlyOne(lv)
    m.Minimize(sum(x))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(limit)
    try:
        solver.parameters.num_workers = int(workers)
    except Exception:
        solver.parameters.num_search_workers = int(workers)
    t0 = time.time()
    st = solver.Solve(m)
    name = solver.StatusName(st)
    res = {"status": name, "seconds": round(time.time() - t0, 2)}
    if name in ("OPTIMAL", "FEASIBLE"):
        K = [p for p in range(N) if solver.Value(x[p])]
        res.update({"size": len(K), "bound": solver.BestObjectiveBound(),
                    "literal_kakeya": is_kakeya(K, L)})
    return res


def _child(conn, fn, args):
    try:
        conn.send(fn(*args))
    except Exception:
        conn.send({"status": "ERROR", "error": traceback.format_exc()[-1500:]})
    finally:
        conn.close()


def isolated(fn, args, hard):
    """Run one solve in its own process, so a crash or an out-of-memory kill loses one unit."""
    parent, child = mp.Pipe(duplex=False)
    p = mp.Process(target=_child, args=(child, fn, args))
    p.start()
    child.close()
    res = None
    try:
        if parent.poll(hard):
            res = parent.recv()
    except EOFError:
        res = None
    p.join(5)
    if p.is_alive():
        p.terminate()
        p.join(5)
    if res is None:
        res = {"status": "KILLED", "exitcode": p.exitcode}
    return res


def log(msg):
    print(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), msg, flush=True)


def write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1)
    os.replace(tmp, path)


def version():
    try:
        import ortools
        return ortools.__version__
    except Exception as exc:
        return repr(exc)


def run_units(q, T, cl, pick, limit, budget_h, workers, out_path, expect=None):
    t_end = time.time() + budget_h * 3600.0
    cl_all = cells(q, T)
    reps = {}
    for a in sorted({c[0] for c in cl}):
        reps[a] = orbit_reps(q, a)
        log("reps a=%d: %d" % (a, len(reps[a])))
    order, rest = [], []
    for (a, b) in cl:
        n = len(reps[a])
        ends = sorted({0, n - 1})
        order += [(a, b, i) for i in ends]
        if pick == "all":
            rest += [(a, b, i) for i in range(n) if i not in ends]
    order += rest
    rec = {"made_with": MADE, "runner": "k73/cpsat_kakeya (route 5 experiment)", "q": q, "T": T,
           "thr": thr(q, T), "cells_all": cl_all, "cells_run": cl, "pick": pick,
           "limit_seconds": limit, "workers": workers, "ortools": version(),
           "units_planned": len(order), "units": {}, "counts": {}}
    log("T=%d thr=%d cells=%d planned units=%d limit=%ss" % (T, thr(q, T), len(cl_all),
                                                             len(order), limit))
    for (a, b, i) in order:
        if time.time() + 5 >= t_end:
            rec["budget_hit"] = True
            break
        lim = min(limit, max(5.0, t_end - time.time()))
        r = isolated(solve_unit, (q, T, a, b, reps[a][i], lim, workers), lim + 120)
        key = "%d-%d-%d" % (a, b, i)
        rec["units"][key] = r
        rec["counts"][r["status"]] = rec["counts"].get(r["status"], 0) + 1
        log("unit %s %s %ss conflicts=%s%s" % (key, r["status"], r.get("seconds"),
                                               r.get("conflicts"),
                                               " SET size=%s literal=%s" % (
                                                   r.get("size"), r.get("literal_kakeya"))
                                               if "set" in r else ""))
        write(out_path, rec)
    done = rec["units"]
    full = all("%d-%d-%d" % (a, b, i) in done and done["%d-%d-%d" % (a, b, i)]["status"]
               == "INFEASIBLE" for (a, b) in cl_all for i in range(len(reps.get(a, []))
                                                                   if a in reps else 1))
    full = full and sorted(cl) == sorted(cl_all) and pick == "all"
    hits = [k for k, r in done.items() if r.get("literal_kakeya")]
    rec["seconds_total"] = round(sum(r.get("seconds") or 0 for r in done.values()), 1)
    rec["hits"] = hits
    if hits:
        rec["statement"] = "FOUND a %d-point Kakeya set in F_%d^3 (literal check passed)" % (T, q)
    elif full:
        rec["statement"] = ("CP-SAT reports INFEASIBLE for every unit of every cell at T = %d "
                            "(solver claim, no certificate kept)" % T)
    else:
        rec["statement"] = "sample only; no claim"
    if expect is not None:
        rec["expected"] = expect
    write(out_path, rec)
    log("DONE T=%d counts=%s seconds=%s statement=%s" % (T, rec["counts"], rec["seconds_total"],
                                                         rec["statement"]))
    return rec


def controls(out_root, workers):
    res = {"made_with": MADE, "ortools": version(), "global": {}, "unit_model": {}}
    want = {(3, 2): 7, (5, 2): 17, (3, 3): 13}
    ok = True
    for (q, n), w in want.items():
        r = isolated(solve_global, (q, n, 600, workers), 720)
        good = r.get("status") == "OPTIMAL" and r.get("size") == w and r.get("literal_kakeya")
        r["want"] = w
        r["ok"] = bool(good)
        ok = ok and bool(good)
        res["global"]["F%d^%d" % (q, n)] = r
        log("control global F_%d^%d want %d got %s %s ok=%s" % (q, n, w, r.get("status"),
                                                                 r.get("size"), good))
    for T, feasible in ((12, False), (13, True)):
        path = os.path.join(out_root, "cpsat-control-F3-T%d.json" % T)
        rec = run_units(3, T, cells(3, T), "all", 300, 0.2, workers, path)
        st = [u["status"] for u in rec["units"].values()]
        if feasible:
            good = bool(rec["hits"]) and all(s in ("INFEASIBLE", "OPTIMAL", "FEASIBLE")
                                             for s in st)
        else:
            good = bool(st) and all(s == "INFEASIBLE" for s in st) and not rec.get("budget_hit")
        ok = ok and good
        res["unit_model"]["F3^3_T%d" % T] = {"cells": rec["cells_all"], "counts": rec["counts"],
                                             "hits": rec["hits"], "ok": good}
        log("control unit model F_3^3 T=%d cells=%s counts=%s ok=%s" % (T, rec["cells_all"],
                                                                        rec["counts"], good))
    for T, n in ((48, 22), (49, 24), (50, 25), (52, 30)):
        got = len(cells(5, T))
        res.setdefault("cell_counts", {})[str(T)] = {"got": got, "want": n, "thr": thr(5, T)}
        ok = ok and got == n
        log("cells F_5^3 T=%d: %d (want %d) thr=%d" % (T, got, n, thr(5, T)))
    res["ok"] = ok
    write(os.path.join(out_root, "cpsat-controls.json"), res)
    log("CONTROLS %s" % ("ok" if ok else "FAILED"))
    return 0   # the flag is in cpsat-controls.json; later steps still run so the data exists


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--controls", action="store_true")
    ap.add_argument("--q", type=int, default=5)
    ap.add_argument("--T", type=int, default=48)
    ap.add_argument("--cells", default="")
    ap.add_argument("--pick", default="ends", choices=["ends", "all"])
    ap.add_argument("--limit", type=float, default=60.0)
    ap.add_argument("--budget", type=float, default=1.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--tag", default="run")
    ap.add_argument("--out-root", default="/out")
    a = ap.parse_args()
    os.makedirs(a.out_root, exist_ok=True)
    if a.controls:
        return controls(a.out_root, a.workers)
    cs = cells(a.q, a.T)
    cl = cs
    if a.cells:
        want = [tuple(int(v) for v in c.split(",")) for c in a.cells.split("+") if c.strip()]
        cl = [c for c in cs if c in want]
    run_units(a.q, a.T, cl, a.pick, a.limit, a.budget, a.workers,
              os.path.join(a.out_root, "cpsat-%s.json" % a.tag))
    return 0


if __name__ == "__main__":
    sys.exit(main())
