# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Checks of k63's geometry and literal Kakeya test (no solver needed); the CP-SAT control on
F_3^2 runs only where OR-Tools is installed."""
import itertools
import os
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import cpsat63 as C  # noqa: E402


class TestGeometry(unittest.TestCase):
    def test_counts(self):
        for q, n in ((3, 2), (3, 3), (5, 3)):
            D = C.directions(q, n)
            self.assertEqual(len(D), (q ** n - 1) // (q - 1))
            for d in D:
                Ls = C.lines_of(q, n, d)
                self.assertEqual(len(Ls), q ** (n - 1))
                self.assertEqual(len({p for L in Ls for p in L}), q ** n)

    def test_kakeya_checker(self):
        full = C.all_points(5, 3)
        self.assertTrue(C.is_kakeya(5, 3, full))
        self.assertTrue(C.is_kakeya(5, 3, [p for p in full if p != (0, 0, 0)]))
        self.assertFalse(C.is_kakeya(5, 3, [p for p in full if p[0] != 0]))
        # F_3^2: brute force, the smallest Kakeya set has 7 points
        pts = C.all_points(3, 2)
        sizes = [k for k in range(1, 10)
                 if any(C.is_kakeya(3, 2, S) for S in itertools.combinations(pts, k))]
        self.assertEqual(min(sizes), 7)

    def test_solver_control_if_available(self):
        try:
            import ortools  # noqa: F401
        except Exception:
            self.skipTest("OR-Tools not installed here")
        with tempfile.TemporaryDirectory(prefix="mv2-k63-") as tmp:
            d = C.solve(3, 2, None, 60, 2, tmp, log=lambda *a: None)
        self.assertEqual((d["status"], d["best_size"]), ("OPTIMAL", 7))


if __name__ == "__main__":
    unittest.main()
