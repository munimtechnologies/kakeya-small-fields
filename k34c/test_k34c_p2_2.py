# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k34c phase 2, session p2-run-2: classifies, with canon.py, the 28-point Kakeya sets listed
since p2-run-1 (the state file classes-q4.json keeps every set already done, so only new sets
are canonised), and re-checks every class representative with k34b's Kakeya checker."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import canon  # noqa: E402
import classify  # noqa: E402
import indep  # noqa: E402

OUT = os.environ.get("K34C_OUT") or r"E:\MV2-Pursuit\work\20261128T130947Z-mathematics\gate-out\k34c"
LABEL = "p2-run-2"
BUDGET = 150.0


def kss_mask():
    return classify.points_mask(indep.kss_q4(), 4)


class TestPhase2Session(unittest.TestCase):
    def test_phase2_session(self):
        state = os.path.join(OUT, "classes-q4.json")
        self.assertTrue(os.path.exists(state), "state of p2-run-1 missing; refusing to restart")
        sets = classify.load_sets(OUT)
        self.assertTrue(sets, "no listed sets in %s" % OUT)
        st = canon.classify_sets(sets, state, BUDGET, LABEL, kss_mask=kss_mask())
        self.assertGreater(st["n_done"], 0)
        self.assertIsNotNone(st["kss_class"])
        for c in st["classes"]:
            self.assertEqual(c["invariants"]["size"], 28)
            self.assertTrue(c["kakeya"])
            self.assertTrue(indep.kakeya_ok(classify.mask_points(int(c["canon"], 16), 4), 4))


if __name__ == "__main__":
    unittest.main()
