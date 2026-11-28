# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k34c, phase 2: sort point sets of AG(3, 4) into classes under the full group
A Gamma L(3, 4) (affine maps and the Frobenius automorphism x -> x^2, order 64 * 181,440 * 2 =
23,224,320) with an exact canonical form.

Written from scratch for phase 2: own field and point tables, own lines and planes, own Kakeya
checker. It shares no code with k34/, k34b/ or classify.py.

Encoding: point (x, y, z) of F_4^3 is the index 16 z + 4 x + y, F_4 coded 0, 1, a = 2,
a + 1 = 3 with a^2 = a + 1 (so addition of points is XOR of indices); a set is a 64-bit mask.

Canonical form. A frame of K is an ordered 4-tuple (p0, p1, p2, p3) of points of K in general
position. For a frame F let A_F(a, b, c) = p0 + a (p1 - p0) + b (p2 - p0) + c (p3 - p0); its
inverse sends K to a set coords_F(K). The frames used, Fr(K), are picked by keys that only use
incidences with K (sizes of K on lines and planes through points), so Fr(gK) = g Fr(K) for
every g in the group. If g has field automorphism t, coords_{gF}(gK) = t(coords_F(K)). Hence

    canon(K) = min over F in Fr(K) and phi in {id, Frobenius} of the mask of phi(coords_F(K))

is the same for K and gK, and canon(K) is itself an image of K under a group element, so
canon(K) = canon(K') exactly when K and K' are in one orbit. The number of pairs (F, phi)
reaching the minimum equals the order of the stabiliser of K in the whole group (each such
pair is one group element mapping K onto the canonical set, and every such element arises).

variant = 0 picks every frame point by the smallest key, variant = 1 by the largest. Both are
exact canonical forms (with different values); they must induce the same classes, which is
the built-in cross-check."""
import json
import os
import time

MUL = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
FROB = [0, 1, 3, 2]
GROUP_ORDER = 64 * 63 * 60 * 48 * 2
MADE_WITH = "AI agents working in MV2's name; not checked by a human mathematician"


def _pc(m):
    return bin(m).count("1")


def idx(x, y, z):
    return 16 * z + 4 * x + y


def coords(i):
    return ((i >> 2) & 3, i & 3, i >> 4)


def bits(m):
    return [i for i in range(64) if (m >> i) & 1]


SMUL = []
for _c in range(4):
    _row = []
    for _i in range(64):
        _x, _y, _z = coords(_i)
        _row.append(idx(MUL[_c][_x], MUL[_c][_y], MUL[_c][_z]))
    SMUL.append(_row)

FIDX = []
for _i in range(64):
    _x, _y, _z = coords(_i)
    FIDX.append(idx(FROB[_x], FROB[_y], FROB[_z]))

DIRS = sorted(set(min(SMUL[c][v] for c in (1, 2, 3)) for v in range(1, 64)))

LINES_BY_DIR = {}
_lines = set()
for _d in DIRS:
    _ld = set()
    for _p in range(64):
        _m = 0
        for _t in range(4):
            _m |= 1 << (_p ^ SMUL[_t][_d])
        _ld.add(_m)
    LINES_BY_DIR[_d] = sorted(_ld)
    _lines |= _ld
LINES = sorted(_lines)

_planes = set()
for _d1 in DIRS:
    for _d2 in DIRS:
        if _d1 == _d2:
            continue
        _span = set(SMUL[_s][_d1] ^ SMUL[_t][_d2] for _s in range(4) for _t in range(4))
        for _p in range(64):
            _m = 0
            for _w in _span:
                _m |= 1 << (_p ^ _w)
            _planes.add(_m)
PLANES = sorted(_planes)

LINE_THROUGH = [[L for L in LINES if (L >> p) & 1] for p in range(64)]
PLANE_THROUGH = [[P for P in PLANES if (P >> p) & 1] for p in range(64)]
LINE_OF = [[0] * 64 for _ in range(64)]
for _L in LINES:
    _ps = bits(_L)
    for _a in _ps:
        for _b in _ps:
            if _a != _b:
                LINE_OF[_a][_b] = _L


def plane3(p0, p1, p):
    """The plane through three non-collinear points."""
    for P in PLANE_THROUGH[p0]:
        if (P >> p1) & 1 and (P >> p) & 1:
            return P
    raise AssertionError("points are collinear")


def kakeya(K):
    """Own checker: a full line of K in each of the 21 directions."""
    return all(any(L & K == L for L in LINES_BY_DIR[d]) for d in DIRS)


def point_inv(K, p):
    return (tuple(sorted(_pc(K & L) for L in LINE_THROUGH[p])),
            tuple(sorted(_pc(K & P) for P in PLANE_THROUGH[p])))


def set_invariants(K):
    ph, lh = {}, {}
    for P in PLANES:
        c = _pc(K & P)
        ph[c] = ph.get(c, 0) + 1
    for L in LINES:
        c = _pc(K & L)
        lh[c] = lh.get(c, 0) + 1
    return {"size": _pc(K),
            "plane_sizes": {str(k): ph[k] for k in sorted(ph)},
            "line_sizes": {str(k): lh[k] for k in sorted(lh)},
            "full_planes": ph.get(16, 0), "full_lines": lh.get(4, 0)}


def _best(cands, keyf, sel):
    keys = [keyf(p) for p in cands]
    b = sel(keys)
    return [p for p, k in zip(cands, keys) if k == b]


def frames(K, variant=0):
    """The equivariant frame set Fr(K) (K must not lie in a plane)."""
    sel = min if variant == 0 else max
    pts = bits(K)
    H = {p: point_inv(K, p) for p in pts}
    C0 = _best(pts, lambda p: H[p], sel)
    for p0 in C0:
        C1 = _best([p for p in pts if p != p0],
                   lambda p: (_pc(K & LINE_OF[p0][p]), H[p]), sel)
        for p1 in C1:
            L01 = LINE_OF[p0][p1]
            c2 = [p for p in pts if not (L01 >> p) & 1]
            C2 = _best(c2, lambda p: (_pc(K & plane3(p0, p1, p)), _pc(K & LINE_OF[p0][p]),
                                      _pc(K & LINE_OF[p1][p]), H[p]), sel)
            for p2 in C2:
                Pl = plane3(p0, p1, p2)
                c3 = [p for p in pts if not (Pl >> p) & 1]
                C3 = _best(c3, lambda p: (_pc(K & LINE_OF[p0][p]), _pc(K & LINE_OF[p1][p]),
                                          _pc(K & LINE_OF[p2][p]), H[p]), sel)
                for p3 in C3:
                    yield (p0, p1, p2, p3)


def frame_inverse(f):
    """inv[x] = coordinate index 16 c + 4 a + b of x = p0 + a v1 + b v2 + c v3."""
    p0, p1, p2, p3 = f
    v1, v2, v3 = p1 ^ p0, p2 ^ p0, p3 ^ p0
    inv = [-1] * 64
    for c in range(4):
        w3 = p0 ^ SMUL[c][v3]
        for a in range(4):
            w13 = w3 ^ SMUL[a][v1]
            for b in range(4):
                inv[w13 ^ SMUL[b][v2]] = 16 * c + 4 * a + b
    return inv


def images(pts, f):
    inv = frame_inverse(f)
    m0 = m1 = 0
    for p in pts:
        j = inv[p]
        m0 |= 1 << j
        m1 |= 1 << FIDX[j]
    return m0, m1


def canon(K, variant=0):
    """(canonical mask, stabiliser order in the whole group, number of frames)."""
    pts = bits(K)
    best, aut, nf = None, 0, 0
    for f in frames(K, variant):
        nf += 1
        for m in images(pts, f):
            if best is None or m < best:
                best, aut = m, 1
            elif m == best:
                aut += 1
    return best, aut, nf


def identify(K, known, variant=0):
    """(class id, None) as soon as a frame image is a known canonical mask; otherwise
    (None, (canon, stabiliser order, frames)) after all frames. Exact: if K is in the class of
    the known canonical mask C, some frame of K gives exactly C."""
    pts = bits(K)
    best, aut, nf = None, 0, 0
    for f in frames(K, variant):
        nf += 1
        for m in images(pts, f):
            cid = known.get(m)
            if cid is not None:
                return cid, None
            if best is None or m < best:
                best, aut = m, 1
            elif m == best:
                aut += 1
    return None, (best, aut, nf)


# ---------------------------------------------------------------- group elements (tests)

def apply_map(M, t, frob, i):
    x, y, z = coords(i)
    if frob:
        x, y, z = FROB[x], FROB[y], FROB[z]
    nx = MUL[M[0][0]][x] ^ MUL[M[0][1]][y] ^ MUL[M[0][2]][z]
    ny = MUL[M[1][0]][x] ^ MUL[M[1][1]][y] ^ MUL[M[1][2]][z]
    nz = MUL[M[2][0]][x] ^ MUL[M[2][1]][y] ^ MUL[M[2][2]][z]
    return idx(nx, ny, nz) ^ t


def invertible(M):
    return len(set(apply_map(M, 0, False, i) for i in range(64))) == 64


def map_mask(K, M, t, frob):
    out = 0
    for p in bits(K):
        out |= 1 << apply_map(M, t, frob, p)
    return out


def random_element(rng):
    while True:
        M = [[rng.randrange(4) for _ in range(3)] for _ in range(3)]
        if invertible(M):
            return M, rng.randrange(64), rng.random() < 0.5


# ---------------------------------------------------------------- phase 2 driver

def _dump(obj, path):
    with open(path + ".tmp", "w") as fh:
        json.dump(obj, fh, indent=1)
    os.replace(path + ".tmp", path)


def classify_sets(sets, state_path, budget, label, kss_mask=None, check_budget=None):
    """Resumable. Sorts the masks in `sets` into classes (variant 0), then cross-checks every
    class with variant 1: each class's first listed member and its canonical set must have the
    same variant-1 form, and different classes must have different variant-1 forms. Members of
    one class must have equal set invariants. Raises AssertionError on any disagreement."""
    t0 = time.time()
    if os.path.exists(state_path):
        with open(state_path) as fh:
            st = json.load(fh)
    else:
        st = {"made_with": MADE_WITH, "group_order": GROUP_ORDER,
              "encoding": "a set is a 64-bit mask, bit 16 z + 4 x + y for the point (x, y, z); "
                          "F_4 coded 0, 1, a = 2, a + 1 = 3 with a^2 = a + 1",
              "classes": [], "done": {}, "sessions": []}
    sess = {"label": label, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "classified": 0, "checked": 0}
    st["sessions"].append(sess)
    classes, done = st["classes"], st["done"]
    known = {int(c["canon"], 16): c["id"] for c in classes}
    n = 0
    for K in sorted(sets):
        h = "%016x" % K
        if h in done:
            continue
        if time.time() - t0 > budget:
            break
        inv = set_invariants(K)
        cid, info = identify(K, known)
        if cid is None:
            best, aut, nf = info
            cid = len(classes)
            classes.append({"id": cid, "canon": "%016x" % best, "stabiliser_order": aut,
                            "orbit_size": GROUP_ORDER // aut, "frames": nf, "invariants": inv,
                            "kakeya": kakeya(best), "members_listed": 0, "first_member": h})
            known[best] = cid
            if GROUP_ORDER % aut:
                raise AssertionError("stabiliser order does not divide the group order")
        elif classes[cid]["invariants"] != inv:
            raise AssertionError("set %s has other invariants than its class %d" % (h, cid))
        classes[cid]["members_listed"] += 1
        done[h] = cid
        n += 1
        sess["classified"] = n
        if n % 200 == 0:
            sess["seconds"] = round(time.time() - t0, 1)
            _dump(st, state_path)
    # cross-check with variant 1
    cb = budget + 60.0 if check_budget is None else check_budget
    v1s = {}
    for c in classes:
        if "canon_v1" in c:
            v1s.setdefault(c["canon_v1"], []).append(c["id"])
    for c in classes:
        if "canon_v1" in c:
            continue
        if time.time() - t0 > cb:
            break
        a = canon(int(c["canon"], 16), 1)[0]
        b = canon(int(c["first_member"], 16), 1)[0]
        if a != b:
            raise AssertionError("variant 1 separates class %d from its first member" % c["id"])
        c["canon_v1"] = "%016x" % a
        v1s.setdefault(c["canon_v1"], []).append(c["id"])
        sess["checked"] += 1
    for v, ids in v1s.items():
        if len(ids) > 1:
            raise AssertionError("variant 1 merges classes %r" % (ids,))
    if kss_mask is not None:
        kc = canon(kss_mask)[0]
        st["kss_canon"] = "%016x" % kc
        st["kss_class"] = known.get(kc)
    st["n_input"] = len(sets)
    st["n_done"] = len(done)
    st["n_classes"] = len(classes)
    st["all_input_done"] = all(("%016x" % K) in done for K in sets)
    st["all_checked"] = all("canon_v1" in c for c in classes)
    sess["seconds"] = round(time.time() - t0, 1)
    _dump(st, state_path)
    return st
