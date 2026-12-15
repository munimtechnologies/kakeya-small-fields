# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k81 kernel wrapper: builds and loads kak81.c (the depth-first search of k79/route7.py in C)
and offers the same search in plain Python for comparison.  Standard library only; imports none
of the Kakeya modules, so it can be tested alone.

  prep(n, nt, opts)        the orders and unions route7.leaves7 computes before its search
  dfs_py(...)              route7.leaves7's dfs/bounds, as a plain recursive function
  run(...)                 the same search in C: (status, nodes, cuts, pos_cuts, leaves)
  load()                   the shared library (built with gcc/cc when missing), or None

status: 0 finished, 1 out of time, 2 leaf buffer full (after one retry with a larger buffer),
3 sizes not supported, 4 kernel not available.  A caller treats anything but 0 and 1 as
"use the Python search instead" and counts it."""
import ctypes
import hashlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "kak81.c")
LIBNAME = "kak81.dll" if os.name == "nt" else "libkak81.so"
MAXN, MAXNT, MAXOPT = 32, 3, 32
LEAFCAP = 1 << 16
LEAFCAP_BIG = 1 << 21

_STATE = {"lib": None, "tried": False, "error": None, "compiler": None, "built": False,
          "path": None, "buf": None, "bigbuf": None}


def nbits(x):
    return bin(x).count("1")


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
        cmd = [exe, "-O2", "-fPIC", "-shared", "-o", dst, SRC]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        except Exception as exc:
            last = "%s: %r" % (cc, exc)
            continue
        if r.returncode == 0 and os.path.exists(dst):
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
    lib.kak81_version.argtypes = []
    lib.kak81_version.restype = ci
    lib.kak81_dfs.argtypes = [ci, ci, ci, ci, i32p, i32p, i32p, i32p, u32p, u32p, i32p,
                              i32p, ci, i32p, ci, ci, ctypes.c_int64, ctypes.c_double,
                              u32p, ctypes.c_int64, i64p]
    lib.kak81_dfs.restype = ci
    if lib.kak81_version() != 1:
        raise RuntimeError("kak81 version %r" % (lib.kak81_version(),))
    return lib


def load(build=True):
    """The loaded library, or None (the reason is in info()['error'])."""
    if _STATE["lib"] is not None or _STATE["tried"]:
        return _STATE["lib"]
    _STATE["tried"] = True
    path = os.environ.get("KAK81_LIB") or os.path.join(HERE, LIBNAME)
    try:
        if not os.path.exists(path):
            if not build:
                _STATE["error"] = "library not built"
                return None
            if not os.path.exists(SRC):
                _STATE["error"] = "kak81.c is not beside kern81.py"
                return None
            if os.name == "nt" and not os.environ.get("KAK81_BUILD"):
                _STATE["error"] = "not built on Windows unless KAK81_BUILD=1 (Linux jobs only)"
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


def reset():
    """Forget a failed attempt (used by the setup step after installing a compiler)."""
    if _STATE["lib"] is None:
        _STATE["tried"] = False
        _STATE["error"] = None


def info():
    return {"available": _STATE["lib"] is not None, "error": _STATE["error"],
            "compiler": _STATE["compiler"], "built_now": _STATE["built"],
            "library": os.path.basename(_STATE["path"]) if _STATE["path"] else None,
            "kak81_c_sha256": source_hash(), "python": sys.version.split()[0],
            "implementation": sys.implementation.name}


# ---------------------------------------------------------------- the search set-up

def prep(n, nt, opts):
    """order, pos, U, scan exactly as route7.leaves7 (and kak71.leaves71, kak58.leaves)."""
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
    return order, pos, U, scan


def _dom(v, ws):
    for w in ws:
        ok = True
        for x, y in zip(v, w):
            if x > y:
                ok = False
                break
        if ok:
            return True
    return False


def dfs_py(n, nt, b, budget, opts, order, pos, U, scan, profiles, allowed):
    """route7.leaves7's search as a plain function: (leaves, nodes, cuts, pos_cuts).
    allowed = None means no positional cut (kak71.leaves71's search)."""
    leaves = []
    st = [0, 0, 0]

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
        st[0] += 1
        v = bounds(k, S, cnt)
        if sum(v) > budget:
            return
        if not _dom(sorted(v), profiles):
            st[1] += 1
            return
        if allowed is not None and not _dom(v, allowed):
            st[2] += 1
            return
        if k == n:
            leaves.append(tuple(S))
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
            dfs(k + 1, [S[i] | o[i] for i in range(nt)],
                [cnt[i] + (0 if o[i] & S[i] else 1) for i in range(nt)])

    dfs(0, [0] * nt, [0] * nt)
    return leaves, st[0], st[1], st[2]


# ---------------------------------------------------------------- the search in C

def _buffer(big):
    key = "bigbuf" if big else "buf"
    cap = LEAFCAP_BIG if big else LEAFCAP
    if _STATE[key] is None:
        _STATE[key] = (ctypes.c_uint32 * (cap * MAXNT))()
    return _STATE[key], cap


def run(n, nt, b, budget, opts, order, pos, U, scan, profiles, allowed, steps0, t_end):
    """The search of dfs_py in C.  Returns (status, nodes, cuts, pos_cuts, leaves); leaves is
    the list of slice-mask tuples in the order the Python search yields them."""
    lib = load()
    if lib is None:
        return 4, 0, 0, 0, []
    if not (1 <= n <= MAXN and 1 <= nt <= MAXNT) or len(opts) != n:
        return 3, 0, 0, 0, []
    nopt, optoff, flat = [], [], []
    off = 0
    for o in opts:
        m = len(o)
        if m < 1 or m > MAXOPT:
            return 3, 0, 0, 0, []
        nopt.append(m)
        optoff.append(off)
        off += m
        for tup in o:
            flat.extend(tup)
    if len(flat) != off * nt:
        return 3, 0, 0, 0, []
    uflat = [U[i][u] for i in range(nt) for u in range(n)]
    sflat = [scan[i][j] for i in range(nt) for j in range(n)]
    pflat = [x for p in profiles for x in p]
    nprof = len(profiles)
    if allowed is None:
        aflat, nallow, positional = [0], 0, 0
    else:
        aflat, nallow, positional = [x for w in allowed for x in w], len(allowed), 1
    if not pflat:
        pflat = [0]
    if not aflat:
        aflat = [0]
    i32, u32 = ctypes.c_int32, ctypes.c_uint32
    a_order = (i32 * n)(*order)
    a_pos = (i32 * n)(*pos)
    a_nopt = (i32 * n)(*nopt)
    a_off = (i32 * n)(*optoff)
    a_opt = (u32 * len(flat))(*flat)
    a_u = (u32 * len(uflat))(*uflat)
    a_scan = (i32 * len(sflat))(*sflat)
    a_prof = (i32 * len(pflat))(*pflat)
    a_allow = (i32 * len(aflat))(*aflat)
    out = (ctypes.c_int64 * 4)()
    status = 2
    buf = None
    for big in (False, True):
        buf, cap = _buffer(big)
        status = lib.kak81_dfs(n, nt, b, budget, a_order, a_pos, a_nopt, a_off, a_opt, a_u,
                               a_scan, a_prof, nprof, a_allow, nallow, positional,
                               int(steps0), float(t_end), buf, cap, out)
        if status != 2:
            break
    nodes, cuts, pos_cuts, nl = int(out[0]), int(out[1]), int(out[2]), int(out[3])
    if status != 0:
        return status, nodes, cuts, pos_cuts, []
    raw = buf[0:nl * nt]
    leaves = [tuple(raw[j * nt:(j + 1) * nt]) for j in range(nl)]
    return 0, nodes, cuts, pos_cuts, leaves
