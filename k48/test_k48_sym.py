# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k48 run sym-v1: symmetry group of k46's 23-point almost Kakeya set in F_3^4.
Asserts only method facts: no error; GL(3, 3) has 11,232 elements; the identity is in the
stabiliser; every listed symmetry maps the set onto itself (re-checked point by point with a
separate apply function); the stabiliser is closed under composition (it is a group); and
its order divides the group order.  The order itself is recorded, not asserted.
Writes OUT/sym-v1.json before asserting."""
import json
import os
import sys
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import sym23  # noqa: E402

OUT = os.environ.get("K48_OUT") or r"E:\MV2-Pursuit\work\20261130T004335Z-mathematics\gate-out\k48"


def key(g):
    return (g["alpha"], g["beta"], tuple(map(tuple, g["L"])), tuple(g["w"]), tuple(g["p"]))


def compose(g, h):
    """(g o h)(t, x) for maps (t, x) -> (a t + b, L x + t w + p)."""
    a = (g["alpha"] * h["alpha"]) % 3
    b = (g["alpha"] * h["beta"] + g["beta"]) % 3
    L = [[sum(g["L"][i][k] * h["L"][k][j] for k in range(3)) % 3 for j in range(3)]
         for i in range(3)]
    Lw = [sum(g["L"][i][k] * h["w"][k] for k in range(3)) for i in range(3)]
    Lp = [sum(g["L"][i][k] * h["p"][k] for k in range(3)) for i in range(3)]
    # g(a' t + b', y) = (.., L_g y + (a' t + b') w_g + p_g) with y = L_h x + t w_h + p_h
    w = [(Lw[i] + h["alpha"] * g["w"][i]) % 3 for i in range(3)]
    p = [(Lp[i] + h["beta"] * g["w"][i] + g["p"][i]) % 3 for i in range(3)]
    return {"alpha": a, "beta": b, "L": L, "w": w, "p": p}


class TestK48Sym(unittest.TestCase):
    def test_sym(self):
        rep = {"label": "sym-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "result": None, "errors": {}}
        try:
            rep["result"] = sym23.stabiliser()
            S = set(sym23.SET23)
            rep["result"]["all_map_onto"] = all(sym23.image(g, S) == S
                                                for g in rep["result"]["stabiliser"])
            keys = {key(g) for g in rep["result"]["stabiliser"]}
            rep["result"]["closed"] = all(key(compose(g, h)) in keys
                                          for g in rep["result"]["stabiliser"]
                                          for h in rep["result"]["stabiliser"])
            r = rep["result"]
            r["orbit_size"] = r["group_order"] // max(1, r["stabiliser_order"])
        except Exception:
            rep["errors"]["sym"] = traceback.format_exc()[-2500:]
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "sym-v1.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(rep["errors"], {})
        r = rep["result"]
        self.assertEqual(r["GL_order"], 11232)
        self.assertEqual(r["group_order"], 49128768)
        ident = {"alpha": 1, "beta": 0, "L": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                 "w": [0, 0, 0], "p": [0, 0, 0]}
        self.assertIn(key(ident), {key(g) for g in r["stabiliser"]})
        self.assertTrue(r["all_map_onto"])
        self.assertTrue(r["closed"])
        self.assertEqual(r["group_order"] % r["stabiliser_order"], 0)


if __name__ == "__main__":
    unittest.main()
