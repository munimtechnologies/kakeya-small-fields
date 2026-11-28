# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38: an independent Kakeya checker for F_q^3, q = 4 or 8. It shares no code with ils38.py:
field multiplication is carry-less multiplication with reduction (no tables), points are
(x, y, z) tuples, and every direction is tested against every point of the set as a base."""

DEG = {4: 2, 8: 3}
POLY = {4: 0b111, 8: 0b1011}


def gf_mul(a, b, q):
    k, mod = DEG[q], POLY[q]
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if (a >> k) & 1:
            a ^= mod
    return r


def directions(q):
    out = [(a, b, 1) for a in range(q) for b in range(q)]
    out += [(1, m, 0) for m in range(q)]
    out.append((0, 1, 0))
    return out


def missing_directions(points, q):
    """All directions with no full line inside the set (empty list = Kakeya)."""
    S = set(tuple(p) for p in points)
    miss = []
    for v in directions(q):
        steps = [(gf_mul(t, v[0], q), gf_mul(t, v[1], q), gf_mul(t, v[2], q)) for t in range(1, q)]
        found = False
        for a in S:
            if all((a[0] ^ s[0], a[1] ^ s[1], a[2] ^ s[2]) in S for s in steps):
                found = True
                break
        if not found:
            miss.append(v)
    return miss


def is_kakeya(points, q):
    return not missing_directions(points, q)


def kss_points(q):
    """Kopparty-Saraf-Sudan: the plane z = 0 and (b z + b^2, c z + c^2, z) for z != 0."""
    S = set((x, y, 0) for x in range(q) for y in range(q))
    for z in range(1, q):
        for b in range(q):
            for c in range(q):
                S.add((gf_mul(b, z, q) ^ gf_mul(b, b, q), gf_mul(c, z, q) ^ gf_mul(c, c, q), z))
    return S


def minimal_points(points, q):
    """Points whose removal leaves a Kakeya set (empty for an inclusion-minimal set)."""
    S = [tuple(p) for p in points]
    out = []
    for p in S:
        rest = [r for r in S if r != p]
        if is_kakeya(rest, q):
            out.append(list(p))
    return out
