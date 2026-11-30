# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k49 run tabu-a-v1: tabu search for almost Kakeya sets in F_5^3 (Dvir: 45 points,
Bukh-Chao lower bound 39), with three controls whose minimum is proved: F_3^3 (12, k45),
F_3^4 (23, k46, two programs) and the plane F_5^2 (15).
Asserts only method facts: no error; k46's 23-point set (hard-coded in tabu49.py) passes the
plain line check and has a line in every direction; every walk's start size is recounted
independently and its best is no larger; Dvir's start has q ((q + 1) / 2)^m points; the best
set's bookkept size equals its literal point count, passes the line-by-line check, and is not
below the Bukh-Chao bound or the proved control minima.  Sizes reached are recorded only.
Writes OUT/tabu-a-v1.json before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import common49  # noqa: E402
import tabu49  # noqa: E402

OUT = os.environ.get("K49_OUT") or r"E:\MV2-Pursuit\work\20261130T031310Z-mathematics\gate-out\k49"


class TestK49A(unittest.TestCase):
    def test_a(self):
        s23 = tabu49.SET23
        L = tabu49.lines_of(3, 3, s23)
        extra = {"set23": {"size": len(set(s23)), "literal_ok": tabu49.literal_ok(3, 3, s23),
                           "directions_with_line": sum(1 for v in L.values() if v is not None)}}
        rep = common49.run_cases("tabu-a-v1", [(3, 2, 5.0, 1, {}), (3, 3, 30.0, 1, {}),
                                               (5, 1, 3.0, 1, {}), (5, 2, 65.0, 4, {})],
                                 OUT, tabu49, extra)
        self.assertEqual(rep["set23"], {"size": 23, "literal_ok": True,
                                        "directions_with_line": 27})
        self.assertEqual(rep["errors"], {})
        common49.check_case(self, rep["runs"]["q3_m2"], proved_floor=12)
        common49.check_case(self, rep["runs"]["q3_m3"], proved_floor=23)
        common49.check_case(self, rep["runs"]["q5_m1"], proved_floor=15)
        common49.check_case(self, rep["runs"]["q5_m2"])


if __name__ == "__main__":
    unittest.main()
