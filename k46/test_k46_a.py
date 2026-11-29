# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k46 run tri-a-v1: method checks, then part 1 of the F_3^4 search.
  (a) method checks: m = 1 (F_3^2, true value q(q+1)/2 = 6) at T = 6 and 5; m = 2 (F_3^3,
      true value 12 by k45's two separate searches) at T = 12 and 11; Dvir's set passes the
      literal check with 3 * 2^m points for m = 1, 2, 3; every orbit computation covers all
      0-containing subsets; 3-subsets of F_3^m (m = 2, 3) fall into 2 orbits.
  (b) F_3^4 (m = 3) with T = 23 (one below Dvir's 24), smallest slice of size 1..5.
OUT/tri-a-v1.json is written before any assertion.  The commit claims only (a) and that every
reported set passes the literal line-by-line check; the outcome of (b) is not asserted."""
import json
import os
import sys
import time
import traceback
import unittest
from math import comb

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import tri  # noqa: E402

OUT = os.environ.get("K46_OUT") or r"E:\MV2-Pursuit\work\20261129T204013Z-mathematics\gate-out\k46"


def dump(out, name):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w") as fh:
        json.dump(out, fh, indent=1)


class TestK46A(unittest.TestCase):
    def test_a(self):
        T0 = time.time()
        out = {"label": "tri-a-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "checks": {}, "dvir": {}, "orbits": {}, "main": None, "errors": {}}
        for key, m, T in (("m1_T6", 1, 6), ("m1_T5", 1, 5), ("m2_T12", 2, 12), ("m2_T11", 2, 11)):
            try:
                out["checks"][key] = tri.search(m, T, max_seconds=60)
            except Exception:
                out["errors"][key] = traceback.format_exc()[-2500:]
        for m in (1, 2, 3):
            try:
                s = tri.dvir_set(m)
                out["dvir"][str(m)] = {"size": len(s), "ok": tri.literal_check(m, s),
                                       "bukh_chao": tri.bukh_chao(m)}
            except Exception:
                out["errors"]["dvir%d" % m] = traceback.format_exc()[-2500:]
        for m, k in ((2, 3), (3, 3), (3, 4)):
            try:
                cube = tri.Cube(m)
                reps, sizes = tri.reps_with_zero(cube, k, cube.gl_generators())
                out["orbits"]["m%d_k%d" % (m, k)] = {"reps": len(reps), "covered": sum(sizes),
                                                     "expected": comb(cube.N - 1, k - 1)}
            except Exception:
                out["errors"]["orbit_m%d_k%d" % (m, k)] = traceback.format_exc()[-2500:]
        dump(out, "tri-a-v1.json")
        try:
            out["main"] = tri.search(3, 23, a_values={1, 2, 3, 4, 5},
                                     max_seconds=max(30.0, 540.0 - (time.time() - T0)))
        except Exception:
            out["errors"]["main"] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        dump(out, "tri-a-v1.json")
        # ---- what the commit message states
        self.assertEqual(out["errors"], {})
        c = out["checks"]
        self.assertTrue(c["m1_T6"]["complete"])
        self.assertEqual(c["m1_T6"]["minimum"], 6)
        self.assertTrue(c["m1_T5"]["complete"])
        self.assertIsNone(c["m1_T5"]["best_found"])
        self.assertTrue(c["m2_T12"]["complete"])
        self.assertEqual(c["m2_T12"]["minimum"], 12)
        self.assertTrue(c["m2_T11"]["complete"])
        self.assertIsNone(c["m2_T11"]["best_found"])
        for m in (1, 2, 3):
            self.assertEqual(out["dvir"][str(m)]["size"], 3 * 2 ** m)
            self.assertTrue(out["dvir"][str(m)]["ok"])
        for key, o in out["orbits"].items():
            self.assertEqual(o["covered"], o["expected"], key)
        self.assertEqual(out["orbits"]["m2_k3"]["reps"], 2)
        self.assertEqual(out["orbits"]["m3_k3"]["reps"], 2)
        for r in list(c.values()) + [out["main"]]:
            if r.get("best_found") is not None:
                self.assertEqual(r["literal_size"], r["best_found"])
                self.assertTrue(r["literal_ok"])


if __name__ == "__main__":
    unittest.main()
