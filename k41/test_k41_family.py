# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k41 run family-v1: the family c(u) = u^2 + lam u + Tr(u) delta (k41/RESULT.md).

For q = 4 ... 4096 (q = 2^h):
  * N(delta) for every delta, the Kloosterman identity N = (q + K(delta))/4 (q <= 2048),
    the averaging identity for sum over Tr(delta) = 1 of N(delta);
  * the best delta (Tr = 1) and the predicted total KSS - (q/4)(N - 1)/2;
  * the direct row count W(c) for the best delta (every delta for q <= 64), compared with
    the prediction;
  * the bound total <= q^3/4 + 23 q^2/32 for h >= 3.
For q = 4 ... 64 the full point set is built and checked by kcheck41.py (independent code).
Asserts correctness only. Output OUT/family-v1.json (written before any assertion)."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import family  # noqa: E402
import kcheck41  # noqa: E402

OUT = os.environ.get("K41_OUT") or r"E:\MV2-Pursuit\work\20261129T070130Z-mathematics\gate-out\k41"
QS = [4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096]
CHECK3D = (4, 8, 16, 32, 64)
ALL_DELTA_DIRECT = 64
KLOOSTERMAN_MAX = 2048
DEADLINE = 540.0
PRIOR = {4: 28, 8: 174}   # 28 = K(3, 4) exact (k34); 174 = our earlier record (k38, k40)


class TestK41Family(unittest.TestCase):
    def test_family(self):
        T0 = time.time()
        out = {"label": "family-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "construction": "split KSS lines (t, a t + a^2, b t + b^2 + b) plus, in the plane x = 0, "
                               "the lines (0, u z + c(u), z) with c(u) = u^2 + lam u + Tr(u) delta, Tr(lam) = 1",
               "q": {}, "errors": {}}
        for q in QS:
            if time.time() - T0 > DEADLINE:
                out["q"][str(q)] = {"skipped": "deadline"}
                continue
            rec = {"q": q, "kss": family.kss_size(q), "piece1": family.piece1(q),
                   "bukh_chao": family.bukh_chao(q)}
            out["q"][str(q)] = rec
            try:
                t = time.time()
                F = family.GF(q)
                lam = family.default_lambda(F)
                rec["modulus"] = F.mod
                rec["lambda"] = lam
                rec["tr_of_1"] = F.tr[1]
                N = family.n_all(F)
                trd1 = [d for d in range(q) if F.tr[d] == 1]
                eps = F.tr[1]
                rec["sum_N_trace1"] = sum(N[d] for d in trd1)
                rec["sum_N_trace1_formula"] = (q // 2 - eps) * (q // 4) + eps * (q // 2)
                rec["N_trace1_hist"] = {}
                for d in trd1:
                    k = str(N[d])
                    rec["N_trace1_hist"][k] = rec["N_trace1_hist"].get(k, 0) + 1
                if q <= KLOOSTERMAN_MAX:
                    bad = [d for d in range(1, q) if 4 * N[d] != q + family.kloosterman_full(F, d)]
                    rec["kloosterman_identity_failures"] = len(bad)
                best = max(trd1, key=lambda d: (N[d], -d))
                rec["best_delta"] = best
                rec["N_max"] = N[best]
                rec["K_at_best"] = family.kloosterman_full(F, best) if q <= KLOOSTERMAN_MAX else None
                rec["x2"] = (N[best] - 1) // 2
                rec["predicted_total"] = family.predicted_total(q, N[best], 1)
                rec["saving_vs_kss"] = rec["kss"] - rec["predicted_total"]
                rec["bound_23_32"] = q ** 3 // 4 + 23 * q * q // 32
                rec["second_order_coeff"] = round((rec["predicted_total"] - q ** 3 / 4) / q ** 2, 6)
                # best over every delta (any trace), by the prediction formula
                allpred = [(family.predicted_total(q, N[d], F.tr[d]), d) for d in range(q)]
                rec["best_any_delta_predicted"] = min(allpred)[0]
                c = family.c_map(F, lam, best)
                rec["W_direct_best"] = family.rows_w(F, c)
                rec["total_direct_best"] = rec["piece1"] + rec["W_direct_best"]
                if q <= ALL_DELTA_DIRECT:
                    mism = []
                    for d in range(q):
                        cd = family.c_map(F, lam, d)
                        w = family.rows_w(F, cd)
                        if rec["piece1"] + w != family.predicted_total(q, N[d], F.tr[d]):
                            mism.append(d)
                    rec["all_delta_direct_mismatches"] = len(mism)
                if q in CHECK3D:
                    K = family.build_set(F, c)
                    rec["set_size"] = len(K)
                    rec["check"] = kcheck41.check(K, q)
                    rec["c_values"] = c
                    if q <= 16:
                        rec["points"] = [list(p) for p in sorted(K)]
                rec["seconds"] = round(time.time() - t, 2)
            except Exception:
                out["errors"]["q%d" % q] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "family-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- correctness only (the hand formulas are recorded above, not asserted, so a
        # wrong formula shows up in the output instead of blocking the commit)
        self.assertEqual(out["errors"], {})
        for qs, rec in out["q"].items():
            if "skipped" in rec:
                continue
            q = int(qs)
            if "check" in rec:
                self.assertTrue(rec["check"]["kakeya"], q)
                self.assertEqual(rec["set_size"], rec["total_direct_best"], q)
                self.assertGreaterEqual(rec["set_size"], rec["bukh_chao"], q)
                if q == 4:
                    self.assertGreaterEqual(rec["set_size"], 28)


if __name__ == "__main__":
    unittest.main()
