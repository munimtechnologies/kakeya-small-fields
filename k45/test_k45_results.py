# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k45 results re-check.  Reads results/exact-v1.json, results/indep-v1.json and
results/indep-v2.json and checks, with field arithmetic written here (not imported from
exact.py, indep.py or indep2.py):
  * every stored set (F_3^3: 12 points from all three runs; F_4^3: 24 points from all three)
    holds a line {(t, b + t u)} in each of the q^2 directions (1, u), and has the stated size;
  * the exact search reports itself complete with minimum 12 (F_3^3) and 24 (F_4^3);
  * indep-v1 reports itself complete with minimum 12 for F_3^3;
  * indep-v2 reports itself complete: F_3^3 minimum 12 and nothing at 11 points; F_4^3 a set
    of 24 at T = 24 and nothing at T = 23 (so two separately written programs give 24);
  * the six tiny brute-force checks agree with the search, planar ones with q(q+1)/2.
Writes OUT/results-check-v2.json before asserting."""
import json
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")
OUT = os.environ.get("K45_OUT") or r"E:\MV2-Pursuit\work\20261129T212937Z-mathematics\gate-out\k45"


def gf_mul(q, a, b):
    if q == 3:
        return (a * b) % 3
    # GF(4) = F_2[w]/(w^2 + w + 1); element code = bits of (c0 + c1 w)
    p = 0
    for i in range(2):
        if (b >> i) & 1:
            p ^= a << i
    if p & 4:
        p ^= 0b111
    return p


def gf_add(q, a, b):
    return (a + b) % 3 if q == 3 else a ^ b


def holds_all_lines(q, pts):
    pts = set(tuple(p) for p in pts)
    for u0 in range(q):
        for u1 in range(q):
            ok = False
            for b0 in range(q):
                for b1 in range(q):
                    if all((t, gf_add(q, b0, gf_mul(q, t, u0)), gf_add(q, b1, gf_mul(q, t, u1))) in pts
                           for t in range(q)):
                        ok = True
                        break
                if ok:
                    break
            if not ok:
                return False
    return True


class TestK45Results(unittest.TestCase):
    def test_results(self):
        with open(os.path.join(RES, "exact-v1.json")) as fh:
            ex = json.load(fh)
        with open(os.path.join(RES, "indep-v1.json")) as fh:
            ind = json.load(fh)
        with open(os.path.join(RES, "indep-v2.json")) as fh:
            ind2 = json.load(fh)
        rep = {"label": "results-check-v2", "sets": {}, "indep_v2": {}}
        for key, q in (("q3_m2", 3), ("q4_m2", 4)):
            e = ex["main"][key]
            pts_e = [(t, c[0], c[1]) for t, c in e["best_points"]]
            r = ind["runs"][key]
            pts_i = [tuple(p) for p in r["points"]]
            rep["sets"][key] = {
                "exact_size": len(set(pts_e)), "exact_ok": holds_all_lines(q, pts_e),
                "exact_complete": e["complete"], "exact_minimum": e["minimum"],
                "indep_size": len(set(pts_i)), "indep_ok": holds_all_lines(q, pts_i),
                "indep_complete": r["complete"], "indep_minimum": r["minimum"]}
        for key in ("q3_T12", "q3_T11", "q4_T24", "q4_T23"):
            r = ind2["runs"][key]
            d = {"q": r["q"], "T": r["T"], "complete": r["complete"],
                 "best_found": r["best_found"]}
            if r.get("points"):
                d["size"] = len(set(tuple(p) for p in r["points"]))
                d["ok"] = holds_all_lines(r["q"], r["points"])
            rep["indep_v2"][key] = d
        rep["indep_v2_errors"] = ind2["errors"]
        rep["tiny"] = {k: [v["brute"], v["search_at_T"]["minimum"], v["search_below"]["minimum"],
                           v.get("planar_formula")] for k, v in ex["tiny"].items()}
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "results-check-v2.json"), "w") as fh:
            json.dump(rep, fh, indent=1)
        s3, s4 = rep["sets"]["q3_m2"], rep["sets"]["q4_m2"]
        self.assertEqual((s3["exact_size"], s3["indep_size"]), (12, 12))
        self.assertEqual((s4["exact_size"], s4["indep_size"]), (24, 24))
        for s in (s3, s4):
            self.assertTrue(s["exact_ok"])
            self.assertTrue(s["indep_ok"])
            self.assertTrue(s["exact_complete"])
        self.assertEqual(s3["exact_minimum"], 12)
        self.assertEqual(s4["exact_minimum"], 24)
        self.assertTrue(s3["indep_complete"])
        self.assertEqual(s3["indep_minimum"], 12)
        v2 = rep["indep_v2"]
        self.assertEqual(rep["indep_v2_errors"], {})
        for key in v2:
            self.assertTrue(v2[key]["complete"], key)
        self.assertEqual((v2["q3_T12"]["best_found"], v2["q3_T12"]["size"]), (12, 12))
        self.assertTrue(v2["q3_T12"]["ok"])
        self.assertIsNone(v2["q3_T11"]["best_found"])
        self.assertEqual((v2["q4_T24"]["best_found"], v2["q4_T24"]["size"]), (24, 24))
        self.assertTrue(v2["q4_T24"]["ok"])
        self.assertIsNone(v2["q4_T23"]["best_found"])
        self.assertEqual(len(rep["tiny"]), 6)
        for k, (b, at, below, planar) in rep["tiny"].items():
            self.assertEqual(at, b, k)
            self.assertIsNone(below, k)
            if planar is not None:
                self.assertEqual(b, planar, k)


if __name__ == "__main__":
    unittest.main()
