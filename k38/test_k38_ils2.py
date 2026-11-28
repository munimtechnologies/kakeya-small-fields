# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38 run ils-v2: after ils-v1 found a 174-point Kakeya set in F_8^3 (below the 176 of
Kopparty-Saraf-Sudan), how far down does local search go, and does the same happen at other q?

Runs (seconds): q = 3 and q = 4 controls (K(3, 3) = 13 and K(3, 4) = 28 are exact, so the
search may never go below them; whether it reaches them is recorded); q = 5 (best known 53,
AlphaEvolve) and q = 7; q = 8 with three ILS seeds and two annealing seeds; q = 16 from random
(ILS and annealing) and from KSS (1216 points). Every best set is re-checked by verify3.py (no
shared code with the search) and pruned greedily. Every size must be at least Dvir's proven
lower bound C(q + 2, 3). Results go to OUT/ils-v2.json, written before any assertion."""
import json
import os
import sys
import time
import unittest
from math import comb

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import ils2  # noqa: E402
import verify3  # noqa: E402

OUT = os.environ.get("K38_OUT") or r"E:\MV2-Pursuit\work\20261128T230804Z-mathematics\gate-out\k38"
LABEL = "ils-v2"
# (name, q, strategy, start, seconds, seed)
PLAN = [
    ("q3_ils", 3, "ils", "random", 4.0, 3001),
    ("q3_anneal", 3, "anneal", "random", 4.0, 3002),
    ("q4_ils", 4, "ils", "random", 6.0, 4001),
    ("q4_anneal", 4, "anneal", "random", 6.0, 4002),
    ("q5_ils", 5, "ils", "random", 20.0, 5001),
    ("q5_anneal", 5, "anneal", "random", 20.0, 5002),
    ("q7_ils", 7, "ils", "random", 20.0, 7001),
    ("q7_anneal", 7, "anneal", "random", 20.0, 7002),
    ("q8_ils_a", 8, "ils", "random", 25.0, 8101),
    ("q8_ils_b", 8, "ils", "random", 25.0, 8102),
    ("q8_ils_c", 8, "ils", "random", 25.0, 8103),
    ("q8_anneal_a", 8, "anneal", "random", 35.0, 8201),
    ("q8_anneal_b", 8, "anneal", "random", 35.0, 8202),
    ("q16_ils", 16, "ils", "random", 45.0, 16001),
    ("q16_anneal", 16, "anneal", "random", 45.0, 16002),
    ("q16_kss_ils", 16, "ils", "kss", 20.0, 16003),
]
REFERENCE = {3: 13, 4: 28, 5: 53, 7: None, 8: 176, 16: 1216}  # exact (3, 4) or best known to us


class TestK38ILS2(unittest.TestCase):
    def test_ils2(self):
        t0 = time.time()
        os.makedirs(OUT, exist_ok=True)
        searches = {}
        runs = {}
        controls = {}
        for name, q, strat, start, secs, seed in PLAN:
            if q not in searches:
                searches[q] = ils2.Search(q, seed)
                F = verify3.GF(q)
                if q in (4, 8, 16):
                    s = searches[q]
                    s.load(s.kss_choice())
                    pts = set(ils2.point_of(p, q) for p in s.points())
                    controls["q%d_kss_tables_equal_verify3" % q] = pts == verify3.kss(F)
                    controls["q%d_kss_size" % q] = len(pts)
            s = searches[q]
            s.reseed(seed)
            st = s.kss_choice() if start == "kss" else s.random_choice()
            res = s.ils(st, secs) if strat == "ils" else s.anneal(st, secs)
            F = verify3.GF(q)
            pts = [tuple(p) for p in res["best_points"]]
            res["n_points"] = len(pts)
            res["kakeya_verify3"] = verify3.is_kakeya(F, pts)
            if res["kakeya_verify3"]:
                pr = verify3.prune(F, pts)
                res["pruned_size"] = len(pr)
                if len(pr) < len(pts):
                    res["pruned_points"] = [list(p) for p in pr]
                    res["pruned_kakeya_verify3"] = verify3.is_kakeya(F, pr)
            res["q"] = q
            res["seed"] = seed
            res["start"] = start
            if q == 16:
                res.pop("best_choice", None)  # the points are kept; the choice list is long
            runs[name] = res
        best = {}
        for name, r in runs.items():
            v = min(r["best_size"], r.get("pruned_size", r["best_size"]))
            q = r["q"]
            if q not in best or v < best[q]["size"]:
                best[q] = {"size": v, "run": name}
        out = {"label": LABEL,
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "question": "how small do local-search Kakeya sets in F_q^3 get, q = 3, 4, 5, 7, 8, 16?",
               "plan": [list(p) for p in PLAN], "reference": {str(k): v for k, v in REFERENCE.items()},
               "dvir_bound": {str(q): comb(q + 2, 3) for q in REFERENCE},
               "controls": controls,
               "best": {str(q): best[q] for q in sorted(best)},
               "below_reference": {str(q): (REFERENCE[q] is not None and best[q]["size"] < REFERENCE[q])
                                   for q in sorted(best)},
               "runs": runs, "seconds_total": round(time.time() - t0, 1)}
        with open(os.path.join(OUT, "ils-v2.json"), "w") as fh:
            json.dump(out, fh, indent=1)

        for q in (4, 8, 16):
            self.assertTrue(controls["q%d_kss_tables_equal_verify3" % q], q)
        self.assertEqual(controls["q4_kss_size"], 28)
        self.assertEqual(controls["q8_kss_size"], 176)
        self.assertEqual(controls["q16_kss_size"], 1216)
        for name, r in runs.items():
            self.assertTrue(r["kakeya_verify3"], name)
            self.assertEqual(r["n_points"], r["best_size"], name)
            if "pruned_points" in r:
                self.assertTrue(r["pruned_kakeya_verify3"], name)
            low = min(r["best_size"], r["pruned_size"])
            self.assertGreaterEqual(low, comb(r["q"] + 2, 3), name)
            if r["q"] == 3:
                self.assertGreaterEqual(low, 13, name)
            if r["q"] == 4:
                self.assertGreaterEqual(low, 28, name)
        self.assertLessEqual(runs["q16_kss_ils"]["best_size"], 1216)


if __name__ == "__main__":
    unittest.main()
