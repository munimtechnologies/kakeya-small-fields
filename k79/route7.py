# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k79 route 7: route 3 (k71/kak71.py on k68/kak68.py, route 1's lineage) with the POSITIONAL
profile cut of route 6 (k75/route6.py), written again inside route 1's code.

Why.  A floor counts in this repository only when two programs that share no search code cover
every unit.  Route 6 (route 4 + positional cut, built on k50/k65) cut the search nodes of the
costliest cell of the 52-point question, (9,9), to 0.2749 of route 4's on six compared units
(k75 cost sample, 2026-12-14), with equal canonical counts.  k75's README committed, if that
held, to a second program with the same cut in route 1's lineage.  This is it.  It imports
nothing from route 4, route 6 or k50/k65.

The cut (q = 5; the argument is route 6's, repeated so this file stands alone).  Frame a T-point
Kakeya set K as kak68 step (2): a plane family with square sum >= thr horizontal, the two
smallest slices at t = 0, 1 with sizes a <= b, every other slice >= b; A (t = 0) is moved to an
orbit representative by (t, x) -> (t, L x + p), B (t = 1) to its canonical translate by
(t, x) -> (t, x + t w).  Neither map moves a slice to another t, and the frame asks nothing of
A and B beyond |A| = a <= b = |B|.  Suppose a = b and K has a third slice of size b: three
slices of the smallest size at positions p, m, r of F_5.  Any three points of F_5 can be
ordered so that one is the midpoint of the other two (an arithmetic progression p, m, r with
r - m = m - p): for the 10 triples this is checked by midpoint_check().  The affine relabelling
t -> (t - p)/(m - p) sends p, m, r to 0, 1, 2, and the two smallest slices are still at
t = 0, 1 (all three have size b = a).  So K has a frame in this cell with |K_2| = b.  Hence for
a = b the per-position vector (|K_2|, |K_3|, |K_4|) lies in
    ALLOWED = { every permutation of p : p admissible, b not in p }
            u { (b, s, s') : sorted(b, s, s') = p admissible, both orders of s, s' }.
kak58.leaves keeps per-slice lower bounds v_t <= |U_t| <= |K_t| along the path to K's union (that
is kak71's argument), so v is dominated componentwise by K's per-position vector, which is in
ALLOWED.  A node whose v (NOT sorted) is dominated by no vector of ALLOWED is cut.  For a < b,
or q != 5, ALLOWED is every permutation of every admissible profile, which is kak71's sorted
test exactly, and route 7 equals route 3.

The only change to kak71.leaves71 is one test after its sorted test (marked "route 7" below):
        if positional and not dominated_pos(v, allowed): cut
Since a vector dominated by a permutation of p has its sorted form dominated by p, every node
route 7 cuts in a = b cells is either cut by route 3 too or counted in pos_cuts.

Everything else (orbit representatives, admissible and canonical second slices, finishing plus_k,
literal re-checks, kak68's 12 controls, unit files, summary) is kak68 unchanged, and the 12
controls run through leaves7 (F_5^2 at 16-19 has three upper slices, and at T = 19 the cell
(3,3) has the single admissible profile (3,5,5), so the cut bites there).  control7() also
compares, in F_5^2 at T = 17, 18, 19, the AGL(2,5) closure of the allowed hits under kak71's
own leaves71 and under leaves7: they must be equal.

Spawn-safe like k72/kak72: kak68._work is replaced by _work7 (in this module), which
re-installs leaves7 before every task and records pruned / positional / prune_cuts / pos_cuts /
nodes7 in each unit file.

Run: python route7.py --out DIR --T 52 [--workers 4] [--hours 11] [--cells "9,9"] [--reverse]
                      [--sample N] [--unit-cap SECONDS]        (the kak68 options)"""
import hashlib
import itertools
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR71 = os.path.join(ROOT, "k71")
for _p in (HERE, DIR71):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kak71 as P  # noqa: E402  (k71; installs leaves71 on import, replaced below)

H = P.H            # k68/kak68.py
K = P.K            # k58/kak58.py
nbits = P.nbits
if not hasattr(H, "_work_orig79"):   # kak68's own _work, even if kak72 was imported first
    H._work_orig79 = getattr(H, "_work_orig72", H._work)
ORIG_WORK = H._work_orig79
MODE = {"positional": True}
STATE7 = {"calls": 0, "cuts": 0, "pos_cuts": 0, "nodes": 0, "announced": False}
_ALLOWED = {}


def module_hash():
    with open(os.path.abspath(__file__), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def midpoint_check(q=5):
    """Every 3-subset of F_q has an ordering (p, m, r) with r - m = m - p, i.e. the map
    t -> (t - p)/(m - p) sends it to (0, 1, 2).  Returns (all_ok, number of triples)."""
    n = 0
    for S in itertools.combinations(range(q), 3):
        n += 1
        ok = False
        for p, m, r in itertools.permutations(S):
            if (r - 2 * m + p) % q == 0:
                inv = pow((m - p) % q, q - 2, q)
                img = tuple(((t - p) * inv) % q for t in (p, m, r))
                if img == (0, 1, 2 % q):
                    ok = True
                    break
        if not ok:
            return False, n
    return True, n


def allowed_vectors(q, n, a, b, T, thr):
    """Per-position vectors (s_2, ..., s_(q-1)) allowed by route 7 (see the module text)."""
    key = (q, n, a, b, T, thr)
    if key not in _ALLOWED:
        out = set()
        for p in P.admissible_profiles(q, n, a, b, T, thr):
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


def dominated_pos(v, allowed):
    """v by position (NOT sorted): True when some w in allowed has v[i] <= w[i] for every i."""
    for w in allowed:
        ok = True
        for x, y in zip(v, w):
            if x > y:
                ok = False
                break
        if ok:
            return True
    return False


def leaves7(geo, A, Bmask, b, budget, deadline):
    """k71 leaves71 with the positional cut added (one marked test).  T = budget + |A| + b."""
    STATE7["calls"] += 1
    if not STATE7["announced"]:
        STATE7["announced"] = True
        print("k79 leaves7 active in pid %d (positional=%s)" % (os.getpid(),
                                                                MODE["positional"]), flush=True)
    q, n = geo.q, geo.n
    a = len(A)
    T = budget + a + b
    thr = K.threshold(q, geo.m + 1, T)
    profiles = P.admissible_profiles(q, n, a, b, T, thr)
    if not profiles:
        return
    positional = bool(MODE["positional"]) and q == 5 and a == b          # route 7
    allowed = allowed_vectors(q, n, a, b, T, thr) if positional else None  # route 7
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
    order = sorted(range(n), key=lambda u: (len(opts[u]), u))
    pos = [0] * n
    for k, u in enumerate(order):
        pos[u] = k
    U = [[0] * n for _ in range(nt)]
    for u in range(n):
        for o in opts[u]:
            for i in range(nt):
                U[i][u] |= o[i]
    scan = [sorted(range(n), key=lambda u, i=i: (nbits(U[i][u]), u)) for i in range(nt)]

    def bounds(k, S, cnt):
        v = []
        for i in range(nt):
            Si, Ui = S[i], U[i]
            used = c = 0
            for u in scan[i]:
                if pos[u] < k:
                    continue
                f = Ui[u]
                if f & Si or f & used:
                    continue
                used |= f
                c += 1
            x = cnt[i] + c
            v.append(x if x > b else b)
        return v

    def dfs(k, S, cnt):
        deadline.step()
        STATE7["nodes"] += 1
        v = bounds(k, S, cnt)
        if sum(v) > budget:
            return
        if not P.dominated(sorted(v), profiles):
            STATE7["cuts"] += 1
            return
        if positional and not dominated_pos(v, allowed):                  # route 7
            STATE7["pos_cuts"] += 1                                         # route 7
            return                                                          # route 7
        if k == n:
            yield tuple(S)
            return
        u = order[k]
        scored = []
        for o in opts[u]:
            new = 0
            for i in range(nt):
                if not o[i] & S[i]:
                    new += 1
            scored.append((new, o))
        scored.sort(key=lambda z: z[0])
        if scored[0][0] == 0:
            scored = scored[:1]
        for new, o in scored:
            yield from dfs(k + 1, [S[i] | o[i] for i in range(nt)],
                           [cnt[i] + (0 if o[i] & S[i] else 1) for i in range(nt)])

    yield from dfs(0, [0] * nt, [0] * nt)


def set_mode(positional):
    MODE["positional"] = bool(positional)


def install7(positional=True):
    K.leaves = leaves7
    H._work = _work7
    set_mode(positional)


def _work7(task):
    install7(True)
    c0, p0, n0 = STATE7["cuts"], STATE7["pos_cuts"], STATE7["nodes"]
    r = ORIG_WORK(task)
    if isinstance(r, dict):
        r["pruned"] = K.leaves is leaves7
        r["positional"] = MODE["positional"]
        r["prune_cuts"] = STATE7["cuts"] - c0
        r["pos_cuts"] = STATE7["pos_cuts"] - p0
        r["nodes7"] = STATE7["nodes"] - n0
        r["pid"] = os.getpid()
        if r.get("kind") == "unit":
            r["runner"] = "k79/route7 (k71 leaves71 + positional cut, in every worker)"
            out_dir = task[10] if len(task) > 10 else None
            sub = {"done": "units", "partial": "partial"}.get(r.get("status"))
            if out_dir and sub:
                try:   # kak68._work wrote the file before these fields existed
                    H.G._write_json(os.path.join(out_dir, sub, "%d-%d-%d.json" % (
                        r["a"], r["b"], r["rep_index"])), r)
                except Exception:
                    r["write_error"] = "rewrite failed"
    return r


install7(True)


# ---------------------------------------------------------------- targeted control

def _closure_run(leaves_fn, positional, T, seconds):
    """kak68.run_small68 on F_5^2 at T with the given enumeration; AGL(2,5) closure of the
    allowed hits (as bit masks of F_5^2)."""
    K.leaves = leaves_fn
    set_mode(positional)
    try:
        r, hits = H.run_small68(5, 1, T, seconds, literal=True, collect=True)
    finally:
        install7(True)
    full = H.I.Geometry(5, 2)
    allowed = {sum(1 << full.index[tuple(p)] for p in pts) for al, pts in (hits or []) if al}
    clo = H.G.closure_masks(allowed, 5, 2)
    return r, clo


def control7(seconds=1800.0, Ts=(17, 18, 19)):
    """In F_5^2: the AGL(2,5) closure of the allowed hits must be the same with kak71's own
    leaves71 (sorted cut) and with leaves7 (positional cut), at every T where the positional
    cut bites in some a = b cell; no literal or finishing mismatch under either; and at least
    one T where it bites with a non-empty closure."""
    t0 = time.time()
    mid_ok, mid_n = midpoint_check(5)
    out = {"midpoint_check_ok": mid_ok, "midpoint_triples": mid_n, "Ts": [], "ok": mid_ok,
           "bites": 0, "bites_nonempty": 0, "route7_sha256": module_hash()}
    for T in Ts:
        thr = K.threshold(5, 2, T)
        rec = {"T": T, "thr": thr, "bite_cells": []}
        for a, b in [tuple(c) for c in K.cells58(5, 1, T, thr)]:
            if a != b:
                continue
            profs = P.admissible_profiles(5, 5, a, b, T, thr)
            perms = sorted({tuple(x) for p in profs for x in itertools.permutations(p)})
            if allowed_vectors(5, 5, a, b, T, thr) != perms:
                rec["bite_cells"].append([a, b])
        rec["bites"] = bool(rec["bite_cells"])
        left = max(60.0, seconds - (time.time() - t0))
        try:
            r3, c3 = _closure_run(P.leaves71, False, T, left / 2)
            r7, c7 = _closure_run(leaves7, True, T, left / 2)
            keys = list(getattr(H, "MISMATCH_KEYS", ()))
            rec["complete"] = bool(r3.get("complete") and r7.get("complete"))
            rec["closure_route3"] = len(c3)
            rec["closure_route7"] = len(c7)
            rec["equal"] = c3 == c7
            rec["mismatch_route3"] = {k: r3.get(k, 0) for k in keys}
            rec["mismatch_route7"] = {k: r7.get(k, 0) for k in keys}
            rec["clean"] = all(v == 0 for v in rec["mismatch_route3"].values()) and all(
                v == 0 for v in rec["mismatch_route7"].values())
            rec["hits_route3"] = (r3.get("hits_total"), r3.get("hits_allowed"))
            rec["hits_route7"] = (r7.get("hits_total"), r7.get("hits_allowed"))
            rec["error"] = None
        except Exception as exc:
            rec.update({"complete": False, "equal": False, "clean": False,
                        "error": repr(exc)[:500]})
        if rec["bites"]:
            out["bites"] += 1
            if rec.get("closure_route3", 0) > 0 and rec["equal"] and rec["clean"]:
                out["bites_nonempty"] += 1
        out["ok"] = bool(out["ok"] and rec["complete"] and rec["equal"] and rec["clean"])
        out["Ts"].append(rec)
    out["ok"] = bool(out["ok"] and out["bites_nonempty"] >= 1)
    out["seconds"] = round(time.time() - t0, 1)
    return out


def main(argv=None):
    install7(True)
    print("k79: route 7 = kak68 with leaves7 (k71 profile prune + positional cut) in every "
          "worker; route7 sha256 %s" % module_hash(), flush=True)
    print("k79: allowed (9,9) T=52: %s" % allowed_vectors(5, 25, 9, 9, 52,
                                                         K.threshold(5, 3, 52)), flush=True)
    return H.main(argv)


if __name__ == "__main__":
    sys.exit(main())
