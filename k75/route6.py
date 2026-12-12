# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k75 route 6: route 4 (k72/route4.py, imported unchanged) with a POSITIONAL profile cut.

Route 4 cuts a node of its union searches when the sorted vector of lower bounds v on the upper
slice sizes (t = 2, 3, 4) is dominated by no admissible profile of the cell.  It ignores WHICH
upper slice is small.  Route 6 also fixes that, in cells with a = b, by one more choice of frame.

The extra frame choice (q = 5).  Let K be a T-point Kakeya set in F_5^3, framed as in route48
step (2): a family of parallel planes with square sum >= thr, slices relabelled so the two
smallest, of sizes a <= b, sit at t = 0, 1.  Suppose a = b and some upper slice also has size b,
so K has (at least) three slices of the smallest size b, at positions p, q, r of F_5.  For
lambda = (r - p) / (q - p), which lies in {2, 3, 4}, the six orderings of (p, q, r) give the
values lambda, 1/lambda, 1 - lambda, 1/(1 - lambda), lambda/(lambda - 1), (lambda - 1)/lambda;
in F_5 these cover all of {2, 3, 4} (2 -> 1/2 = 3, 1 - 2 = 4; 3 -> 1/3 = 2; 4 -> 1 - 4 = 2).
So some ordering has lambda = 2, and the affine map t -> (t - p)/(q - p) sends p, q, r to
0, 1, 2.  (lambda_check() verifies this exhaustively for all 10 triples.)  Use that ordering in
step (2): the slices at t = 0, 1 still have the two smallest sizes (all three are b = a), so the
rest of route48 (A at an orbit representative, B a canonical translate) is unchanged, and now
|K_2| = b.  The maps used later, (t, x) -> (t, L x + p) and (t, x) -> (t, x + t w), keep every
slice size at its position.

Hence for a = b the per-position vector (|K_2|, |K_3|, |K_4|) lies in the ALLOWED set
    { every permutation of p : p an admissible profile not containing b }
  u { (b, s, s') : p = sorted(b, s, s') an admissible profile containing b, both orders of s, s' }.
For a < b (and for q != 5) ALLOWED is every permutation of every admissible profile, which is
exactly route 4's sorted test.  Route 4's argument then holds word for word with ALLOWED in place
of the profiles: v_t <= |K_t| at every node on the path to K's union, so v is dominated
componentwise by K's position vector, which is in ALLOWED.  A node whose v is dominated by no
vector of ALLOWED is cut.

Cell (9, 9) at T = 52, the costliest cell of the 52-point question, has the admissible profiles
(9, 9, 16) and (9, 10, 15) only; both contain b = 9, so route 6 demands |U_2| <= 9 at every node,
where route 4 accepted any one of the three upper slices being that small.

Nothing else changes: same orbit representatives, second slices, canonical test (so the per-cell
canonical counts must equal route 4's and route 3's), same finishing step and literal checks.
Node counts ("nodes") are deterministic, so route 6's nodes on a unit divided by route 4's nodes
on the same unit is an exact, machine-independent measure of the saving.

Spawn-safe like route 4: importing this module installs the cut; work6 re-installs it in every
worker before each task."""
import hashlib
import itertools
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR72 = os.path.join(ROOT, "k72")
for _p in (DIR72,):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import route4 as P4  # noqa: E402

R2 = P4.R2
R = P4.R
E = P4.E
if not hasattr(P4, "_route4_originals"):   # kept on route4 itself, so a second import of this
    P4._route4_originals = {"profiles_for": P4.profiles_for, "admissible": P4.admissible,
                            "work4": P4.work4, "statement": P4.statement}
ORIG = P4._route4_originals                 # file can never capture route 6's own functions
MODE = {"positional": True}
_ALLOWED = {}


def module_hash():
    with open(os.path.abspath(__file__), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def lambda_check(q=5):
    """For every 3-subset {p, r1, r2} of F_q: some ordering (p, q1, r) and the affine map
    t -> (t - p)/(q1 - p) send it to (0, 1, 2).  Returns (all_ok, number of triples)."""
    n = 0
    for S in itertools.combinations(range(q), 3):
        n += 1
        ok = False
        for p, q1, r in itertools.permutations(S):
            inv = pow((q1 - p) % q, q - 2, q)
            if ((r - p) * inv) % q == 2 % q:
                ok = True
                break
        if not ok:
            return False, n
    return True, n


def allowed_vectors(q, m, a, b, T):
    """Per-position vectors (s_2, ..., s_(q-1)) allowed by route 6 (see the module text)."""
    key = (q, m, a, b, T)
    if key not in _ALLOWED:
        out = set()
        for p in ORIG["profiles_for"](q, m, a, b, T):
            if q == 5 and a == b and b in p:
                rest = list(p)
                rest.remove(b)
                for perm in itertools.permutations(rest):
                    out.add((b,) + tuple(perm))
            else:
                for perm in itertools.permutations(p):
                    out.add(tuple(perm))
        _ALLOWED[key] = sorted(out)
    return _ALLOWED[key]


def profiles_for6(q, m, a, b, T):
    if MODE["positional"]:
        return allowed_vectors(q, m, a, b, T)
    return ORIG["profiles_for"](q, m, a, b, T)


def admissible6(v, allowed):
    if not MODE["positional"]:
        return ORIG["admissible"](v, allowed)
    for w in allowed:
        for x, y in zip(v, w):
            if x > y:
                break
        else:
            return True
    return False


def set_mode(positional):
    MODE["positional"] = bool(positional)


def install6(positional=True):
    P4.install()
    P4.profiles_for = profiles_for6
    P4.admissible = admissible6
    P4.work4 = work6
    P4.statement = statement6
    set_mode(positional)


def work6(task):
    install6(True)
    r = ORIG["work4"](task)
    r["runner"] = "k75/route6"
    r["positional"] = MODE["positional"]
    r["pruned"] = bool(r.get("pruned")) and P4.profiles_for is profiles_for6
    if task[0] == "unit" and r.get("status") == "done" and task[10]:
        try:
            R.write_json(R.unit_path(task[10], task[5], task[6], task[7]), r)
        except Exception:
            r["write_error"] = "rewrite failed"
    return r


def statement6(T, controls_ok, by_cell, tot, cl_all, sample):
    s = ORIG["statement"](T, controls_ok, by_cell, tot, cl_all, sample)
    return s.replace("(route 4: route48 at KMAX", "(route 6: route48 at KMAX").replace(
        "with the profile prune)", "with the positional profile prune)")


install6(True)


# ---------------------------------------------------------------- targeted control

def _cell_closure(q, m, T, a, b, seconds):
    """All allowed hits of ONE cell in F_q^(m+1) (m = 1), closed under AGL(2, q)."""
    P4.install()
    R2.patch()
    sp = E.Space(q, m)
    gens = sp.gl_generators()
    classes = R.slice_line_classes(sp)
    thr = R.threshold(q, m + 1, T)
    clock = E.Clock(time.time() + seconds)
    reps = E.reps_with_zero(sp, a, gens, clock)
    hits = []
    tot = {k: 0 for k in ("hits_total", "hits_allowed", "hits_literal_fail", "out_of_range",
                          "literal_not_almost", "horizontal_mismatch",
                          "survivor_without_union", "survivors", "canonical", "unions")}
    for i, A in enumerate(reps):
        rec = R.run_unit(sp, classes, a, b, A, T, thr, clock, literal=True, keep=0,
                         collect=hits, rec=R.new_rec(a, b, i, A))
        for k in tot:
            tot[k] += rec.get(k, 0)
    pts2, index2, _ = R.full_geometry(q, 2)
    masks = {sum(1 << index2[tuple(p)] for p in P) for al, P in hits if al}
    clo = R.closure_2d(masks, q)
    return clo, tot, len(reps)


def control6(seconds=1800.0, Ts=(17, 18, 19, 20, 21, 22, 23)):
    """In F_5^2, for every cell with a = b: the AGL(2, 5) closure of the allowed hits of that
    cell must be the same with route 4's sorted cut and route 6's positional cut.  Every set
    whose frame lands in the cell has a frame with the third smallest slice at t = 2 when its
    profile contains b, so the closures must agree.  "bites" counts cells where ALLOWED is a
    proper subset of the sorted test (the control is informative only there)."""
    t0 = time.time()
    lam_ok, lam_n = lambda_check(5)
    out = {"lambda_check_ok": lam_ok, "lambda_triples": lam_n, "cells": [], "ok": lam_ok,
           "bites": 0, "bites_nonempty": 0}
    q, m = 5, 1
    for T in Ts:
        thr = R.threshold(q, m + 1, T)
        for a, b in R.cells(q, m, T, thr):
            if a != b:
                continue
            profs = ORIG["profiles_for"](q, m, a, b, T)
            allowed = allowed_vectors(q, m, a, b, T)
            perms = sorted({tuple(x) for p in profs for x in itertools.permutations(p)})
            bites = allowed != perms
            left = max(30.0, seconds - (time.time() - t0))
            try:
                set_mode(False)
                c4, t4, nreps = _cell_closure(q, m, T, a, b, left / 2)
                set_mode(True)
                c6, t6, _ = _cell_closure(q, m, T, a, b, left / 2)
                timeout = False
            except E.Timeout:
                c4, t4, c6, t6, nreps, timeout = set(), {}, set(), {}, 0, True
            finally:
                set_mode(True)
            same = (c4 == c6) and not timeout
            clean = all(t.get(k, 0) == 0 for t in (t4, t6)
                        for k in ("hits_literal_fail", "out_of_range", "literal_not_almost",
                                  "horizontal_mismatch", "survivor_without_union"))
            rec = {"T": T, "a": a, "b": b, "reps": nreps, "profiles": [list(p) for p in profs],
                   "allowed": [list(w) for w in allowed], "bites": bites,
                   "closure_route4": len(c4), "closure_route6": len(c6), "equal": same,
                   "clean": clean, "timeout": timeout, "totals_route4": t4,
                   "totals_route6": t6}
            out["cells"].append(rec)
            if bites:
                out["bites"] += 1
                if c4:
                    out["bites_nonempty"] += 1
            out["ok"] = bool(out["ok"] and same and clean)
    out["seconds"] = round(time.time() - t0, 1)
    out["route6_sha256"] = module_hash()
    return out


def main(argv=None):
    install6(True)
    rc = P4.main(argv)
    return rc


if __name__ == "__main__":
    sys.exit(main())
