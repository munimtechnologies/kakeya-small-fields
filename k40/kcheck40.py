# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Independent Kakeya checker for F_q^3, q = 2^h (shares no code with split.py).

Field: F_2[x] / (irreducible), elements as integers of coefficient bits, multiplication by
shift-and-add with reduction after the full product. A set K is Kakeya iff for each of the
q^2 + q + 1 directions d (normalised (1,a,b), (0,1,b), (0,0,1)) some P in K has P + s d in K
for every s in F_q."""

POLY = {4: (2, 0b111), 8: (3, 0b1011), 16: (4, 0b10011), 32: (5, 0b100101),
        64: (6, 0b1000011)}


def fmul(a, b, q):
    h, poly = POLY[q]
    prod = 0
    for i in range(h):
        if (b >> i) & 1:
            prod ^= a << i
    for i in range(2 * h - 2, h - 1, -1):
        if (prod >> i) & 1:
            prod ^= poly << (i - h)
    return prod


def directions(q):
    out = [(1, a, b) for a in range(q) for b in range(q)]
    out += [(0, 1, b) for b in range(q)]
    out.append((0, 0, 1))
    return out


def check(points, q):
    K = set(tuple(p) for p in points)
    for p in K:
        if len(p) != 3 or not all(0 <= c < q for c in p):
            return {"kakeya": False, "error": "bad point %r" % (p,)}
    tab = [[fmul(s, c, q) for c in range(q)] for s in range(q)]
    missing = []
    lines_found = {}
    for d in directions(q):
        steps = [(tab[s][d[0]], tab[s][d[1]], tab[s][d[2]]) for s in range(q)]
        ok = False
        for p in K:
            if all((p[0] ^ a, p[1] ^ b, p[2] ^ c) in K for (a, b, c) in steps):
                ok = True
                break
        if not ok:
            missing.append(list(d))
    return {"kakeya": not missing, "size": len(K), "directions": len(directions(q)),
            "missing_directions": len(missing), "first_missing": missing[:5]}
