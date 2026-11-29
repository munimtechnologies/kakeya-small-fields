# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-check of the committed k42 results (results/hdim-v1.json, results/linsearch-v1.json) with
code written separately from hdim.py, kcheckn.py and linsearch.py:
  * every size in hdim-v1 equals the k42 formula recomputed here, and every check says Kakeya
    with all (q^n - 1)/(q - 1) directions;
  * the stored point lists over F_4 (the 78-point set in F_4^4 from hdim-v1 and the 74-point
    set from linsearch-v1) are re-checked here, direction by direction, with a hard-coded
    multiplication table of F_4;
  * the linsearch-v1 numbers add up (Q + C_2 + C_3) and the q = 4 search was complete."""
import json
import os
import unittest
from itertools import product

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")

# F_4 = {0, 1, a, a + 1} coded 0, 1, 2, 3 with a^2 = a + 1; addition is XOR.
MUL4 = [[0, 0, 0, 0],
        [0, 1, 2, 3],
        [0, 2, 3, 1],
        [0, 3, 1, 2]]


def k42_size(n, q):
    m = n - 1
    total = (q + m) * (q // 2) ** m
    for k in range(2, m + 1):
        e = k - 1
        total += q ** e - (q // 2) ** e + (q - 2) * ((q // 2) ** e - (q // 4) ** e)
    return total


def kakeya_f4(points, n):
    K = set(tuple(p) for p in points)
    missing = 0
    count = 0
    for d in product(range(4), repeat=n):
        nz = [c for c in d if c]
        if not nz or nz[0] != 1:
            continue
        count += 1
        ok = False
        for p in K:
            if all(tuple(p[i] ^ MUL4[t][d[i]] for i in range(n)) in K for t in (1, 2, 3)):
                ok = True
                break
        if not ok:
            missing += 1
    return count, missing


class TestK42Results(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(RES, "hdim-v1.json")) as fh:
            self.hdim = json.load(fh)
        with open(os.path.join(RES, "linsearch-v1.json")) as fh:
            self.lin = json.load(fh)

    def test_hdim_sizes_and_checks(self):
        self.assertEqual(self.hdim["errors"], {})
        seen = set()
        for rec in self.hdim["cases"].values():
            n, q = rec["n"], rec["q"]
            seen.add((n, q))
            self.assertEqual(rec["size"], k42_size(n, q), (n, q))
            self.assertTrue(rec["check"]["kakeya"], (n, q))
            self.assertEqual(rec["check"]["directions"], (q ** n - 1) // (q - 1), (n, q))
            self.assertEqual(rec["check"]["size"], rec["size"], (n, q))
        self.assertEqual(seen, {(4, 4), (5, 4), (4, 8), (5, 8), (4, 16), (6, 8)})

    def test_hdim_f4_points(self):
        pts = self.hdim["cases"]["n4_q4"]["points"]
        self.assertEqual(len(set(map(tuple, pts))), 78)
        count, missing = kakeya_f4(pts, 4)
        self.assertEqual((count, missing), (85, 0))

    def test_linsearch(self):
        self.assertEqual(self.lin["errors"], {})
        r4 = self.lin["q"]["4"]
        self.assertTrue(r4["search"]["complete"])
        self.assertEqual(sum(r4["search"]["histogram"].values()), 65536)
        self.assertEqual(r4["search"]["best"], 14)
        for qs, c3_product in (("4", 18), ("8", 120)):
            r = self.lin["q"][qs]
            q = int(qs)
            self.assertEqual(r["c3_product_direct"], c3_product)
            self.assertEqual(r["total_best_built"], r["q_size"] + r["c2"] + r["c3_best"])
            self.assertEqual(r["total_product_built"], k42_size(4, q))
            self.assertTrue(r["check"]["kakeya"])
        self.assertEqual(self.lin["q"]["8"]["total_best_built"], 824)
        pts = r4["points_best"]
        self.assertEqual(len(set(map(tuple, pts))), 74)
        count, missing = kakeya_f4(pts, 4)
        self.assertEqual((count, missing), (85, 0))


if __name__ == "__main__":
    unittest.main()
