# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k82 route 4c: route 4 (k72/route4.py) with the search inside best_rest4 run by the C kernel
kak82.c.  Same program as route 4, never a second program: the set-up of best_rest4 (profiles,
candidate lines, the early "None" exits) is copied here line for line, only go()/lower() run in
C, and every count route 4 writes (nodes = clock ticks, prune_cuts) is kept exactly.

Importing this module:
  * keeps the original Python search as ORIG_BEST (route4.best_rest4 before the change);
  * sets route4.best_rest4 = best_rest4c, so route4.install() (called by route4.main and by
    every worker task) puts the C version into exact50.best_rest, and route4.work4's "pruned"
    flag still holds;
  * sets route4.work4 = work4c (a module-level function of this file, so spawn-started
    workers import this module and get the same change).  work4c adds to every unit record
    "kernel": "k82" and the per-unit kernel counters, and rewrites a finished unit file.

When the kernel is missing (no compiler) or refuses the sizes, the call goes to ORIG_BEST and
is counted under kernel_fallback; a unit with any fallback says so in its record.

Pair control (env KAK82_PAIR_EVERY = k > 0): every k-th call also runs ORIG_BEST on a private
clock with route4.STATE["cuts"] restored afterwards, and compares (result, nodes, cuts); the
counts go into the unit record (pair_calls, pair_mismatch, pair_examples)."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR72 = os.path.join(ROOT, "k72")
for _p in (HERE, DIR72):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kern82 as K  # noqa: E402
import route4 as R4  # noqa: E402

R2 = R4.R2
R = R4.R
E = R4.E
if getattr(R4, "_K82_ORIG_BEST", None) is None:
    R4._K82_ORIG_BEST = R4.best_rest4
    R4._K82_ORIG_WORK4 = R4.work4
ORIG_BEST = R4._K82_ORIG_BEST
ORIG_WORK4 = R4._K82_ORIG_WORK4
KSTATS = {"c_calls": 0, "fallback": 0, "fallback_status": {}, "pair_calls": 0,
          "pair_mismatch": 0, "pair_examples": []}


class _PairClock:
    def __init__(self):
        self.deadline = float("inf")
        self.nodes = 0

    def tick(self):
        self.nodes += 1

    def check(self):
        pass


def _pair_every():
    try:
        return int(os.environ.get("KAK82_PAIR_EVERY", "0") or 0)
    except ValueError:
        return 0


def best_rest4c(sp, A_els, B, budget, b, clock):
    """route4.best_rest4 with go() in C.  Same return value, same clock ticks, same cuts."""
    q, N = sp.q, sp.N
    a = len(A_els)
    T = budget + a + b
    profiles = R4.profiles_for(q, sp.m, a, b, T)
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
    status, res, nodes, cuts = K.best_c(N, nt, b, budget, cand, profiles,
                                        clock.nodes, clock.deadline)
    if status not in (0, 1):
        KSTATS["fallback"] += 1
        key = str(status)
        KSTATS["fallback_status"][key] = KSTATS["fallback_status"].get(key, 0) + 1
        return ORIG_BEST(sp, A_els, B, budget, b, clock)
    KSTATS["c_calls"] += 1
    clock.nodes += nodes
    R4.STATE["cuts"] += cuts
    if status == 1:
        raise E.Timeout()
    k = _pair_every()
    if k > 0 and KSTATS["c_calls"] % k == 0:
        c0 = R4.STATE["cuts"]
        pc = _PairClock()
        py = ORIG_BEST(sp, A_els, B, budget, b, pc)
        pcuts = R4.STATE["cuts"] - c0
        R4.STATE["cuts"] = c0
        KSTATS["pair_calls"] += 1
        same = (py == res and pc.nodes == nodes and pcuts == cuts)
        if not same:
            KSTATS["pair_mismatch"] += 1
            if len(KSTATS["pair_examples"]) < 5:
                KSTATS["pair_examples"].append({
                    "A": list(A_els), "B": B, "budget": budget, "b": b,
                    "c": [res, nodes, cuts], "py": [py, pc.nodes, pcuts]})
    return res


def install_c():
    R4.best_rest4 = best_rest4c
    R4.work4 = work4c
    R4.install()


def work4c(task):
    install_c()
    s0 = dict(KSTATS)
    t0 = time.time()
    r = ORIG_WORK4(task)
    r["kernel"] = "k82"
    r["kernel_ok"] = K.load() is not None
    r["kernel_c_calls"] = KSTATS["c_calls"] - s0["c_calls"]
    r["kernel_fallback"] = KSTATS["fallback"] - s0["fallback"]
    if _pair_every() > 0:
        r["pair_calls"] = KSTATS["pair_calls"] - s0["pair_calls"]
        r["pair_mismatch"] = KSTATS["pair_mismatch"] - s0["pair_mismatch"]
        r["pair_examples"] = KSTATS["pair_examples"][:5]
    r["wall_seconds_k82"] = round(time.time() - t0, 2)
    if task[0] == "unit" and r.get("status") == "done" and task[10]:
        try:
            R.write_json(R.unit_path(task[10], task[5], task[6], task[7]), r)
        except Exception as exc:
            r["write_error_k82"] = repr(exc)[-300:]
    return r


install_c()
