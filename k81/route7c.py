# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k81 route 7c: route 7 (k79/route7.py) with its depth-first search run by a C kernel.

What changes.  route7.leaves7 does two things for one pair of slices (A, B): it builds the option
lists, orders, admissible profiles and allowed vectors (cheap), then runs a depth-first search
over the 25 non-horizontal directions (nearly all of the time: about 3 x 10^8 nodes per unit of
cell (9,9) at T = 52, at roughly 5 to 9 x 10^4 nodes a second in CPython).  leaves7c keeps the
first part word for word and hands the second to kak81.c, which is the same search written
again in C (see that file).  It yields the same leaves in the same order, adds the same number
of steps to the unit's Deadline, and counts the same cuts, so every number in a unit file must
come out identical to route 7's.  That identity is the test of this module; the speed is its
purpose.

With positional = False the search is k71/kak71.leaves71's (route 3's), so one kernel serves
both; the mode is read from the environment variable KAK81_POSITIONAL ("0" = off) in every
worker.

What does not change: the mathematics.  Route 7c is route 7, not a new program.  A floor still
needs a second program from the other lineage (routes 4/6) covering every unit.

If the kernel cannot be used for a pair (library missing, sizes outside its limits, leaf buffer
too small twice, a Deadline without the expected fields), leaves7c runs route7.leaves7 itself
for that pair and counts it (py_fallbacks); control8 fails if that ever happened in it.

control8() compares, pair by pair, leaves7c with the Python search (route7.leaves7, and
kak71.leaves71 with the positional cut off): every canonical pair of the small cases F_5^2 at
T = 17, 18, 19 and F_3^3 at T = 13, 15, 16, and a sample of pairs of real cells of F_5^3;
then the AGL(2,5) closures of the hits in F_5^2 (as k79's control7).

Run: python route7c.py --out DIR --T 52 [--workers 4] [--hours 11] [--cells "9,9"]
                       [--reverse] [--sample N] [--unit-cap SECONDS]      (the kak68 options)"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR79 = os.path.join(ROOT, "k79")
for _p in (HERE, DIR79):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kern81 as C8  # noqa: E402  (standard library only)
import route7 as R   # noqa: E402  (k79; imports k71 -> k68 -> k64 -> k52/k58/k60)

P, H, K = R.P, R.H, R.K
I = H.I
OutOfTime = I.OutOfTime
ENV = "KAK81_POSITIONAL"
FAR = 10 * 365 * 86400.0
STATE8 = {"kernel_calls": 0, "py_fallbacks": 0, "reasons": {}, "announced": False}
_PROF = {}
_REAL = {}


def env_positional():
    return os.environ.get(ENV, "1") != "0"


def profiles_for(q, n, a, b, T, thr):
    """kak71.admissible_profiles, remembered (a pure function of its arguments)."""
    key = (q, n, a, b, T, thr)
    if key not in _PROF:
        _PROF[key] = P.admissible_profiles(q, n, a, b, T, thr)
    return _PROF[key]


def _t_end(deadline):
    t = getattr(deadline, "t_end", None)
    if isinstance(t, (int, float)) and not isinstance(t, bool):
        return float(t)
    left = getattr(deadline, "left", None)
    if callable(left):
        try:
            return time.time() + float(left())
        except Exception:
            return None
    return None


def _fallback(reason):
    STATE8["py_fallbacks"] += 1
    STATE8["reasons"][reason] = STATE8["reasons"].get(reason, 0) + 1
    R.STATE7["calls"] -= 1      # route7.leaves7 counts this call again


def leaves7c(geo, A, Bmask, b, budget, deadline):
    """route7.leaves7 with its search in C.  T = budget + |A| + b."""
    R.STATE7["calls"] += 1
    if not STATE8["announced"]:
        STATE8["announced"] = True
        print("k81 leaves7c active in pid %d (positional=%s, kernel=%s)" % (
            os.getpid(), R.MODE["positional"], C8.load() is not None), flush=True)
    q, n = geo.q, geo.n
    a = len(A)
    T = budget + a + b
    thr = K.threshold(q, geo.m + 1, T)
    profiles = profiles_for(q, n, a, b, T, thr)
    if not profiles:
        return
    positional = bool(R.MODE["positional"]) and q == 5 and a == b
    allowed = R.allowed_vectors(q, n, a, b, T, thr) if positional else None
    ts = list(range(2, q))
    nt = len(ts)
    opts = []
    for u in range(n):
        o = []
        for x in A:
            if (Bmask >> geo.plus[x][u]) & 1:
                o.append(tuple(1 << geo.plus[x][geo.times[t][u]] for t in ts))
        if not o:
            return
        opts.append(o)
    if nt == 0:
        yield ()
        return
    steps0 = getattr(deadline, "steps", None)
    t_end = _t_end(deadline)
    reason = None
    if C8.load() is None:
        reason = "no_kernel"
    elif not isinstance(steps0, int) or isinstance(steps0, bool) or t_end is None:
        reason = "deadline_fields"
    elif n > C8.MAXN or nt > C8.MAXNT or max(len(o) for o in opts) > C8.MAXOPT:
        reason = "sizes"
    if reason is None:
        order, pos, U, scan = C8.prep(n, nt, opts)
        status, nodes, cuts, pos_cuts, found = C8.run(
            n, nt, b, budget, opts, order, pos, U, scan, profiles, allowed, steps0, t_end)
        if status == 0 or status == 1:
            STATE8["kernel_calls"] += 1
            deadline.steps += nodes
            R.STATE7["cuts"] += cuts
            R.STATE7["pos_cuts"] += pos_cuts
            if status == 1:
                R.STATE7["nodes"] += nodes - 1
                raise OutOfTime()
            R.STATE7["nodes"] += nodes
            for S in found:
                yield S
            return
        reason = "kernel_status_%d" % status
    _fallback(reason)
    yield from R.leaves7(geo, A, Bmask, b, budget, deadline)


def install7c(positional=True):
    K.leaves = leaves7c
    H._work = _work7c
    R.set_mode(positional)


def _work7c(task):
    install7c(env_positional())
    c0, p0, n0 = R.STATE7["cuts"], R.STATE7["pos_cuts"], R.STATE7["nodes"]
    k0, f0 = STATE8["kernel_calls"], STATE8["py_fallbacks"]
    r = R.ORIG_WORK(task)
    if isinstance(r, dict):
        r["pruned"] = K.leaves is leaves7c
        r["positional"] = R.MODE["positional"]
        r["prune_cuts"] = R.STATE7["cuts"] - c0
        r["pos_cuts"] = R.STATE7["pos_cuts"] - p0
        r["nodes7"] = R.STATE7["nodes"] - n0
        r["kernel_calls"] = STATE8["kernel_calls"] - k0
        r["py_fallbacks"] = STATE8["py_fallbacks"] - f0
        r["kernel"] = "k81/kak81.c sha256 %s" % (C8.source_hash(),)
        r["pid"] = os.getpid()
        if r.get("kind") == "unit":
            r["runner"] = ("k81/route7c (k79 route 7 with its search in C, in every worker)"
                           if R.MODE["positional"] else
                           "k81/route7c positional off (k71 leaves71's search in C, in every "
                           "worker)")
            out_dir = task[10] if len(task) > 10 else None
            sub = {"done": "units", "partial": "partial"}.get(r.get("status"))
            if out_dir and sub:
                try:   # kak68._work wrote the file before these fields existed
                    H.G._write_json(os.path.join(out_dir, sub, "%d-%d-%d.json" % (
                        r["a"], r["b"], r["rep_index"])), r)
                except Exception:
                    r["write_error"] = "rewrite failed"
    return r


install7c(env_positional())


# ---------------------------------------------------------------- control8: pair by pair

def compare_pair(geo, A, B, b, budget, positional=True, py_seconds=120.0):
    """One pair (A, B): leaves7c against the Python search.  positional=True compares with
    route7.leaves7; False compares (positional cut off) with kak71.leaves71."""
    R.set_mode(positional)
    try:
        d2 = I.Deadline(time.time() + FAR)
        s = dict(R.STATE7)
        k0, f0 = STATE8["kernel_calls"], STATE8["py_fallbacks"]
        Lc = list(leaves7c(geo, A, B, b, budget, d2))
        c = {"steps": d2.steps, "nodes": R.STATE7["nodes"] - s["nodes"],
             "cuts": R.STATE7["cuts"] - s["cuts"],
             "pos_cuts": R.STATE7["pos_cuts"] - s["pos_cuts"], "leaves": len(Lc)}
        used = STATE8["kernel_calls"] - k0 == 1 and STATE8["py_fallbacks"] == f0
        d1 = I.Deadline(time.time() + py_seconds)
        try:
            if positional:
                s = dict(R.STATE7)
                Lp = list(R.leaves7(geo, A, B, b, budget, d1))
                p = {"steps": d1.steps, "nodes": R.STATE7["nodes"] - s["nodes"],
                     "cuts": R.STATE7["cuts"] - s["cuts"],
                     "pos_cuts": R.STATE7["pos_cuts"] - s["pos_cuts"], "leaves": len(Lp)}
            else:
                c0 = P.STATE["cuts"]
                Lp = list(P.leaves71(geo, A, B, b, budget, d1))
                p = {"steps": d1.steps, "nodes": d1.steps, "cuts": P.STATE["cuts"] - c0,
                     "pos_cuts": 0, "leaves": len(Lp)}
        except OutOfTime:
            return {"status": "python_slow", "used_kernel": used, "c": c}
        equal = Lc == Lp and c == p
        return {"status": "compared", "equal": equal, "used_kernel": used, "c": c, "p": p,
                "leaves_equal": Lc == Lp}
    finally:
        R.set_mode(env_positional())


def _tally(rec, r, where):
    rec["pairs"] += 1
    if r.get("used_kernel"):
        rec["kernel_pairs"] += 1
    if r["status"] == "python_slow":
        rec["python_slow"] += 1
        return
    rec["compared"] += 1
    rec["nodes"] += r["p"]["nodes"]
    rec["leaves"] += r["p"]["leaves"]
    rec["cuts"] += r["p"]["cuts"]
    rec["pos_cuts"] += r["p"]["pos_cuts"]
    if not r["equal"]:
        rec["mismatch"] += 1
        if len(rec["examples"]) < 3:
            rec["examples"].append({"where": where, "c": r["c"], "p": r["p"],
                                    "leaves_equal": r["leaves_equal"]})


def _new_rec(**kw):
    rec = {"pairs": 0, "kernel_pairs": 0, "compared": 0, "python_slow": 0, "mismatch": 0,
           "nodes": 0, "leaves": 0, "cuts": 0, "pos_cuts": 0, "complete": False,
           "examples": []}
    rec.update(kw)
    return rec


def _small_pairs(q, m, T, far):
    geo = I.Geometry(q, m)
    group = geo.affine_group()
    thr = K.threshold(q, m + 1, T)
    reps = {}
    for a, b in K.cells58(q, m, T, thr):
        if a not in reps:
            reps[a] = I.orbit_reps(geo, a, group, far)
        for A in reps[a]:
            for B in I.admissible_B(geo, A, b, far):
                if I.is_canonical(geo, B):
                    yield geo, a, b, tuple(A), B


def equiv_small(q, m, T, positional=True, seconds=300.0):
    """Every canonical pair of every cell of the small case (q, m, T)."""
    t0 = time.time()
    rec = _new_rec(q=q, m=m, T=T, positional=positional)
    far = I.Deadline(time.time() + FAR)
    stopped = False
    for geo, a, b, A, B in _small_pairs(q, m, T, far):
        if time.time() - t0 > seconds:
            stopped = True
            break
        _tally(rec, compare_pair(geo, A, B, b, T - a - b, positional), [a, b, list(A), B])
    rec["complete"] = not stopped
    rec["seconds"] = round(time.time() - t0, 2)
    return rec


def _real(a):
    if "geo" not in _REAL:
        geo = I.Geometry(5, 2)
        _REAL["geo"], _REAL["group"] = geo, geo.affine_group()
    if a not in _REAL:
        _REAL[a] = I.orbit_reps(_REAL["geo"], a, _REAL["group"], None)
    return _REAL["geo"], _REAL[a]


def equiv_real(T, a, b, rep_index, max_pairs, positional=True, seconds=240.0, py_seconds=120.0):
    """The first canonical pairs of one unit of a real cell of F_5^3 (a sample, by time)."""
    t0 = time.time()
    rec = _new_rec(q=5, m=2, T=T, a=a, b=b, rep_index=rep_index, positional=positional,
                   max_pairs=max_pairs)
    geo, reps = _real(a)
    A = tuple(reps[rep_index])
    far = I.Deadline(time.time() + FAR)
    stopped = False
    for B in I.admissible_B(geo, A, b, far):
        if not I.is_canonical(geo, B):
            continue
        if rec["pairs"] >= max_pairs or time.time() - t0 > seconds:
            stopped = True
            break
        _tally(rec, compare_pair(geo, A, B, b, T - a - b, positional, py_seconds), [a, b, B])
    rec["complete"] = not stopped       # True only when the unit has fewer pairs than the cap
    rec["seconds"] = round(time.time() - t0, 2)
    return rec


SMALL_PLAN = ((5, 1, 17), (5, 1, 18), (5, 1, 19), (3, 2, 13), (3, 2, 15), (3, 2, 16))
REAL_PLAN = (   # T, a, b, unit, pairs at most, positional, seconds
    (52, 9, 9, 1, 1500, True, 420.0),
    (52, 9, 9, 1, 400, False, 240.0),
    (52, 8, 9, 0, 400, True, 240.0),
    (51, 9, 9, 2, 600, True, 240.0),
    (52, 7, 10, 3, 200, True, 180.0),
    (51, 8, 8, 5, 300, True, 180.0),
)


def control8(real=True, closure_seconds=600.0):
    """Leaves, steps and cuts of leaves7c equal the Python search's on every compared pair; the
    kernel was really used and never fell back; the hit closures in F_5^2 agree."""
    t0 = time.time()
    out = {"small": [], "real": [], "closure": [], "ok": False, "error": None}
    C8.load()
    out["kernel"] = C8.info()
    if not out["kernel"]["available"]:
        out["error"] = "kernel not available: %s" % (out["kernel"]["error"],)
        return out
    k0, f0 = STATE8["kernel_calls"], STATE8["py_fallbacks"]
    try:
        install7c(True)
        for q, m, T in SMALL_PLAN:
            for positional in (True, False):
                out["small"].append(equiv_small(q, m, T, positional))
        if real:
            for T, a, b, i, cap, positional, secs in REAL_PLAN:
                out["real"].append(equiv_real(T, a, b, i, cap, positional, secs))
        for T in (17, 18, 19):
            rec = {"T": T}
            try:
                r3, c3 = R._closure_run(P.leaves71, False, T, closure_seconds)
                r8, c8 = R._closure_run(leaves7c, True, T, closure_seconds)
                keys = list(getattr(H, "MISMATCH_KEYS", ()))
                rec["complete"] = bool(r3.get("complete") and r8.get("complete"))
                rec["closure_route3"], rec["closure_route7c"] = len(c3), len(c8)
                rec["equal"] = c3 == c8
                rec["clean"] = (all(r3.get(k, 0) == 0 for k in keys)
                                and all(r8.get(k, 0) == 0 for k in keys))
                rec["hits_route3"] = (r3.get("hits_total"), r3.get("hits_allowed"))
                rec["hits_route7c"] = (r8.get("hits_total"), r8.get("hits_allowed"))
            except Exception as exc:
                rec.update({"complete": False, "equal": False, "clean": False,
                            "error": repr(exc)[:500]})
            finally:
                install7c(env_positional())
            out["closure"].append(rec)
    except Exception as exc:
        out["error"] = repr(exc)[:800]
    finally:
        install7c(env_positional())
    out["kernel_calls"] = STATE8["kernel_calls"] - k0
    out["py_fallbacks"] = STATE8["py_fallbacks"] - f0
    out["fallback_reasons"] = dict(STATE8["reasons"])
    recs = out["small"] + out["real"]
    out["pairs_compared"] = sum(r["compared"] for r in recs)
    out["mismatches"] = sum(r["mismatch"] for r in recs)
    out["nodes_compared"] = sum(r["nodes"] for r in recs)
    out["pos_cuts_compared"] = sum(r["pos_cuts"] for r in recs)
    out["python_slow"] = sum(r["python_slow"] for r in recs)
    small_ok = (len(out["small"]) == 2 * len(SMALL_PLAN)
                and all(r["complete"] and r["mismatch"] == 0 and r["python_slow"] == 0
                        and r["compared"] > 0 for r in out["small"]))
    real_ok = (not real) or (len(out["real"]) == len(REAL_PLAN)
                             and all(r["mismatch"] == 0 and r["compared"] > 0
                                     for r in out["real"]))
    closure_ok = (len(out["closure"]) == 3
                  and all(r.get("complete") and r.get("equal") and r.get("clean")
                          for r in out["closure"])
                  and any(r.get("closure_route3", 0) > 0 for r in out["closure"]))
    out["small_ok"], out["real_ok"], out["closure_ok"] = small_ok, real_ok, closure_ok
    out["ok"] = bool(out["error"] is None and small_ok and real_ok and closure_ok
                     and out["mismatches"] == 0 and out["kernel_calls"] > 0
                     and out["py_fallbacks"] == 0
                     and (out["pos_cuts_compared"] > 0 or not real))
    out["seconds"] = round(time.time() - t0, 1)
    return out


def main(argv=None):
    install7c(env_positional())
    print("k81: route 7c = kak68 with leaves7c (k79 route 7, search in kak81.c) in every "
          "worker; positional=%s kernel=%s" % (R.MODE["positional"], C8.info()), flush=True)
    return H.main(argv)


if __name__ == "__main__":
    sys.exit(main())
