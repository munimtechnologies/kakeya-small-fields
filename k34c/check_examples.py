# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""A third, independent check of the 28-point Kakeya sets of F_4^3 that represent the classes
found so far by the k34c listing.

Written from scratch: it imports nothing from classify.py, canon.py or k34b/indep.py. Points are
tuples (x, y, z) over F_4 = {0, 1, a, a + 1} coded 0, 1, 2, 3 with a^2 = a + 1 (addition is XOR
of the codes). Lines are listed point by point from a base point and a direction; planes are the
solution sets of the 84 equations u x + v y + w z = e. A set is given as a 64-bit mask in hex,
bit 16 z + 4 x + y for the point (x, y, z) (the encoding of classes-q4.json).

Invariants used to tell sets apart are preserved by every affine bijection of F_4^3 and by the
field automorphism (both send lines to lines and planes to planes), so sets with different
invariants are not equivalent."""
import itertools
from collections import Counter

F4_MUL = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))


def mul(s, t):
    return F4_MUL[s][t]


POINTS = [(x, y, z) for z in range(4) for x in range(4) for y in range(4)]


def index(pt):
    x, y, z = pt
    return 16 * z + 4 * x + y


def from_hex(h):
    m = int(h, 16)
    return frozenset(POINTS[i] for i in range(64) if (m >> i) & 1)


def to_hex(points):
    m = 0
    for p in points:
        m |= 1 << index(p)
    return "%016x" % m


def _directions():
    out = []
    for v in itertools.product(range(4), repeat=3):
        if v == (0, 0, 0):
            continue
        first = [c for c in v if c][0]
        if first == 1:
            out.append(v)
    return out


DIRECTIONS = _directions()


def line(base, d):
    return frozenset((base[0] ^ mul(t, d[0]), base[1] ^ mul(t, d[1]), base[2] ^ mul(t, d[2]))
                     for t in range(4))


LINES_BY_DIRECTION = {d: sorted(set(line(b, d) for b in POINTS), key=sorted) for d in DIRECTIONS}
ALL_LINES = [L for d in DIRECTIONS for L in LINES_BY_DIRECTION[d]]


def _planes():
    out = []
    for n in DIRECTIONS:
        for e in range(4):
            out.append((n, e, frozenset(p for p in POINTS
                                        if mul(n[0], p[0]) ^ mul(n[1], p[1]) ^ mul(n[2], p[2]) == e)))
    return out


PLANES_WITH_NORMAL = _planes()
PLANES = [P for _n, _e, P in PLANES_WITH_NORMAL]


def is_kakeya(S):
    return all(any(L <= S for L in LINES_BY_DIRECTION[d]) for d in DIRECTIONS)


def is_minimal(S):
    """No point can be removed: every 27-point subset misses some direction."""
    return all(not is_kakeya(S - {p}) for p in S)


def _hist(values):
    c = Counter(values)
    return {str(k): c[k] for k in sorted(c)}


def plane_hist(S):
    return _hist(len(P & S) for P in PLANES)


def line_hist(S):
    return _hist(len(L & S) for L in ALL_LINES)


def parallel_profiles(S):
    """For each of the 21 parallel classes of planes, the sorted sizes of its 4 planes."""
    prof = Counter()
    for n in DIRECTIONS:
        sizes = tuple(sorted(len(P & S) for m, _e, P in PLANES_WITH_NORMAL if m == n))
        prof[sizes] += 1
    return {",".join(str(s) for s in k): prof[k] for k in sorted(prof)}


def extra_invariants(S):
    full = [L for L in ALL_LINES if L <= S]
    deg = Counter()
    for L in full:
        for p in L:
            deg[p] += 1
    meet = [sum(1 for M in full if M is not L and (M & L)) for L in full]
    plane_profile = Counter((len(P & S), sum(1 for L in full if L <= P)) for P in PLANES)
    point_planes = Counter(tuple(sorted(len(P & S) for P in PLANES if p in P)) for p in S)
    point_lines = Counter(tuple(sorted(len(L & S) for L in ALL_LINES if p in L)) for p in S)
    return {
        "full_line_degree_of_points": _hist(deg[p] for p in S),
        "full_lines_met_by_each_full_line": _hist(meet),
        "planes_by_size_and_full_lines": {"%d/%d" % k: plane_profile[k] for k in sorted(plane_profile)},
        "point_plane_types": len(point_planes),
        "point_plane_signature": sorted([list(k), v] for k, v in point_planes.items()),
        "point_line_signature": sorted([list(k), v] for k, v in point_lines.items()),
    }


def witness_lines(S):
    """One full line of S in each direction (for the record)."""
    out = {}
    for d in DIRECTIONS:
        for L in LINES_BY_DIRECTION[d]:
            if L <= S:
                out["%d%d%d" % d] = sorted(L)
                break
    return out


def report(hexes):
    rows = []
    for cid, h in hexes:
        S = from_hex(h)
        rows.append({
            "class": cid,
            "set": h,
            "points": sorted(S, key=lambda p: (p[2], p[0], p[1])),
            "size": len(S),
            "kakeya": is_kakeya(S),
            "minimal": is_minimal(S),
            "plane_sizes": plane_hist(S),
            "line_sizes": line_hist(S),
            "parallel_profiles": parallel_profiles(S),
            "extra": extra_invariants(S),
            "witness_lines": witness_lines(S),
        })
    return rows
