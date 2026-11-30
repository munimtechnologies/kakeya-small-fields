# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k49 run tabu-e-v1: tabu search in F_5^4 (Dvir: 135 points, Bukh-Chao lower bound 108),
from Dvir's set and one random start.  Same method checks as tabu-a-v1; sizes reached are
recorded only.  Writes OUT/tabu-e-v1.json before asserting."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import common49  # noqa: E402
import tabu49  # noqa: E402

OUT = os.environ.get("K49_OUT") or r"E:\MV2-Pursuit\work\20261130T031310Z-mathematics\gate-out\k49"


class TestK49E(unittest.TestCase):
    def test_e(self):
        rep = common49.run_cases("tabu-e-v1", [(5, 3, 195.0, 1, {})], OUT, tabu49)
        self.assertEqual(rep["errors"], {})
        common49.check_case(self, rep["runs"]["q5_m3"])


if __name__ == "__main__":
    unittest.main()
