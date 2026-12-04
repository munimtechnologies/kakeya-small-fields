# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k64 gate batch kd-v1: the two biggest cells, (7,8) and (8,8), of the 47-point search.

(7,8) has 58 first-slice orbits (orbit 0 took 14 s in kb-v1) and (8,8) has 116 (orbit 89,
the slowest of the 46-point search, took 104 s).  kd-v1 runs (7,8) orbits 1-57 and then
(8,8) orbits 0-115 except 89, in order, until the hard stop; the report lists what finished,
what was cut ("partial") and what never started ("not_run").  The next batch takes the rest.
All seven controls run again (about 2 s).  Limits 460/490 s.

The test asserts only that the code runs without errors, the orbit counts, and that no hit
fails its literal check.  Writes gate-out/k64/kd-v1.json in run 20261204T191130Z's folder
BEFORE asserting."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261204T191130Z-mathematics", "gate-out", "k64")

import kak64 as G  # noqa: E402


class TestK64C(unittest.TestCase):
    def test_c_gate_batch_kd(self):
        plan = [(7, 8, list(range(1, G.ORBITS[7]))),
                (8, 8, [i for i in range(G.ORBITS[8]) if i != 89])]
        rep = G.gate_run("kd-v1", plan, unit_seconds=460.0, stop_seconds=490.0,
                         control_seconds=400.0)
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "kd-v1.json"), "w") as fh:
                json.dump(rep, fh, indent=1)
        except Exception:
            pass
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertEqual(rep.get("control_errors"), {})
        self.assertEqual(rep["orbit_reps"], {"7": 58, "8": 116})
        self.assertEqual(rep["totals"]["hits_literal_fail"], 0)
        self.assertEqual(rep["totals"]["out_of_range"], 0)


if __name__ == "__main__":
    unittest.main()
