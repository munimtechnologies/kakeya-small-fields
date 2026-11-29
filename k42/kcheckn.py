# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Independent Kakeya checker for F_q^n, q = 2^h (shares no code with hdim.py).

Field: polynomial basis with the same primitive polynomials, multiplication through
exponent/logarithm tables of the element x (verified to be primitive).
Points are packed into integers (h bits per coordinate), so adding two points is XOR.
A set K is Kakeya iff for each of the (q^n - 1)/(q - 1) directions d (first nonzero
coordinate 1, at index i) some line P + F d lies in K. Every such line meets the hyperplane
{coordinate i = 0} exactly once, so the starting points tried are the points of K there."""

PRIM = {2: 0b11, 4: 0b111, 8: 0b1011, 16: 0b10011, 32: 0b100101, 64: 0b1000011}


def tables(q):
    poly = PRIM[q]
    exp = [0] * (2 * q)
    x = 1
    for i in range(q - 1):
        exp[i] = x
        x <<= 1
        if x >= q:
            x ^= poly
    if sorted(exp[:q - 1]) != list(range(1, q)):
        raise ValueError("x is not primitive for q = %d" % q)
    for i in range(q - 1, 2 * q):
        exp[i] = exp[i - (q - 1)]
    log = [None] * q
    for i in range(q - 1):
        log[exp[i]] = i
    return exp, log


def check(points, n, q, max_seconds=None):
    import time
    t0 = time.time()
    h = q.bit_length() - 1
    exp, log = tables(q)

    def mul(a, b):
        if a == 0 or b == 0:
            return 0
        return exp[log[a] + log[b]]

    def pack(v):
        r = 0
        for i, c in enumerate(v):
            r |= c << (h * i)
        return r

    pts = set()
    for p in points:
        p = tuple(p)
        if len(p) != n or not all(0 <= c < q for c in p):
            return {"kakeya": False, "error": "bad point %r" % (p,)}
        pts.add(p)
    member = bytearray(q ** n)
    hyper = [[] for _ in range(n)]
    for p in pts:
        P = pack(p)
        member[P] = 1
        for i in range(n):
            if p[i] == 0:
                hyper[i].append(P)
    ndirs = 0
    missing = []
    for i in range(n):
        free = n - 1 - i
        for tail_code in range(q ** free):
            tail = []
            c = tail_code
            for _ in range(free):
                tail.append(c % q)
                c //= q
            d = [0] * i + [1] + tail
            ndirs += 1
            steps = [pack([mul(lam, dc) for dc in d]) for lam in range(1, q)]
            ok = False
            for P in hyper[i]:
                for st in steps:
                    if not member[P ^ st]:
                        break
                else:
                    ok = True
                    break
            if not ok:
                missing.append(d)
            if max_seconds is not None and time.time() - t0 > max_seconds:
                return {"kakeya": None, "timeout": True, "directions_done": ndirs,
                        "missing_directions": len(missing), "size": len(pts)}
    expected = (q ** n - 1) // (q - 1)
    return {"kakeya": (not missing) and ndirs == expected, "size": len(pts),
            "directions": ndirs, "directions_expected": expected,
            "missing_directions": len(missing), "first_missing": missing[:5],
            "seconds": round(time.time() - t0, 2)}
