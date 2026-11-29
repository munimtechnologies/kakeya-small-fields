# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k45 run exact-v1: exact minimum size of an almost Kakeya set over ALL sets (no linearity).
  (a) method check against brute force over all maps p (p(0) = 0) on tiny cases
      (q, m) = (2, 2), (2, 3), (3, 1), (4, 1), (5, 1), (7, 1), and against the planar value
      q(q+1)/2 for m = 1; each run once with T = the true value and once with T - 1;
  (b) the main searches: F_3^3 (q = 3, m = 2, T = 12) and F_4^3 (q = 4, m = 2, T = 24),
      T = the size of the known construction, so the result is the exact minimum.
Output OUT/exact-v1.json is written before any assertion; the commit claims only (a) and
that every set the search reports passes the literal line-by-line check."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import exact  # noqa: E402

OUT = os.environ.get("K45_OUT") or r"E:\MV2-Pursuit\work\20261129T193319Z-mathematics\gate-out\k45"

TINY = ((2, 2), (2, 3), (3, 1), (4, 1), (5, 1), (7, 1))
MAIN = ((3, 2, 12, 100), (4, 2, 24, 240))


class TestK45Exact(unittest.TestCase):
    def test_exact(self):
        T0 = time.time()
        out = {"label": "exact-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "tiny": {}, "main": {}, "constructions": {}, "errors": {}}
        for q, m in TINY:
            key = "q%d_m%d" % (q, m)
            try:
                t = time.time()
                b = exact.brute_min(q, m)
                rec = {"brute": b, "brute_seconds": round(time.time() - t, 1)}
                at = exact.exact_min(q, m, b, max_seconds=60)
                below = exact.exact_min(q, m, b - 1, max_seconds=60)
                rec["search_at_T"] = {k: at[k] for k in ("minimum", "complete", "seconds",
                                                         "best_size_literal", "best_is_almost_kakeya")
                                      if k in at}
                rec["search_below"] = {k: below[k] for k in ("minimum", "complete", "seconds")}
                if m == 1:
                    rec["planar_formula"] = q * (q + 1) // 2
                out["tiny"][key] = rec
            except Exception:
                out["errors"]["tiny_" + key] = traceback.format_exc()[-2500:]
        for q, m, T, cap in MAIN:
            key = "q%d_m%d" % (q, m)
            try:
                size, ok = exact.construction(q, m)
                out["constructions"][key] = {"size": size, "almost_kakeya": ok,
                                             "bukh_chao": exact.bukh_chao(q, m)}
                out["main"][key] = exact.exact_min(q, m, T, max_seconds=cap)
            except Exception:
                out["errors"]["main_" + key] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "exact-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- what the commit message states, nothing more
        self.assertEqual(out["errors"], {})
        for q, m in TINY:
            rec = out["tiny"]["q%d_m%d" % (q, m)]
            self.assertTrue(rec["search_at_T"]["complete"], (q, m))
            self.assertEqual(rec["search_at_T"]["minimum"], rec["brute"], (q, m))
            self.assertEqual(rec["search_at_T"]["best_size_literal"], rec["brute"], (q, m))
            self.assertTrue(rec["search_at_T"]["best_is_almost_kakeya"], (q, m))
            self.assertTrue(rec["search_below"]["complete"], (q, m))
            self.assertIsNone(rec["search_below"]["minimum"], (q, m))
            if m == 1:
                self.assertEqual(rec["brute"], q * (q + 1) // 2, (q, m))
        self.assertEqual(out["constructions"]["q3_m2"]["size"], 12)
        self.assertEqual(out["constructions"]["q4_m2"]["size"], 24)
        for key in ("q3_m2", "q4_m2"):
            self.assertTrue(out["constructions"][key]["almost_kakeya"], key)
            r = out["main"][key]
            if r.get("best_found") is not None:
                self.assertEqual(r["best_size_literal"], r["best_found"], key)
                self.assertTrue(r["best_is_almost_kakeya"], key)
                self.assertGreaterEqual(r["best_found"], out["constructions"][key]["bukh_chao"], key)


if __name__ == "__main__":
    unittest.main()
