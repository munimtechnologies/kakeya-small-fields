# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k44 run almost-v1: how small can an almost Kakeya set in F_q^(m+1) be, q even?
  (a) the shifted-parabola sets have (q + m)(q/2)^m points: 24 (q=4,m=2), 160 (8,2), 56 (4,3);
  (b) exhaustive over all 65,536 F_2-linear maps at (4, 2);
  (c) normalised complete enumerations at (4, 2), (8, 2), (4, 3) (see RESULT.md: every
      linear map with cost below the construction is covered);
  (d) simulated annealing over ALL maps (no linearity) at (4, 2) and (8, 2).
Output OUT/almost-v1.json is written before any assertion."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import almost  # noqa: E402

OUT = os.environ.get("K44_OUT") or r"E:\MV2-Pursuit\work\20261129T161934Z-mathematics\gate-out\k44"


class TestK44Almost(unittest.TestCase):
    def test_almost(self):
        T0 = time.time()
        out = {"label": "almost-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "construction": {}, "exhaustive": {}, "normalised": {}, "anneal": {},
               "linear_min": {}, "errors": {}}
        spaces = {}
        for q, m in ((4, 2), (8, 2), (4, 3)):
            key = "q%d_m%d" % (q, m)
            try:
                sp = almost.Space(almost.Field(q), m)
                spaces[key] = sp
                pt = almost.shifted_parabola(sp)
                out["construction"][key] = {
                    "q": q, "m": m, "n": m + 1,
                    "formula": almost.construction_size(q, m),
                    "size": almost.size_of(sp, pt),
                    "cost_linear": almost.cost_linear(sp, pt),
                    "kernel_sizes": almost.kernel_sizes(sp, pt),
                    "almost_kakeya": almost.check_almost_kakeya(sp, pt),
                    "bukh_chao": almost.bukh_chao(q, m)}
            except Exception:
                out["errors"]["construction_" + key] = traceback.format_exc()[-2500:]
        try:
            sp = spaces["q4_m2"]
            t = time.time()
            res = almost.exhaustive_linear(sp)
            res["seconds"] = round(time.time() - t, 1)
            pt = almost.table_from_images(sp, res["example"])
            res["example_size_of"] = almost.size_of(sp, pt)
            res["example_kernel_sizes"] = almost.kernel_sizes(sp, pt)
            out["exhaustive"]["q4_m2"] = res
        except Exception:
            out["errors"]["exhaustive_q4_m2"] = traceback.format_exc()[-2500:]
        for key, d0, d1, cap in (("q4_m2", 2, 1, 60), ("q8_m2", 3, 2, 200), ("q4_m3", 3, 2, 120)):
            try:
                sp = spaces[key]
                res = almost.normalised_search(sp, d0, d1, max_seconds=cap)
                pt = almost.table_from_images(sp, res["example_images"])
                res["example_size_of"] = almost.size_of(sp, pt)
                res["example_cost_linear"] = almost.cost_linear(sp, pt)
                res["example_almost_kakeya"] = almost.check_almost_kakeya(sp, pt)
                out["normalised"][key] = res
                c = out["construction"][key]["size"]
                out["linear_min"][key] = {
                    "construction": c,
                    "below_construction_found": res["best"] < c,
                    "linear_minimum": min(c, res["best"]) if res["complete"] else None,
                    "complete": res["complete"]}
            except Exception:
                out["errors"]["normalised_" + key] = traceback.format_exc()[-2500:]
        for key, secs in (("q4_m2", 30), ("q8_m2", 50)):
            try:
                sp = spaces[key]
                res = almost.anneal(sp, secs, seed=44)
                res["best_size_of"] = almost.size_of(sp, res["best_table"])
                res["best_almost_kakeya"] = almost.check_almost_kakeya(sp, res["best_table"])
                out["anneal"][key] = res
            except Exception:
                out["errors"]["anneal_" + key] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "almost-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- what the commit message states, nothing more
        self.assertEqual(out["errors"], {})
        for key, size in (("q4_m2", 24), ("q8_m2", 160), ("q4_m3", 56)):
            c = out["construction"][key]
            self.assertEqual(c["formula"], size, key)
            self.assertEqual(c["size"], size, key)
            self.assertEqual(c["cost_linear"], size, key)
            self.assertTrue(c["almost_kakeya"], key)
            self.assertGreaterEqual(c["size"], c["bukh_chao"], key)
        ex = out["exhaustive"]["q4_m2"]
        self.assertEqual(ex["maps"], 65536)
        self.assertEqual(ex["best"], 24)
        self.assertEqual(ex["example_size_of"], 24)
        for key in ("q4_m2", "q8_m2", "q4_m3"):
            r = out["normalised"][key]
            self.assertTrue(r["complete"], key)
            self.assertEqual(r["example_size_of"], r["best"], key)
            self.assertEqual(r["example_cost_linear"], r["best"], key)
            self.assertTrue(r["example_almost_kakeya"], key)
            self.assertGreaterEqual(r["best"], out["construction"][key]["bukh_chao"], key)
        self.assertEqual(out["normalised"]["q4_m2"]["best"], 24)
        for key in ("q4_m2", "q8_m2"):
            a = out["anneal"][key]
            self.assertEqual(a["best_size_of"], a["best"], key)
            self.assertTrue(a["best_almost_kakeya"], key)
            self.assertGreaterEqual(a["best"], out["construction"][key]["bukh_chao"], key)


if __name__ == "__main__":
    unittest.main()
