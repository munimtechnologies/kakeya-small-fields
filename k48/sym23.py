# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k48 sym: the symmetry group of k46's 23-point almost Kakeya set in F_3^4.

The maps of F_3^4 that send non-horizontal lines to non-horizontal lines and keep the
horizontal slices as slices are
    g(t, x) = (alpha t + beta, L x + t w + p),  alpha in {1, 2}, beta in F_3, L in GL(3, 3),
    w, p in F_3^3,
a group of order 6 * 11232 * 27 * 27 = 49,128,768.  Each maps almost Kakeya sets to almost
Kakeya sets of the same size.  We list every g with g(S) = S for the 23-point set S, by brute
force over alpha, beta, L, p, w (no shortcuts beyond: g must send each slice onto a slice of
the same size).  The orbit of S under the group then has 49,128,768 / |Stab(S)| members."""
from itertools import product

SET23 = [(0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 0, 1, 1), (0, 1, 0, 0), (0, 1, 0, 1),
         (0, 1, 1, 0), (1, 0, 0, 0), (1, 0, 0, 2), (1, 0, 1, 2), (1, 0, 2, 0), (1, 1, 0, 0),
         (1, 1, 0, 2), (1, 1, 2, 0), (1, 2, 2, 1), (2, 0, 0, 0), (2, 0, 0, 2), (2, 0, 2, 0),
         (2, 1, 1, 2), (2, 2, 0, 0), (2, 2, 0, 2), (2, 2, 2, 0), (2, 2, 2, 1)]

VEC = list(product(range(3), repeat=3))


def det3(M):
    a, b, c = M[0]
    d, e, f = M[1]
    g, h, i = M[2]
    return (a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)) % 3


def gl3():
    out = []
    for flat in product(range(3), repeat=9):
        M = (flat[0:3], flat[3:6], flat[6:9])
        if det3(M):
            out.append(M)
    return out


def apply(M, x):
    return tuple(sum(M[i][j] * x[j] for j in range(3)) % 3 for i in range(3))


def plus(x, y):
    return tuple((a + b) % 3 for a, b in zip(x, y))


def slices(points):
    sl = [set(), set(), set()]
    for p in points:
        sl[p[0]].add(tuple(p[1:]))
    return sl


def stabiliser(points=SET23):
    S = slices(points)
    sizes = [len(s) for s in S]
    G = gl3()
    stab = []
    for alpha, beta in product((1, 2), range(3)):
        img_t = [(alpha * t + beta) % 3 for t in range(3)]
        if any(sizes[img_t[t]] != sizes[t] for t in range(3)):
            continue
        for M in G:
            LS = [[apply(M, x) for x in S[t]] for t in range(3)]
            # t = 0: L S_0 + p = S_{img(0)}
            for p in VEC:
                if {plus(y, p) for y in LS[0]} != S[img_t[0]]:
                    continue
                for w in VEC:
                    w2 = plus(w, w)
                    if ({plus(plus(y, w), p) for y in LS[1]} == S[img_t[1]] and
                            {plus(plus(y, w2), p) for y in LS[2]} == S[img_t[2]]):
                        stab.append({"alpha": alpha, "beta": beta, "L": [list(r) for r in M],
                                     "w": list(w), "p": list(p)})
    return {"group_order": 6 * len(G) * 27 * 27, "GL_order": len(G),
            "stabiliser_order": len(stab), "stabiliser": stab}


def image(g, points):
    out = set()
    M = g["L"]
    for p in points:
        t, x = p[0], p[1:]
        y = apply(M, x)
        y = tuple((y[i] + t * g["w"][i] + g["p"][i]) % 3 for i in range(3))
        out.add(((g["alpha"] * t + g["beta"]) % 3,) + y)
    return out
