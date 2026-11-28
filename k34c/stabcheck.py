# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k34c, fourth independent check: symmetry groups and explicit equivalences of 28-point Kakeya
sets of F_4^3, written from scratch (imports nothing from classify.py, canon.py, check_examples.py
or k34b/indep.py).

Group. AGammaL(3, 4): the maps g(x) = A phi(x) + t with A an invertible 3 x 3 matrix over F_4,
t a translation and phi the identity or the Frobenius map x -> x^2 applied to each coordinate.
Its order is 64 * 63 * 60 * 48 * 2 = 23,224,320, and it is the full collineation group of AG(3, 4).

Key fact used. Fix four affinely independent points p0, ..., p3 (a frame) and write every point as
x = p0 + c1 v1 + c2 v2 + c3 v3 with v_i = p_i - p0. For ANY affinely independent a0, ..., a3 and
either phi there is exactly one element of AGammaL(3, 4) with g(p_i) = a_i and field automorphism
phi, namely g(x) = a0 + phi(c1) w1 + phi(c2) w2 + phi(c3) w3 with w_i = a_i - a0 (take A with
A phi(v_i) = w_i and t = a0 - A phi(p0)). Different (a, phi) give different maps.

So, for sets S and R of equal size with S not in a plane and the frame taken inside S, the elements
g with g(S) = R are exactly the pairs (a, phi) with every a_i in R for which the formula sends S into
R. maps() lists them all. Pruning only uses numbers every collineation preserves (for each point the
sorted counts |S cap L| over the 21 lines L through it; |S cap line(p_i, p_j)|; |S cap
plane(p_i, p_j, p_k)|), so it never discards a real map. len(maps(S, S)) is the order of the
stabiliser of S, and maps(S, R) == [] proves that S and R are not equivalent.

Encoding: points (x, y, z) over F_4 = {0, 1, a, a + 1} coded 0, 1, 2, 3 with a^2 = a + 1 (addition
is XOR of codes); a set may be given as a 64-bit mask with bit 16 z + 4 x + y."""
import itertools

MUL = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))
FROB = (0, 1, 3, 2)
GROUP_ORDER = 64 * 63 * 60 * 48 * 2
POINTS = [(x, y, z) for z in range(4) for x in range(4) for y in range(4)]
DIRS = [d for d in itertools.product(range(4), repeat=3)
        if d != (0, 0, 0) and [c for c in d if c][0] == 1]


def from_mask(m):
    return frozenset(((i % 16) // 4, i % 4, i // 16) for i in range(64) if (m >> i) & 1)


def to_mask(S):
    m = 0
    for x, y, z in S:
        m |= 1 << (16 * z + 4 * x + y)
    return m


def add(p, q):
    return (p[0] ^ q[0], p[1] ^ q[1], p[2] ^ q[2])


def scale(c, p):
    r = MUL[c]
    return (r[p[0]], r[p[1]], r[p[2]])


def line_pts(p, d):
    """The line through p with direction d (d != 0)."""
    return [add(p, scale(t, d)) for t in range(4)]


def plane_set(p, q, r):
    v, w = add(p, q), add(p, r)
    return frozenset(add(add(p, scale(s, v)), scale(t, w)) for s in range(4) for t in range(4))


def line_count(S, p, q):
    d = add(p, q)
    return sum(1 for t in range(4) if add(p, scale(t, d)) in S)


def plane_count(S, p, q, r):
    return sum(1 for x in plane_set(p, q, r) if x in S)


def point_type(S, p):
    return tuple(sorted(sum(1 for t in range(4) if add(p, scale(t, d)) in S) for d in DIRS))


def is_kakeya(S):
    S = frozenset(S)
    return all(any(all(x in S for x in line_pts(p, d)) for p in S) for d in DIRS)


def coords_table(frame):
    """point -> (c1, c2, c3) with point = p0 + sum c_i (p_i - p0); None if not a frame."""
    p0 = frame[0]
    v = [add(p, p0) for p in frame[1:]]
    out = {}
    for c in itertools.product(range(4), repeat=3):
        x = p0
        for ci, vi in zip(c, v):
            x = add(x, scale(ci, vi))
        out[x] = c
    return out if len(out) == 64 else None


def choose_frame(S, types):
    freq = {}
    for t in types.values():
        freq[t] = freq.get(t, 0) + 1
    order = sorted(S, key=lambda p: (freq[types[p]], types[p], p))
    p0 = order[0]
    p1 = next(p for p in order if p != p0)
    L = set(line_pts(p0, add(p0, p1)))
    p2 = next((p for p in order if p not in L), None)
    if p2 is None:
        return None
    P = plane_set(p0, p1, p2)
    p3 = next((p for p in order if p not in P), None)
    if p3 is None:
        return None
    return (p0, p1, p2, p3)


def element(frame, img, phi):
    """The AGammaL(3, 4) element with g(frame[i]) = img[i] and field automorphism phi, as a dict
    on all 64 points."""
    ct = coords_table(frame)
    a0 = img[0]
    w = [add(a, a0) for a in img[1:]]
    g = {}
    for x, c in ct.items():
        y = a0
        for i in range(3):
            ci = FROB[c[i]] if phi else c[i]
            if ci:
                y = add(y, scale(ci, w[i]))
        g[x] = y
    return g


def is_collineation(g):
    """g is a bijection of the 64 points that sends every line onto a line."""
    if sorted(g.values()) != sorted(POINTS):
        return False
    for p in POINTS:
        for d in DIRS:
            img = set(g[x] for x in line_pts(p, d))
            q0, q1 = g[p], g[add(p, d)]
            if img != set(line_pts(q0, add(q0, q1))):
                return False
    return True


def maps(S, R, first_only=False):
    """Every (frame, images, phi) giving an element g of AGammaL(3, 4) with g(S) = R, where frame
    is the fixed frame chosen inside S. Raises ValueError if S lies in a plane."""
    S, R = frozenset(S), frozenset(R)
    out = []
    if len(S) != len(R):
        return out
    ts = {p: point_type(S, p) for p in S}
    tr = {p: point_type(R, p) for p in R}
    if sorted(ts.values()) != sorted(tr.values()):
        return out
    fr = choose_frame(S, ts)
    if fr is None:
        raise ValueError("the set lies in a plane")
    p0, p1, p2, p3 = fr
    ct = coords_table(fr)
    src = [ct[x] for x in S]
    l01, l02, l03 = line_count(S, p0, p1), line_count(S, p0, p2), line_count(S, p0, p3)
    l12, l13, l23 = line_count(S, p1, p2), line_count(S, p1, p3), line_count(S, p2, p3)
    k012, k013 = plane_count(S, p0, p1, p2), plane_count(S, p0, p1, p3)
    k023, k123 = plane_count(S, p0, p2, p3), plane_count(S, p1, p2, p3)
    byt = {}
    for p in sorted(R):
        byt.setdefault(tr[p], []).append(p)
    for a0 in byt.get(ts[p0], []):
        for a1 in byt.get(ts[p1], []):
            if a1 == a0 or line_count(R, a0, a1) != l01:
                continue
            L01 = set(line_pts(a0, add(a0, a1)))
            for a2 in byt.get(ts[p2], []):
                if a2 in L01 or line_count(R, a0, a2) != l02 or line_count(R, a1, a2) != l12:
                    continue
                P012 = plane_set(a0, a1, a2)
                if sum(1 for x in P012 if x in R) != k012:
                    continue
                for a3 in byt.get(ts[p3], []):
                    if a3 in P012:
                        continue
                    if (line_count(R, a0, a3) != l03 or line_count(R, a1, a3) != l13
                            or line_count(R, a2, a3) != l23):
                        continue
                    if (plane_count(R, a0, a1, a3) != k013 or plane_count(R, a0, a2, a3) != k023
                            or plane_count(R, a1, a2, a3) != k123):
                        continue
                    w = (add(a1, a0), add(a2, a0), add(a3, a0))
                    for phi in (0, 1):
                        ok = True
                        for c in src:
                            x = a0
                            for i in range(3):
                                ci = FROB[c[i]] if phi else c[i]
                                if ci:
                                    x = add(x, scale(ci, w[i]))
                            if x not in R:
                                ok = False
                                break
                        if ok:
                            out.append((fr, (a0, a1, a2, a3), phi))
                            if first_only:
                                return out
    return out


def kss_q4():
    """Kopparty-Saraf-Sudan, built here from its definition: the plane z = 0 plus the points
    (b z + b^2, c z + c^2, z) for b, c in F_4 and z != 0."""
    S = set((x, y, 0) for x in range(4) for y in range(4))
    for b in range(4):
        for c in range(4):
            for z in range(1, 4):
                S.add((MUL[b][z] ^ MUL[b][b], MUL[c][z] ^ MUL[c][c], z))
    return frozenset(S)
