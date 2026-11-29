# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-check of the committed k44 results (results/almost-v1.json) with code written separately
from almost.py:
  * the shifted-parabola sets are rebuilt here and have 24 (F_4^3), 160 (F_8^3), 56 (F_4^4) points;
  * every example map stored in the results (exhaustive, normalised, annealing) is re-evaluated
    here point by point and has the stored size;
  * every histogram adds up to the number of maps it claims to cover (65,536 linear maps;
    pairs x q^m free choices in each normalised enumeration);
  * no stored size is below the Bukh-Chao bound, and the linear minima are 24, 160 and 56."""
import json
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(_HERE, "results", "almost-v1.json")

POLYS = {4: 0b111, 8: 0b1011}


def gf_mul(a, b, q):
    """Carry-less multiplication modulo the field polynomial (F_4: x^2+x+1, F_8: x^3+x+1)."""
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & q:
            a ^= POLYS[q]
    return r


def h_of(q):
    return q.bit_length() - 1


def scal(q, m, t, u):
    h = h_of(q)
    v = 0
    for j in range(m):
        v |= gf_mul(t, (u >> (j * h)) & (q - 1), q) << (j * h)
    return v


def linear_table(q, m, images):
    """Table of the F_2-linear map sending basis vector i (bit i) to images[i]."""
    N = q ** m
    tab = []
    for u in range(N):
        v, i, x = 0, 0, u
        while x:
            if x & 1:
                v ^= images[i]
            x >>= 1
            i += 1
        tab.append(v)
    return tab


def set_size(q, m, tab):
    N = q ** m
    return sum(len({tab[u] ^ scal(q, m, t, u) for u in range(N)}) for t in range(q))


def parabola(q, m):
    h = h_of(q)
    tab = []
    for u in range(q ** m):
        v = 0
        for j in range(m):
            x = (u >> (j * h)) & (q - 1)
            v |= (gf_mul(x, x, q) ^ gf_mul(j, x, q)) << (j * h)
        tab.append(v)
    return tab


def bukh_chao(q, m):
    return -(-(q ** (2 * m + 1)) // ((2 * q - 1) ** m))


CASES = {"q4_m2": (4, 2), "q8_m2": (8, 2), "q4_m3": (4, 3)}


class TestK44Results(unittest.TestCase):
    def setUp(self):
        with open(RES) as fh:
            self.r = json.load(fh)

    def test_constructions(self):
        self.assertEqual(self.r["errors"], {})
        for key, size in (("q4_m2", 24), ("q8_m2", 160), ("q4_m3", 56)):
            q, m = CASES[key]
            self.assertEqual(set_size(q, m, parabola(q, m)), size, key)
            self.assertEqual(self.r["construction"][key]["size"], size, key)
            self.assertEqual(bukh_chao(q, m), self.r["construction"][key]["bukh_chao"], key)

    def test_exhaustive(self):
        ex = self.r["exhaustive"]["q4_m2"]
        self.assertEqual(sum(ex["histogram"].values()), 65536)
        self.assertEqual(min(int(k) for k in ex["histogram"]), 24)
        self.assertEqual(ex["histogram"]["24"], ex["count"])
        self.assertEqual(set_size(4, 2, linear_table(4, 2, ex["example"])), 24)

    def test_normalised(self):
        for key, (q, m) in CASES.items():
            r = self.r["normalised"][key]
            free = m * h_of(q) - r["d0"] - r["d1"]
            self.assertTrue(r["complete"], key)
            self.assertEqual(sum(r["histogram"].values()), r["pairs"] * (q ** m) ** free, key)
            self.assertEqual(min(int(k) for k in r["histogram"]), r["best"], key)
            self.assertEqual(r["histogram"][str(r["best"])], r["count"], key)
            self.assertEqual(set_size(q, m, linear_table(q, m, r["example_images"])), r["best"], key)
            self.assertGreaterEqual(r["best"], bukh_chao(q, m), key)
        self.assertEqual({k: self.r["normalised"][k]["best"] for k in CASES},
                         {"q4_m2": 24, "q8_m2": 184, "q4_m3": 56})

    def test_anneal(self):
        for key in ("q4_m2", "q8_m2"):
            q, m = CASES[key]
            a = self.r["anneal"][key]
            self.assertEqual(len(a["best_table"]), q ** m, key)
            self.assertEqual(set_size(q, m, a["best_table"]), a["best"], key)
            self.assertEqual(sum(a["run_best_histogram"].values()), a["runs"], key)
        self.assertEqual(self.r["anneal"]["q4_m2"]["best"], 24)
        self.assertEqual(self.r["anneal"]["q8_m2"]["best"], 169)

    def test_linear_minima(self):
        for key, size in (("q4_m2", 24), ("q8_m2", 160), ("q4_m3", 56)):
            lm = self.r["linear_min"][key]
            self.assertTrue(lm["complete"], key)
            self.assertFalse(lm["below_construction_found"], key)
            self.assertEqual(lm["linear_minimum"], size, key)


if __name__ == "__main__":
    unittest.main()
