# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k82 kernel wrapper: builds and loads kak82.c (route 4's best_rest4 search in C) and offers
the same search as a plain Python function for comparison.  Standard library only; imports
none of the Kakeya modules, so it can be tested alone.

Input of both searches (exactly what k72/route4.best_rest4 builds before its search):
  N, nt, b, budget
  cand      cand[u] = [(x, (pts_slice_0, ..., pts_slice_nt-1)), ...] in A_els order
  profiles  the admissible profiles (ascending tuples of length nt)

  best_py(...)  -> (result, nodes, cuts)          plain Python, never times out
  best_c(...)   -> (status, result, nodes, cuts)  in C; status 0 done, 1 out of time,
                                                  3 sizes not supported, 4 no kernel
  result is None or (total, [x for each direction u], [mask of each slice]) as best_rest4
  returns it.  nodes counts clock.tick() calls, cuts counts profile cuts (route4.STATE)."""
import ctypes
import hashlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "kak82.c")
LIBNAME = "kak82.dll" if os.name == "nt" else "libkak82.so"
MAXN, MAXNT, MAXOPT = 32, 3, 32

_STATE = {"lib": None, "tried": False, "error": None, "compiler": None, "built": False,
          "path": None}


def source_hash():
    try:
        with open(SRC, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except Exception:
        return None


def _compile(dst):
    last = "no C compiler found (gcc, cc, clang)"
    for cc in ("gcc", "cc", "clang"):
        exe = shutil.which(cc)
        if not exe:
            continue
        tmp = "%s.%d.tmp" % (dst, os.getpid())   # parallel workers never load a half file
        cmd = [exe, "-O2", "-fPIC", "-shared", "-o", tmp, SRC]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        except Exception as exc:
            last = "%s: %r" % (cc, exc)
            continue
        if r.returncode == 0 and os.path.exists(tmp):
            os.replace(tmp, dst)
            _STATE["compiler"] = exe
            _STATE["built"] = True
            return None
        last = "%s rc=%s: %s" % (cc, r.returncode, (r.stderr or r.stdout or "")[-1500:])
    return last


def _bind(path):
    lib = ctypes.CDLL(path)
    i32p = ctypes.POINTER(ctypes.c_int32)
    u32p = ctypes.POINTER(ctypes.c_uint32)
    i64p = ctypes.POINTER(ctypes.c_int64)
    ci = ctypes.c_int
    lib.kak82_version.argtypes = []
    lib.kak82_version.restype = ci
    # n, nt, b, budget, order, ncand, candoff, cpts, cx, F, prof, nprof, nodes0, t_end,
    # best_choice, best_masks, out
    lib.kak82_best.argtypes = [ci, ci, ci, ci, i32p, i32p, i32p, u32p, i32p, u32p, i32p, ci,
                               ctypes.c_int64, ctypes.c_double, i32p, u32p, i64p]
    lib.kak82_best.restype = ci
    if lib.kak82_version() != 1:
        raise RuntimeError("kak82 version %r" % (lib.kak82_version(),))
    return lib


def load(build=True):
    """The loaded library, or None (the reason is in info()['error'])."""
    if _STATE["lib"] is not None or _STATE["tried"]:
        return _STATE["lib"]
    _STATE["tried"] = True
    path = os.environ.get("KAK82_LIB") or os.path.join(HERE, LIBNAME)
    try:
        if not os.path.exists(path):
            if not build:
                _STATE["error"] = "library not built"
                return None
            if not os.path.exists(SRC):
                _STATE["error"] = "kak82.c is not beside kern82.py"
                return None
            if os.name == "nt" and not os.environ.get("KAK82_BUILD"):
                _STATE["error"] = "not built on Windows unless KAK82_BUILD=1 (Linux jobs only)"
                return None
            err = _compile(path)
            if err:
                _STATE["error"] = err
                return None
        _STATE["lib"] = _bind(path)
        _STATE["path"] = path
    except Exception as exc:
        _STATE["lib"] = None
        _STATE["error"] = "load failed: %r" % (exc,)
    return _STATE["lib"]


def info():
    return {"available": _STATE["lib"] is not None, "error": _STATE["error"],
            "compiler": _STATE["compiler"], "built_now": _STATE["built"],
            "library": os.path.basename(_STATE["path"]) if _STATE["path"] else None,
            "kak82_c_sha256": source_hash(), "python": sys.version.split()[0],
            "implementation": sys.implementation.name}


# ---------------------------------------------------------------- shared set-up

def order_of(N, cand):
    """best_rest4's order: sorted(range(N), key=lambda u: len(cand[u])) (stable)."""
    return sorted(range(N), key=lambda u: len(cand[u]))


def unions_of(N, nt, cand):
    F = [[0] * N for _ in range(nt)]
    for u in range(N):
        for _x, pts in cand[u]:
            for i in range(nt):
                F[i][u] |= pts[i]
    return F


def admissible(v, profiles):
    w = sorted(v)
    for p in profiles:
        for x, y in zip(w, p):
            if x > y:
                break
        else:
            return True
    return False


# ---------------------------------------------------------------- the search in Python

def best_py(N, nt, b, budget, cand, profiles):
    """route4.best_rest4's search (after its set-up) as a plain function."""
    F = unions_of(N, nt, cand)
    order = order_of(N, cand)
    best = [budget + 1, None, None]
    choice = [None] * N
    st = [0, 0]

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
        st[0] += 1
        vec = lower(masks, cnts, k)
        if sum(vec) >= best[0]:
            return
        if not admissible(vec, profiles):
            st[1] += 1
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
        for _new, x, pts in opts:
            nm = [masks[i] | pts[i] for i in range(nt)]
            nc = [cnts[i] + (0 if pts[i] & masks[i] else 1) for i in range(nt)]
            choice[u] = x
            go(k + 1, nm, nc)

    go(0, [0] * nt, [0] * nt)
    if best[1] is None:
        return None, st[0], st[1]
    return (best[0], best[1], best[2]), st[0], st[1]


# ---------------------------------------------------------------- the search in C

def best_c(N, nt, b, budget, cand, profiles, nodes0=0, t_end=1e300):
    lib = load()
    if lib is None:
        return 4, None, 0, 0
    if not (1 <= N <= MAXN and 1 <= nt <= MAXNT) or len(cand) != N:
        return 3, None, 0, 0
    ncand, candoff, cpts, cx = [], [], [], []
    off = 0
    for u in range(N):
        m = len(cand[u])
        if m < 1 or m > MAXOPT:
            return 3, None, 0, 0
        ncand.append(m)
        candoff.append(off)
        off += m
        for x, pts in cand[u]:
            if len(pts) != nt:
                return 3, None, 0, 0
            cx.append(x)
            cpts.extend(pts)
    for v in cpts:
        if v < 0 or v >= (1 << 32):
            return 3, None, 0, 0
    F = unions_of(N, nt, cand)
    order = order_of(N, cand)
    fflat = [F[i][u] for i in range(nt) for u in range(N)]
    pflat = [x for p in profiles for x in p]
    for p in profiles:
        if len(p) != nt:
            return 3, None, 0, 0
    if not pflat:
        pflat = [0]
    i32, u32 = ctypes.c_int32, ctypes.c_uint32
    a_order = (i32 * N)(*order)
    a_ncand = (i32 * N)(*ncand)
    a_off = (i32 * N)(*candoff)
    a_pts = (u32 * len(cpts))(*cpts)
    a_cx = (i32 * len(cx))(*cx)
    a_F = (u32 * len(fflat))(*fflat)
    a_prof = (i32 * len(pflat))(*pflat)
    bc = (i32 * MAXN)()
    bm = (u32 * MAXNT)()
    out = (ctypes.c_int64 * 4)()
    status = lib.kak82_best(N, nt, b, budget, a_order, a_ncand, a_off, a_pts, a_cx, a_F,
                            a_prof, len(profiles), int(nodes0), float(t_end), bc, bm, out)
    nodes, cuts, tot, found = int(out[0]), int(out[1]), int(out[2]), int(out[3])
    if status != 0 or not found:
        return status, None, nodes, cuts
    return 0, (tot, [int(bc[u]) for u in range(N)], [int(bm[i]) for i in range(nt)]), nodes, cuts
