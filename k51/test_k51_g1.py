# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k51 gate run g1-v1: continue the exact F_5^3 search (is Dvir's 45 the minimum?).
1. Controls with proved answers (F_3^3: none at 11, 12 at 12; F_5^2: none at 14, 15 at 15).
2. Reproduction: driver51's work units for cells (6,6) and (6,7), all representatives, must
   give exactly the b_sets / canonical counts that exact50.search() recorded for those
   complete cells at the k50 gate (11856 / 1976 and 150010 / 21430), with no set found.
3. New work: cell (6,9) representatives 11..26 (k50 finished 0..10 and all of (6,6)-(6,8)),
   then cell (7,7), as far as the time allows.  Finished units are recorded; nothing about
   the F_5^3 outcome is asserted except that any set found is genuine.
Writes OUT/g1-v1.json before asserting."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import driver51 as D  # noqa: E402

OUT = os.environ.get("K51_OUT") or r"E:\MV2-Pursuit\work\20261130T120730Z-mathematics\gate-out\k51"
LABEL = "g1-v1"
MADE = "AI agents working in MV2's name; not checked by a human mathematician"
K50_CELLS = {(6, 6): (11856, 1976), (6, 7): (150010, 21430)}


class TestK51G1(unittest.TestCase):
    def test_g1(self):
        t_start = time.time()
        rep = {"label": LABEL, "made_with": MADE, "errors": {}}
        try:
            rep["exact50_sha256"] = D.exact50_sha256()
            rep["controls"], rep["controls_ok"] = D.controls()
        except Exception:
            rep["errors"]["controls"] = traceback.format_exc()[-2500:]
        reps = None
        try:
            reps = D.Reps(D.E.Space(D.Q, D.M))
            done, partial, _ = D.run_units([(6, 6, None, None), (6, 7, None, None)],
                                           t_start + 120.0, reps)
            repro = {}
            for (a, b), (bs, cn) in K50_CELLS.items():
                us = [u for u in done if u["a"] == a and u["b"] == b]
                repro["%d,%d" % (a, b)] = {
                    "units": len(us), "b_sets": sum(u["b_sets"] for u in us),
                    "canonical": sum(u["canonical"] for u in us),
                    "found": sum(len(u["found"]) for u in us),
                    "k50_b_sets": bs, "k50_canonical": cn}
            rep["reproduction"] = repro
            rep["reproduction_partial"] = partial
        except Exception:
            rep["errors"]["reproduction"] = traceback.format_exc()[-2500:]
        try:
            plan = [(6, 9, list(range(11, 27)), None), (7, 7, None, None)]
            done, partial, info = D.run_units(plan, t_start + 470.0, reps)
            rep["units"] = done
            rep["partial"] = partial
            rep["reps_info"] = {str(k): v for k, v in info.items()}
        except Exception:
            rep["errors"]["units"] = traceback.format_exc()[-2500:]
        rep["seconds"] = round(time.time() - t_start, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)

        self.assertEqual(rep["errors"], {})
        self.assertTrue(rep["controls_ok"], rep["controls"])
        for key, r in rep["reproduction"].items():
            self.assertEqual(r["units"], 27, key)
            self.assertEqual(r["b_sets"], r["k50_b_sets"], key)
            self.assertEqual(r["canonical"], r["k50_canonical"], key)
            self.assertEqual(r["found"], 0, key)
        for u in rep["units"] + rep["partial"]:
            for f in u.get("found", []):
                self.assertTrue(f["literal_ok"], u["rep"])
                self.assertEqual(f["size"], f["claimed"], u["rep"])
                self.assertGreaterEqual(f["size"], 39, u["rep"])


if __name__ == "__main__":
    unittest.main()
