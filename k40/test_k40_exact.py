# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k40 run exact-v1: exact one-slice completion of the split KSS construction, q = 4 and 8.

Controls: the split Q-part has q^3/4 + q^2/2 points; with c(u) = u^2 the completion costs
q^2/4 and the full set has the KSS size q^3/4 + 3q^2/4 and is Kakeya (independent checker).
Then exact minimum W(q) (u over F_q) and W*(q) (u != 0, the u = 0 line moved to slice 1) by
depth-first search, the number of optimal c, the fibre profile of a witness, and the full set
built from it, checked by kcheck40.py. Total = q^3/4 + q^2/2 + W.
Asserts correctness only. Output OUT/exact-v1.json (written before any assertion)."""
import json
import os
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import kcheck40  # noqa: E402
import split  # noqa: E402

OUT = os.environ.get("K40_OUT") or r"E:\MV2-Pursuit\work\20261129T052218Z-mathematics\gate-out\k40"
RECORD = {4: 28, 8: 174}      # 28 = K(3, 4) exact (k34); 174 ours (k38)
LIMIT = {4: 10.0, 8: 130.0}   # per variant; the tie count may use as much again


class TestK40Exact(unittest.TestCase):
    def test_exact(self):
        T0 = time.time()
        out = {"label": "exact-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "question": "minimum one-slice completion W(q) of the split KSS construction "
                           "(f(a) = a^2, g(b) = b^2 + b) in F_q^3; total = q^3/4 + q^2/2 + W",
               "q": {}, "errors": {}}
        sets = {}
        for q in (4, 8):
            rec = {"q": q, "kss": split.kss_size(q), "split_piece1_formula": split.split_piece1(q),
                   "bukh_chao": split.bukh_chao(q), "record_before": RECORD[q]}
            out["q"][str(q)] = rec
            try:
                S = split.Split(q)
                rec["piece1"] = S.piece1
                rec["Z"] = S.Z
                sq = [S.F.mul[u][u] for u in range(q)]
                rec["w_of_u_squared"] = S.w_value(sq)
                Kc = S.build_single(sq)
                rec["control_set"] = kcheck40.check(Kc, q)
                for star in (False, True):
                    key = "star" if star else "all"
                    ex = S.exact_w(star=star, time_limit=LIMIT[q])
                    rec["exact_" + key] = ex
                    if ex["witness"] is not None:
                        us = range(1, q) if star else range(q)
                        ex["value_recount"] = S.w_value(ex["witness"], us)
                        ex["profile"] = S.row_profile(ex["witness"], us)
                        K = S.build_single(ex["witness"], star=star)
                        ex["total"] = len(K)
                        ex["total_formula"] = S.piece1 + ex["min"]
                        ex["check"] = kcheck40.check(K, q)
                        ex["below_record"] = len(K) < RECORD[q]
                        ex["below_kss"] = len(K) < split.kss_size(q)
                        sets[(q, key)] = K
                        if len(K) < split.kss_size(q):
                            ex["points"] = [list(p) for p in sorted(K)]
            except Exception:
                out["errors"]["q%d" % q] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "exact-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- correctness only
        self.assertEqual(out["errors"], {})
        for qs, rec in out["q"].items():
            q = int(qs)
            self.assertEqual(rec["piece1"], rec["split_piece1_formula"])
            self.assertEqual(rec["w_of_u_squared"], q * q // 4)
            self.assertTrue(rec["control_set"]["kakeya"])
            self.assertEqual(rec["control_set"]["size"], rec["kss"])
            for key in ("all", "star"):
                ex = rec["exact_" + key]
                if ex["witness"] is None:
                    continue
                self.assertEqual(ex["value_recount"], ex["min"])
                self.assertEqual(ex["total"], ex["total_formula"])
                self.assertTrue(ex["check"]["kakeya"])
                self.assertGreaterEqual(ex["total"], rec["bukh_chao"])
                if q == 4:
                    self.assertGreaterEqual(ex["total"], 28)   # K(3, 4) = 28


if __name__ == "__main__":
    unittest.main()
