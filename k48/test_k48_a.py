# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k48 run lsq-a-v1: local search for almost Kakeya sets in F_5^3 (Dvir: 45 points), with two
controls whose minimum is proved: F_3^4 (minimum 23, k46, two programs) and the plane F_5^2
(minimum q (q + 1) / 2 = 15: q lines of distinct slopes meet pairwise at most once).
Asserts only method facts: no error; the Dvir start has q ((q + 1) / 2)^m points; every walk
ends no larger than its start; the best set's bookkept size equals its literal point count,
it passes the plain line-by-line check, and it is not below the Bukh-Chao bound or the proved
control minima.  Sizes reached in F_5^3 are recorded, not asserted.
Writes OUT/lsq-a-v1.json before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import common48  # noqa: E402
import lsq  # noqa: E402

OUT = os.environ.get("K48_OUT") or r"E:\MV2-Pursuit\work\20261130T004335Z-mathematics\gate-out\k48"


class TestK48A(unittest.TestCase):
    def test_a(self):
        rep = common48.run_cases("lsq-a-v1", [(3, 3, 25.0, 1), (5, 1, 4.0, 1), (5, 2, 75.0, 4)],
                                 OUT, lsq)
        self.assertEqual(rep["errors"], {})
        common48.check_case(self, rep["runs"]["q3_m3"], proved_floor=23)
        common48.check_case(self, rep["runs"]["q5_m1"], proved_floor=15)
        common48.check_case(self, rep["runs"]["q5_m2"])


if __name__ == "__main__":
    unittest.main()
