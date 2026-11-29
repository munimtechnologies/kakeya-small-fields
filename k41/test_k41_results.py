# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-check of the stored k41 results (results/family-v1.json, results/linear-v1.json) with
code written for this file only (no import of family.py or kcheck41.py).

* The stored point sets (q = 4, 8, 16) are Kakeya sets of the stated size (own field code:
  exponent/log tables; points packed into integers).
* For every q = 4 ... 4096 the direct row count equals the Kloosterman formula
  KSS - (q/4)(N - 1)/2, and for q >= 8 the size is at most q^3/4 + 23 q^2/32 and below KSS.
* linear-v1: the recorded minima equal the family values (W = 14, 56, 216, 880, 3520)."""
import json
import os
import time
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")
OUT = os.environ.get("K41R_OUT") or r"E:\MV2-Pursuit\work\20261129T093739Z-mathematics\gate-out\k41"
PRIM = {4: 0b111, 8: 0b1011, 16: 0b10011}


def field(q):
    exp = []
    x = 1
    for _ in range(q - 1):
        exp.append(x)
        x <<= 1
        if x & q:
            x ^= PRIM[q]
    assert sorted(exp) == list(range(1, q))
    log = {v: i for i, v in enumerate(exp)}

    def mul(a, b):
        if not a or not b:
            return 0
        return exp[(log[a] + log[b]) % (q - 1)]
    return mul


def is_kakeya3(points, q):
    mul = field(q)
    sh = q.bit_length() - 1
    pk = lambda v: v[0] | (v[1] << sh) | (v[2] << (2 * sh))  # noqa: E731
    S = set(pk(p) for p in points)
    dirs = [(1, a, b) for a in range(q) for b in range(q)] + [(0, 1, b) for b in range(q)] + [(0, 0, 1)]
    for d in dirs:
        lead = 0 if d[0] else (1 if d[1] else 2)
        steps = [pk((mul(l, d[0]), mul(l, d[1]), mul(l, d[2]))) for l in range(1, q)]
        found = False
        for p in points:
            if p[lead] != 0:
                continue
            P = pk(p)
            if all((P ^ s) in S for s in steps):
                found = True
                break
        if not found:
            return False, d
    return True, None


class TestK41Results(unittest.TestCase):
    def test_results(self):
        t0 = time.time()
        with open(os.path.join(RES, "family-v1.json")) as fh:
            fam = json.load(fh)
        with open(os.path.join(RES, "linear-v1.json")) as fh:
            lin = json.load(fh)
        rep = {"label": "k41-results-recheck", "sets": {}, "table": {}, "linear": {}}
        for qs, rec in fam["q"].items():
            q = int(qs)
            row = {"total": rec.get("total_direct_best"), "predicted": rec.get("predicted_total"),
                   "kss": rec.get("kss"), "N_max": rec.get("N_max")}
            row["formula"] = rec["kss"] - (q // 4) * ((rec["N_max"] - 1) // 2)
            row["bound_23_32"] = q ** 3 // 4 + 23 * q * q // 32
            rep["table"][qs] = row
            if "points" in rec:
                pts = [tuple(p) for p in rec["points"]]
                ok, miss = is_kakeya3(pts, q)
                rep["sets"][qs] = {"size": len(set(pts)), "kakeya": ok, "missing": miss}
        for qs, rec in lin["exhaustive_linear"].items():
            rep["linear"]["exhaustive_" + qs] = [rec["min_W"], rec["family_W"]]
        for qs, rec in lin["local_linear"].items():
            rep["linear"]["local_" + qs] = [rec["best_W"], rec["family_W"]]
        for qs, rec in lin["general"].items():
            rep["linear"]["general_" + qs] = [rec["best_W"], rec["family_W"]]
        rep["seconds"] = round(time.time() - t0, 2)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "results-recheck.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        self.assertEqual(sorted(rep["sets"]), ["16", "4", "8"])
        for qs, s in rep["sets"].items():
            self.assertTrue(s["kakeya"], qs)
            self.assertEqual(s["size"], fam["q"][qs]["total_direct_best"], qs)
        for qs, row in rep["table"].items():
            q = int(qs)
            self.assertEqual(row["total"], row["predicted"], qs)
            self.assertEqual(row["total"], row["formula"], qs)
            if q >= 8:
                self.assertLess(row["total"], row["kss"], qs)
                self.assertLessEqual(row["total"], row["bound_23_32"], qs)
        for k, (best, famw) in rep["linear"].items():
            self.assertEqual(best, famw, k)


if __name__ == "__main__":
    unittest.main()
