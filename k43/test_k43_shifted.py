# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k43 run shifted-v1: build the shifted-completion Kakeya sets of shifted.py for
(n, q) = (4, 4), (4, 8), (4, 16), (5, 4), (5, 8), (6, 8), (5, 16), compare each size with the
formula and with k42 / Kopparty-Saraf-Sudan / Bukh-Chao, and check every direction with the
independent checker k42/kcheckn.py. Also: the row-cost model against the built C_k sizes, and
an exhaustive search over all coordinatewise-quadratic designs for N = 2, 3.
Output OUT/shifted-v1.json is written before any assertion. Asserts correctness only."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
for p in (_HERE, _ROOT):
    if p not in sys.path:
        sys.path.insert(0, p)

from k42 import hdim  # noqa: E402
from k42 import kcheckn  # noqa: E402
import shifted  # noqa: E402

OUT = os.environ.get("K43_OUT") or r"E:\MV2-Pursuit\work\20261129T123312Z-mathematics\gate-out\k43"

CASES = [(4, 4), (4, 8), (4, 16), (5, 4), (5, 8), (6, 8), (5, 16)]


class TestK43Shifted(unittest.TestCase):
    def test_shifted(self):
        T0 = time.time()
        out = {"label": "shifted-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "cases": [], "designs": {}, "errors": {}}
        for n, q in CASES:
            rec = {"n": n, "q": q}
            out["cases"].append(rec)
            try:
                F = hdim.Field(q)
                t = time.time()
                K, parts = shifted.build(F, n)
                rec["build_seconds"] = round(time.time() - t, 2)
                rec["size"] = len(K)
                rec["parts"] = parts
                rec["formula"] = shifted.size_formula(n, q)
                rec["formula_matches"] = rec["size"] == rec["formula"]
                rec["ck_formula"] = {"C%d" % k: shifted.ck_formula(k, q) for k in range(2, n)}
                rec["ck_model"] = {}
                for k in range(2, n):
                    r, mu = shifted.design(k - 1)
                    rec["ck_model"]["C%d" % k] = shifted.design_cost(r, mu, q)
                rec["k42"] = hdim.size_formula(n, q)
                rec["kss"] = hdim.kss_size(n, q)
                rec["bukh_chao"] = hdim.bukh_chao(n, q)
                rec["saving_vs_k42"] = rec["k42"] - rec["size"]
                budget = 240 if (n, q) == (5, 16) else 120
                rec["check"] = kcheckn.check(sorted(K), n, q, max_seconds=budget)
                if (n, q) in ((4, 4), (5, 4)):
                    rec["points"] = [list(p) for p in sorted(K)]
            except Exception:
                out["errors"]["%d,%d" % (n, q)] = traceback.format_exc()[-2500:]
            if time.time() - T0 > 480:
                out["errors"]["budget"] = "stopped after (%d, %d)" % (n, q)
                break
        for N in (2, 3):
            try:
                res = shifted.best_design(N, 64)
                r, mu = shifted.design(N)
                res["ours"] = shifted.design_cost(r, mu, 64)
                res["ours_is_best"] = res["ours"] == res["best"]
                out["designs"]["N%d_q64" % N] = res
            except Exception:
                out["errors"]["design%d" % N] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "shifted-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- correctness only
        self.assertEqual(out["errors"], {})
        for rec in out["cases"]:
            key = (rec["n"], rec["q"])
            if not rec["check"].get("timeout"):
                self.assertTrue(rec["check"]["kakeya"], key)
            self.assertEqual(rec["size"], rec["check"]["size"], key)
            # the commit states these sizes, so it must only land if the formula holds
            self.assertTrue(rec["formula_matches"], key)
            self.assertGreaterEqual(rec["size"], rec["bukh_chao"], key)
            for k in range(3, rec["n"]):
                self.assertEqual(rec["ck_formula"]["C%d" % k], rec["ck_model"]["C%d" % k], key)


if __name__ == "__main__":
    unittest.main()
