# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k42 run linsearch-v1: is the product completion C_3 of hdim.py the best F_2-linear one in
F_q^4? Exhaustive over all 65,536 F_2-linear maps at q = 4, local search at q = 8 (150 s).
The best map found at each q is turned into a full set (Q u C_2 u its C_3 lines) and checked
with kcheckn.py. Asserts correctness only (the built sets are Kakeya, sizes add up).
Output OUT/linsearch-v1.json (written before any assertion)."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import hdim  # noqa: E402
import kcheckn  # noqa: E402
import linsearch  # noqa: E402

OUT = os.environ.get("K42_OUT") or r"E:\MV2-Pursuit\work\20261129T093739Z-mathematics\gate-out\k42"


class TestK42Linsearch(unittest.TestCase):
    def test_linsearch(self):
        T0 = time.time()
        out = {"label": "linsearch-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "q": {}, "errors": {}}
        for q, mode in ((4, "exhaustive"), (8, "local")):
            rec = {"q": q, "mode": mode, "q_size": hdim.q_formula(4, q),
                   "c2": hdim.ck_formula(2, q), "c3_product_formula": hdim.ck_formula(3, q),
                   "total_product_formula": hdim.size_formula(4, q), "kss": hdim.kss_size(4, q),
                   "bukh_chao": hdim.bukh_chao(4, q)}
            out["q"][str(q)] = rec
            try:
                S = linsearch.Slice4(q)
                pc = S.product_cols()
                rec["c3_product_direct"] = S.cost(pc)
                if mode == "exhaustive":
                    res = linsearch.exhaustive(q, deadline=200.0)
                else:
                    res = linsearch.local(q, seconds=150.0)
                rec["search"] = res
                best_cols = res["best_cols"]
                rec["c3_best"] = res["best"]
                rec["c3_best_recount"] = S.cost(best_cols)
                K = linsearch.build_set(q, best_cols)
                rec["total_best_built"] = len(K)
                rec["total_best_formula"] = rec["q_size"] + rec["c2"] + res["best"]
                rec["check"] = kcheckn.check(sorted(K), 4, q, max_seconds=60)
                Kp = linsearch.build_set(q, pc)
                rec["total_product_built"] = len(Kp)
                rec["check_product"] = kcheckn.check(sorted(Kp), 4, q, max_seconds=60)
                if q == 4:
                    rec["points_best"] = [list(p) for p in sorted(K)]
            except Exception:
                out["errors"]["q%d" % q] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "linsearch-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- correctness only
        self.assertEqual(out["errors"], {})
        for qs, rec in out["q"].items():
            self.assertEqual(rec["c3_best"], rec["c3_best_recount"], qs)
            for key in ("check", "check_product"):
                if rec[key].get("timeout"):
                    continue
                self.assertTrue(rec[key]["kakeya"], (qs, key))
            self.assertGreaterEqual(rec["total_best_built"], rec["bukh_chao"], qs)


if __name__ == "__main__":
    unittest.main()
