# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-check of the committed k40 results (results/exact-v1.json, results/search-v1.json).

Rebuilds nothing: reads the stored point sets of the best q = 8 (exact run), q = 16 and
q = 32 (search run) and checks them with a small checker written here (log/antilog field
tables, shares no code with split.py or kcheck40.py): sizes 174, 1208, 8920 and the Kakeya
property (every one of the q^2 + q + 1 directions has a full line inside the set)."""
import json
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results")
POLY = {8: 0b1011, 16: 0b10011, 32: 0b100101}


def field_tables(q):
    poly, h = POLY[q], q.bit_length() - 1
    n = q - 1
    for g in range(2, q):
        exp, x = [], 1
        for _ in range(n):
            exp.append(x)
            y, a, b = 0, x, g          # y = x * g
            while b:
                if b & 1:
                    y ^= a
                b >>= 1
                a <<= 1
                if a & q:
                    a ^= poly
            x = y
        if x == 1 and len(set(exp)) == n:
            log = [0] * q
            for i, e in enumerate(exp):
                log[e] = i
            return exp + exp, log
    raise ValueError("no generator")


def is_kakeya(points, q):
    exp, log = field_tables(q)

    def mul(a, b):
        return 0 if a == 0 or b == 0 else exp[log[a] + log[b]]

    K = set(map(tuple, points))
    starts = {0: [p for p in K if p[0] == 0], 1: [p for p in K if p[1] == 0],
              2: [p for p in K if p[2] == 0]}
    dirs = [(1, a, b) for a in range(q) for b in range(q)] + [(0, 1, m) for m in range(q)] + [(0, 0, 1)]
    for d in dirs:
        key = 0 if d[0] else (1 if d[1] else 2)
        steps = [(mul(s, d[0]), mul(s, d[1]), mul(s, d[2])) for s in range(1, q)]
        if not any(all((x ^ a, y ^ b, z ^ c) in K for (a, b, c) in steps)
                   for (x, y, z) in starts[key]):
            return False, len(K)
    return True, len(K)


class TestK40Results(unittest.TestCase):
    def test_exact_q8(self):
        with open(os.path.join(RES, "exact-v1.json")) as fh:
            ex = json.load(fh)
        rec = ex["q"]["8"]
        self.assertEqual(rec["exact_all"]["min"], 14)
        self.assertEqual(rec["exact_star"]["min"], 14)
        self.assertTrue(rec["exact_all"]["complete"] and rec["exact_star"]["complete"])
        ok, n = is_kakeya(rec["exact_all"]["points"], 8)
        self.assertTrue(ok)
        self.assertEqual(n, 174)

    def test_search_q16_q32(self):
        with open(os.path.join(RES, "search-v1.json")) as fh:
            se = json.load(fh)
        want = {16: 1208, 32: 8920}
        seen = set()
        for rec in se["runs"]:
            q = rec.get("q")
            if q in want and "points" in rec and q not in seen:
                ok, n = is_kakeya(rec["points"], q)
                self.assertTrue(ok, q)
                self.assertEqual(n, want[q])
                seen.add(q)
        self.assertEqual(seen, {16, 32})


if __name__ == "__main__":
    unittest.main()
