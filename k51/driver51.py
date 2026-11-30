# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51: finish the k50 exact search (is Dvir's 45-point almost Kakeya set smallest in F_5^3?)
split into resumable work units.

k50 (k50/exact50.py, committed at kakeya-small-fields@ba8d57e) proved at the publish gate that
no almost Kakeya set in F_5^3 with at most 44 points has a smallest slice of at most 5 points.
What is left are the cells (a, b) = (smallest slice, second smallest slice) with
a in {6, 7, 8} and a + 4 b <= 44:
  (6,6) (6,7) (6,8) (6,9) (7,7) (7,8) (7,9) (8,8) (8,9).
A work unit is one (a, b, i): the i-th AGL(2,5)-orbit representative A of a-subsets (in the
deterministic order of exact50.reps_with_zero) at slice 0, every admissible B of size b at
slice 1, and exact50.best_rest for the rest, with T = 44 held fixed (no lowering of T; every
set found is recorded and checked line by line).  This is exactly the inner loop of
exact50.search() for that A and b; only exact50's own functions do the mathematics.
If every unit of every cell finishes with no set found, then together with k50 part a no
almost Kakeya set in F_5^3 has at most 44 points, i.e. Dvir's 45 is the minimum.

Command line (long runs): worker k of W takes the representatives with index % W == k and
appends every finished unit to OUT/k51-w<k>.jsonl (fsynced), so a restart skips finished
units.  The gate tests call run_units() directly with a deadline."""
import argparse
import hashlib
import json
import os
import platform
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(os.path.dirname(HERE), "k50")):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

import exact50 as E  # noqa: E402

Q, M, T = 5, 2, 44
CELLS = [(6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8), (7, 9), (8, 8), (8, 9)]


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def exact50_sha256():
    with open(E.__file__, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def found_record(sp, A, B, res, a, b):
    rest, choice, masks = res
    pts = set()
    for x in E.bits(A):
        pts.add((0,) + sp.co[x])
    for x in E.bits(B):
        pts.add((1,) + sp.co[x])
    for i, t in enumerate(range(2, Q)):
        for x in E.bits(masks[i]):
            pts.add((t,) + sp.co[x])
    return {"claimed": a + b + rest, "size": len(pts),
            "literal_ok": E.literal_check(Q, M, pts),
            "points": sorted(list(p) for p in pts)}


def run_unit(sp, A, a, b, clock, st):
    """Fills st (b_sets, canonical, searched_nodes, found).  May raise E.Timeout, in which
    case st holds the partial counts and the unit does not count as done."""
    A_els = E.bits(A)
    need = []
    for u in range(sp.N):
        mk = 0
        for x in A_els:
            mk |= 1 << sp.add[x][u]
        need.append(mk)
    budget = T - a - b
    for B in E.enum_B(sp.N, b, need, clock):
        st["b_sets"] += 1
        if not E.canonical_translate(sp, B):
            continue
        st["canonical"] += 1
        n0 = clock.nodes
        res = E.best_rest(sp, A_els, B, budget, b, clock)
        st["searched_nodes"] += clock.nodes - n0
        if res is not None:
            st["found"].append(found_record(sp, A, B, res, a, b))


def controls():
    """Same code, proved answers: F_3^3 minimum 12 (k45), F_5^2 minimum 15."""
    out = {}
    for q, m, Tc in ((3, 2, 11), (3, 2, 12), (5, 1, 14), (5, 1, 15)):
        r = E.search(q, m, Tc, max_seconds=120.0)
        out["q%d_m%d_T%d" % (q, m, Tc)] = {"complete": r["complete"],
                                           "best_found": r["best_found"],
                                           "literal_ok": r.get("literal_ok")}
    ok = (out["q3_m2_T11"]["complete"] and out["q3_m2_T11"]["best_found"] is None
          and out["q3_m2_T12"]["best_found"] == 12 and bool(out["q3_m2_T12"]["literal_ok"])
          and out["q5_m1_T14"]["complete"] and out["q5_m1_T14"]["best_found"] is None
          and out["q5_m1_T15"]["best_found"] == 15 and bool(out["q5_m1_T15"]["literal_ok"]))
    return out, bool(ok)


class Reps:
    """Orbit representatives per a, computed once (deterministic order)."""

    def __init__(self, sp):
        self.sp = sp
        self.gens = sp.gl_generators()
        self.cache = {}
        self.info = {}

    def get(self, a, clock=None):
        if a not in self.cache:
            t0 = time.time()
            self.cache[a] = E.reps_with_zero(self.sp, a, self.gens, clock)
            self.info[a] = {"count": len(self.cache[a]), "seconds": round(time.time() - t0, 2)}
        return self.cache[a]


def run_units(plan, deadline, reps=None):
    """plan: list of (a, b, rep_list or None for all, seconds_cap or None).  Runs units in
    order until the overall deadline (a unit cut off by a deadline is reported as partial).
    Returns (done_units, partial_units, reps_info)."""
    sp = E.Space(Q, M) if reps is None else reps.sp
    reps = reps or Reps(sp)
    done, partial = [], []
    for a, b, rep_list, cap in plan:
        if time.time() >= deadline:
            break
        cell_deadline = deadline if cap is None else min(deadline, time.time() + cap)
        try:
            R = reps.get(a, E.Clock(cell_deadline))
        except E.Timeout:
            partial.append({"a": a, "b": b, "rep": None, "why": "reps timed out"})
            continue
        idx = list(range(len(R))) if rep_list is None else [i for i in rep_list if 0 <= i < len(R)]
        for i in idx:
            if time.time() >= cell_deadline:
                break
            st = {"b_sets": 0, "canonical": 0, "searched_nodes": 0, "found": []}
            clock = E.Clock(cell_deadline)
            t0 = time.time()
            rec = {"a": a, "b": b, "rep": i, "A": R[i], "reps_total": len(R)}
            try:
                run_unit(sp, R[i], a, b, clock, st)
            except E.Timeout:
                rec.update(st)
                rec["seconds"] = round(time.time() - t0, 2)
                partial.append(rec)
                break
            rec.update(st)
            rec["seconds"] = round(time.time() - t0, 2)
            done.append(rec)
    return done, partial, reps.info


def done_units(path):
    have = set()
    if os.path.exists(path):
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except ValueError:
                    continue  # a line cut short by a kill; that unit is simply redone
                if r.get("kind") == "unit":
                    have.add((r["a"], r["b"], r["rep"]))
    return have


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--controls-only", action="store_true")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    sha = exact50_sha256()
    if args.controls_only:
        c, ok = controls()
        print(json.dumps({"exact50_sha256": sha, "controls": c, "controls_ok": ok}))
        return 0 if ok else 1
    path = os.path.join(args.out, "k51-w%d.jsonl" % args.worker)
    have = done_units(path)
    out = open(path, "a")

    def emit(r):
        out.write(json.dumps(r) + "\n")
        out.flush()
        os.fsync(out.fileno())

    c, ok = controls()
    emit({"kind": "start", "worker": args.worker, "workers": args.workers,
          "exact50_sha256": sha, "python": platform.python_version(),
          "host": platform.node(), "at": now(), "units_already_done": len(have),
          "controls": c, "controls_ok": ok})
    if not ok:
        emit({"kind": "stop", "why": "controls failed", "at": now()})
        return 1
    sp = E.Space(Q, M)
    reps = Reps(sp)
    clock = E.Clock(time.time() + 10 ** 9)
    seen_a = set()
    for a, b in CELLS:
        R = reps.get(a)
        if a not in seen_a:
            seen_a.add(a)
            emit({"kind": "reps", "a": a, "count": len(R), "masks": R,
                  "seconds": reps.info[a]["seconds"]})
        for i, A in enumerate(R):
            if i % args.workers != args.worker or (a, b, i) in have:
                continue
            st = {"b_sets": 0, "canonical": 0, "searched_nodes": 0, "found": []}
            t0 = time.time()
            run_unit(sp, A, a, b, clock, st)
            rec = {"kind": "unit", "a": a, "b": b, "rep": i, "A": A, "reps_total": len(R),
                   "seconds": round(time.time() - t0, 2)}
            rec.update(st)
            emit(rec)
    emit({"kind": "end", "worker": args.worker, "at": now()})
    out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
