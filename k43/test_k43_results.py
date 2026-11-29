# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-check of the committed k43 results (results/shifted-v1.json) with code written separately
from shifted.py, hdim.py and kcheckn.py:
  * every size equals the k43 formula recomputed here row by row from the design
    (coordinate 1: full row 0, matched row 1; coordinate j >= 2: full row j - 1, matched row 0);
  * every check says Kakeya with all (q^n - 1)/(q - 1) directions and no timeout;
  * the stored point lists over F_4 (74 points in F_4^4, 187 in F_4^5) are re-checked here,
    direction by direction, with a hard-coded multiplication table of F_4;
  * the design search reports ours as optimal for N = 2 and N = 3."""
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


def row_cost(q, N, full, matched):
    A, B = q // 2, q // 4
    rest = N - full - matched
    return q ** full * A ** (matched + rest) - A ** (full + matched) * B ** rest


def ck_size(q, k):
    """Points added by C_k, summing the row costs of the k43 design over all q rows."""
    N = k - 1
    if N == 1:
        return q * q // 4
    full = {}
    matched = {}
    for j in range(N):
        r = j
        mu = 1 if j == 0 else 0
        full[r] = full.get(r, 0) + 1
        matched[mu] = matched.get(mu, 0) + 1
    total = 0
    for lam in range(q):
        total += row_cost(q, N, full.get(lam, 0), matched.get(lam, 0))
    return total


def k43_size(n, q):
    m = n - 1
    return (q + m) * (q // 2) ** m + sum(ck_size(q, k) for k in range(2, m + 1))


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


class TestK43Results(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(RES, "shifted-v1.json")) as fh:
            self.res = json.load(fh)

    def test_sizes_and_checks(self):
        self.assertEqual(self.res["errors"], {})
        seen = {}
        for rec in self.res["cases"]:
            n, q = rec["n"], rec["q"]
            seen[(n, q)] = rec["size"]
            self.assertEqual(rec["size"], k43_size(n, q), (n, q))
            self.assertTrue(rec["formula_matches"], (n, q))
            self.assertFalse(rec["check"].get("timeout"), (n, q))
            self.assertTrue(rec["check"]["kakeya"], (n, q))
            self.assertEqual(rec["check"]["directions"], (q ** n - 1) // (q - 1), (n, q))
            self.assertEqual(rec["check"]["missing_directions"], 0, (n, q))
            self.assertEqual(rec["check"]["size"], rec["size"], (n, q))
            self.assertLess(rec["size"], rec["k42"], (n, q))
            self.assertLess(rec["size"], rec["kss"], (n, q))
            self.assertGreaterEqual(rec["size"], rec["bukh_chao"], (n, q))
            for k in range(2, n):
                self.assertEqual(rec["ck_formula"]["C%d" % k], ck_size(q, k), (n, q, k))
        self.assertEqual(seen, {(4, 4): 74, (4, 8): 824, (4, 16): 10592, (5, 4): 187,
                                (5, 8): 3744, (6, 8): 16608, (5, 16): 90784})

    def test_f4_point_lists(self):
        for rec in self.res["cases"]:
            if rec["q"] != 4:
                continue
            n = rec["n"]
            pts = rec["points"]
            self.assertEqual(len(set(map(tuple, pts))), rec["size"], n)
            count, missing = kakeya_f4(pts, n)
            self.assertEqual((count, missing), ((4 ** n - 1) // 3, 0), n)

    def test_designs(self):
        d = self.res["designs"]
        self.assertTrue(d["N2_q64"]["ours_is_best"])
        self.assertTrue(d["N3_q64"]["ours_is_best"])
        self.assertEqual(d["N2_q64"]["best"], ck_size(64, 3))
        self.assertEqual(d["N3_q64"]["best"], ck_size(64, 4))


if __name__ == "__main__":
    unittest.main()
