# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Independent Kakeya checker for F_q^3, q = 2^h <= 64 (shares no code with family.py).

Field: polynomial basis over F_2 with the irreducible polynomials below; the product is
formed as a full carry-less product and then reduced from the top degree down.
A set K is Kakeya iff for each of the q^2 + q + 1 directions some line of that direction
lies in K. Every line of direction (1, a, b) meets the plane x = 0, every line of direction
(0, 1, m) meets y = 0 and every line of direction (0, 0, 1) meets z = 0, so it is enough to
try the points of K in that plane as starting points."""

POLY = {2: 0b11, 4: 0b111, 8: 0b1011, 16: 0b10011, 32: 0b100101, 64: 0b1000011}


def mul_table(q):
    poly = POLY[q]
    h = poly.bit_length() - 1
    tab = []
    for a in range(q):
        row = []
        for b in range(q):
            prod = 0
            for i in range(h):
                if (b >> i) & 1:
                    prod ^= a << i
            for deg in range(2 * h - 2, h - 1, -1):
                if (prod >> deg) & 1:
                    prod ^= poly << (deg - h)
            row.append(prod)
        tab.append(row)
    # sanity: no zero divisors (the polynomial is irreducible)
    for a in range(1, q):
        if 0 in tab[a][1:]:
            raise ValueError("zero divisor: polynomial for q = %d is reducible" % q)
    return tab


def check(points, q):
    K = set(tuple(p) for p in points)
    for p in K:
        if len(p) != 3 or not all(0 <= x < q for x in p):
            return {"kakeya": False, "error": "bad point %r" % (p,)}
    tab = mul_table(q)
    plane = {0: [p for p in K if p[0] == 0], 1: [p for p in K if p[1] == 0],
             2: [p for p in K if p[2] == 0]}
    dirs = [(1, a, b) for a in range(q) for b in range(q)]
    dirs += [(0, 1, m) for m in range(q)]
    dirs.append((0, 0, 1))
    missing = []
    for d in dirs:
        steps = [(tab[s][d[0]], tab[s][d[1]], tab[s][d[2]]) for s in range(1, q)]
        cands = plane[0] if d[0] == 1 else (plane[1] if d[1] == 1 else plane[2])
        ok = False
        for (x, y, z) in cands:
            good = True
            for (dx, dy, dz) in steps:
                if (x ^ dx, y ^ dy, z ^ dz) not in K:
                    good = False
                    break
            if good:
                ok = True
                break
        if not ok:
            missing.append(list(d))
    return {"kakeya": not missing, "size": len(K), "directions": len(dirs),
            "missing_directions": len(missing), "first_missing": missing[:5]}
