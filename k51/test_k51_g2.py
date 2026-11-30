# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51 gate run g2-v1: cost probes for the four expensive cells of the exact F_5^3 search,
(7,8), (7,9), (8,8), (8,9), each with a time cap, taking representatives spread over the
list (stride order) so the per-unit times estimate the whole cell.  Finished units are real
work units (they count toward completing the search).  Also runs the controls.  Asserts only
method facts (controls; any set found is genuine).  Writes OUT/g2-v1.json before asserting."""
import json
import os
import sys
import time
import traceback
import unittest
from math import gcd

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import driver51 as D  # noqa: E402

OUT = os.environ.get("K51_OUT") or r"E:\MV2-Pursuit\work\20261130T120730Z-mathematics\gate-out\k51"
LABEL = "g2-v1"
MADE = "AI agents working in MV2's name; not checked by a human mathematician"


def spread(n):
    s = max(1, n // 3)
    while gcd(s, n) != 1:
        s += 1
    return [(i * s) % n for i in range(n)]


class TestK51G2(unittest.TestCase):
    def test_g2(self):
        t_start = time.time()
        rep = {"label": LABEL, "made_with": MADE, "errors": {}, "units": [], "partial": []}
        try:
            rep["exact50_sha256"] = D.exact50_sha256()
            rep["controls"], rep["controls_ok"] = D.controls()
        except Exception:
            rep["errors"]["controls"] = traceback.format_exc()[-2500:]
        reps = D.Reps(D.E.Space(D.Q, D.M))
        for a, b, cap in ((7, 8, 90.0), (7, 9, 90.0), (8, 8, 150.0), (8, 9, 100.0)):
            try:
                left = t_start + 470.0 - time.time()
                if left <= 5:
                    break
                cap = min(cap, left)
                R = reps.get(a, D.E.Clock(time.time() + cap))
                cap = min(cap, t_start + 470.0 - time.time())
                if cap <= 1:
                    break
                done, partial, _ = D.run_units([(a, b, spread(len(R)), cap)],
                                               time.time() + cap, reps)
                rep["units"] += done
                rep["partial"] += partial
            except D.E.Timeout:
                rep["partial"].append({"a": a, "b": b, "rep": None, "why": "reps timed out"})
            except Exception:
                rep["errors"]["%d,%d" % (a, b)] = traceback.format_exc()[-2500:]
        rep["reps_info"] = {str(k): v for k, v in reps.info.items()}
        rep["seconds"] = round(time.time() - t_start, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)

        self.assertEqual(rep["errors"], {})
        self.assertTrue(rep["controls_ok"], rep["controls"])
        for u in rep["units"] + rep["partial"]:
            for f in u.get("found", []):
                self.assertTrue(f["literal_ok"], u["rep"])
                self.assertEqual(f["size"], f["claimed"], u["rep"])
                self.assertGreaterEqual(f["size"], 39, u["rep"])


if __name__ == "__main__":
    unittest.main()
