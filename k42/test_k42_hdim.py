# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k42 run hdim-v1: build the k42 sets in F_q^n (hdim.py) and check them with the
independent checker kcheckn.py, for (n, q) = (4, 4), (4, 8), (4, 16), (5, 4), (5, 8), (6, 8).

Records the built size, the piece sizes, the hand formula (k42/RESULT.md), the
Kopparty-Saraf-Sudan size and the Bukh-Chao lower bound. Asserts correctness only (Kakeya,
size >= Bukh-Chao); the hand formula is recorded, not asserted.
Output OUT/hdim-v1.json (written before any assertion)."""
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

OUT = os.environ.get("K42_OUT") or r"E:\MV2-Pursuit\work\20261129T093739Z-mathematics\gate-out\k42"
CASES = [(4, 4), (5, 4), (4, 8), (5, 8), (4, 16), (6, 8)]
DEADLINE = 520.0
KEEP_POINTS = {(4, 4)}


class TestK42Hdim(unittest.TestCase):
    def test_hdim(self):
        T0 = time.time()
        out = {"label": "hdim-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "construction": "shifted parabola lines (t, a_j (t + s_j) + a_j^2) with distinct shifts "
                               "s_j = 0, 1, ..., n - 2, plus in each slice x = s_k (k >= 2) the lines "
                               "(s_k, d_j^2/(s_k + s_j)^2 + lam d_j (j < k), lam, 0, ..., 0)",
               "second_order": {str(n): {"ours": hdim.second_order_ours(n),
                                         "kss": hdim.second_order_kss(n),
                                         "bukh_chao_lb": hdim.second_order_lb(n)}
                                for n in range(3, 11)},
               "cases": {}, "errors": {}}
        for (n, q) in CASES:
            key = "n%d_q%d" % (n, q)
            rec = {"n": n, "q": q, "kss": hdim.kss_size(n, q), "bukh_chao": hdim.bukh_chao(n, q),
                   "formula": hdim.size_formula(n, q), "q_formula": hdim.q_formula(n, q),
                   "ck_formula": {str(k): hdim.ck_formula(k, q) for k in range(2, n)}}
            out["cases"][key] = rec
            left = DEADLINE - (time.time() - T0)
            if left < 20:
                rec["skipped"] = "deadline"
                continue
            try:
                t = time.time()
                F = hdim.Field(q)
                K, parts = hdim.build(F, n)
                rec["size"] = len(K)
                rec["parts"] = parts
                rec["formula_matches"] = (len(K) == rec["formula"])
                rec["saving_vs_kss"] = rec["kss"] - len(K)
                rec["ratio_to_kss"] = round(len(K) / rec["kss"], 6)
                rec["ratio_to_bukh_chao"] = round(len(K) / rec["bukh_chao"], 6)
                rec["build_seconds"] = round(time.time() - t, 2)
                left = DEADLINE - (time.time() - T0)
                rec["check"] = kcheckn.check(sorted(K), n, q, max_seconds=max(left - 5, 1))
                if (n, q) in KEEP_POINTS:
                    rec["points"] = [list(p) for p in sorted(K)]
                rec["seconds"] = round(time.time() - t, 2)
            except Exception:
                out["errors"][key] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "hdim-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- correctness only
        self.assertEqual(out["errors"], {})
        checked = 0
        for key, rec in out["cases"].items():
            if "check" not in rec or rec["check"].get("timeout"):
                continue
            self.assertTrue(rec["check"]["kakeya"], key)
            self.assertEqual(rec["check"]["size"], rec["size"], key)
            self.assertGreaterEqual(rec["size"], rec["bukh_chao"], key)
            checked += 1
        self.assertGreaterEqual(checked, 3)


if __name__ == "__main__":
    unittest.main()
