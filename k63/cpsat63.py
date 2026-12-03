# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k63: look for a Kakeya set in F_q^n smaller than the best known, with CP-SAT.

For F_5^3 the best known Kakeya set has 53 points (AlphaEvolve, arXiv:2511.02864) and the best
lower bound is 46 (MV2's k58/k59, release v1.55.0 of this repository; 47 is being checked by
k60/k61/k62).  This program asks the CP-SAT solver (OR-Tools) for a Kakeya set with at most
--max-size points, minimising the size.

Model.  One Boolean x_p per point p of F_q^n.  For each of the (q^n - 1)/(q - 1) directions d
and each of the q^(n-1) lines L with direction d, a Boolean y_(d,L) with y_(d,L) -> x_p for
every p on L; for each d, at least one y_(d,L) is true.  So the true x_p form a set containing a
full line in every direction, which is exactly a Kakeya set.  Symmetry: a Kakeya set has a line
in the first direction; translating it through the origin keeps it Kakeya and of the same size,
so that line is fixed (--no-fix turns this off).

Every solution the solver reports is re-checked literally (is_kakeya, independent of the model)
and written at once to <out>/solutions.jsonl and, if smallest so far, <out>/best.json; at the end
<out>/done.json holds the solver status, the best size, the bound and the wall time.  A solution
with fewer points than the best known would be a new record and must be checked by hand.

Usage: python cpsat63.py --q 5 --n 3 --max-size 0 --seconds 28800 --workers 4 --out out
       (--max-size 0: no cap, minimise and log every improving solution)
       python cpsat63.py --control   (F_3^2 must give the known minimum 7, proved optimal)"""
import argparse
import itertools
import json
import os
import sys
import time

MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def all_points(q, n):
    return list(itertools.product(range(q), repeat=n))


def directions(q, n):
    return [v for v in itertools.product(range(q), repeat=n)
            if any(v) and [c for c in v if c][0] == 1]


def lines_of(q, n, d):
    """The q^(n-1) lines with direction d, each as a sorted tuple of points."""
    seen, out = set(), []
    for p in all_points(q, n):
        if p in seen:
            continue
        L = tuple(sorted(tuple((p[j] + s * d[j]) % q for j in range(n)) for s in range(q)))
        seen.update(L)
        out.append(L)
    return out


def is_kakeya(q, n, pts):
    S = set(tuple(p) for p in pts)
    for d in directions(q, n):
        if not any(all(tuple((x[j] + s * d[j]) % q for j in range(n)) in S for s in range(q))
                   for x in S):
            return False
    return True


def build(q, n, max_size, fix=True):
    from ortools.sat.python import cp_model
    model = cp_model.CpModel()
    P = all_points(q, n)
    idx = {p: i for i, p in enumerate(P)}
    x = [model.NewBoolVar("x%d" % i) for i in range(len(P))]
    D = directions(q, n)
    for k, d in enumerate(D):
        ys = []
        for L in lines_of(q, n, d):
            y = model.NewBoolVar("")
            for p in L:
                model.AddImplication(y, x[idx[p]])
            ys.append(y)
            if fix and k == 0 and tuple([0] * n) in L:
                model.Add(y == 1)
        model.AddBoolOr(ys)
    if max_size is not None:
        model.Add(sum(x) <= max_size)
    model.Minimize(sum(x))
    return model, x, P


def solve(q, n, max_size, seconds, workers, out_dir, seed=0, fix=True, log=print):
    from ortools.sat.python import cp_model
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    model, x, P = build(q, n, max_size, fix)
    state = {"best": None, "count": 0}

    class CB(cp_model.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__()

        def on_solution_callback(self):
            pts = [P[i] for i in range(len(P)) if self.Value(x[i])]
            ok = is_kakeya(q, n, pts)
            state["count"] += 1
            rec = {"size": len(pts), "kakeya_literal": ok, "seconds": round(time.time() - t0, 1),
                   "bound": self.BestObjectiveBound(), "points": [list(p) for p in pts]}
            with open(os.path.join(out_dir, "solutions.jsonl"), "a") as fh:
                fh.write(json.dumps(rec) + "\n")
            if ok and (state["best"] is None or len(pts) < state["best"]["size"]):
                state["best"] = rec
                with open(os.path.join(out_dir, "best.json"), "w") as fh:
                    json.dump(dict(rec, q=q, n=n, made_with=MADE), fh, indent=1)
            log("%7.1fs solution %d: size %d kakeya=%s bound %.1f" % (
                time.time() - t0, state["count"], len(pts), ok, self.BestObjectiveBound()))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(seconds)
    try:
        solver.parameters.num_workers = int(workers)
    except Exception:
        solver.parameters.num_search_workers = int(workers)
    solver.parameters.random_seed = int(seed)
    status = solver.Solve(model, CB())
    done = {"q": q, "n": n, "max_size": max_size, "fix": fix, "seconds_limit": seconds,
            "workers": workers, "seed": seed, "status": solver.StatusName(status),
            "best_size": None if state["best"] is None else state["best"]["size"],
            "bound": solver.BestObjectiveBound(), "solutions": state["count"],
            "wall": round(time.time() - t0, 1), "made_with": MADE,
            "statement": None}
    st = done["status"]
    if st == "INFEASIBLE":
        done["statement"] = "no Kakeya set in F_%d^%d with at most %s points (solver proof, uncertified)" % (
            q, n, max_size)
    elif st == "OPTIMAL":
        done["statement"] = "smallest Kakeya set in F_%d^%d has %s points (solver proof, uncertified)" % (
            q, n, done["best_size"])
    with open(os.path.join(out_dir, "done.json"), "w") as fh:
        json.dump(done, fh, indent=1)
    log(json.dumps(done))
    return done


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--q", type=int, default=5)
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--max-size", type=int, default=52)
    ap.add_argument("--seconds", type=float, default=3600.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="k63-out")
    ap.add_argument("--no-fix", action="store_true")
    ap.add_argument("--control", action="store_true")
    a = ap.parse_args(argv)
    if a.control:
        d = solve(3, 2, None, 120, a.workers, os.path.join(a.out, "control-F3-2"), fix=True)
        ok = d["status"] == "OPTIMAL" and d["best_size"] == 7
        print("CONTROL F_3^2:", "ok" if ok else "FAILED", d["status"], d["best_size"])
        return 0 if ok else 1
    solve(a.q, a.n, a.max_size if a.max_size > 0 else None, a.seconds, a.workers, a.out,
          seed=a.seed, fix=not a.no_fix)
    return 0


if __name__ == "__main__":
    sys.exit(main())
