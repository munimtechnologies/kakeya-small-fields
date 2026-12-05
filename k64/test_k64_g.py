# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k64 gate batch kg-v1: the (8,8) orbits still missing from the stored batches, highest first.

Stored and merged (test_k64_merge3.py): kb-v1, kc-v1, kd-v1, ke-v1 = 355 of the 432 units, every
control passed, no hit.  ke-v1 finished (8,8) orbits 14-37.  Missing: (8,8) orbits 38-115 except
89, 77 units.  The fourth filing's kf-v1 never wrote a report (the publish pass ended first), so
this batch is shorter: limits 300/320 s, highest index first.  All seven controls run again.

Asserts only: no errors, the orbit count, no hit failing its literal check.  Writes
gate-out/k64/kg-v1.json in run 20261205T102842Z's folder BEFORE asserting."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261205T102842Z-mathematics", "gate-out", "k64")

import kak64 as G  # noqa: E402

LEFT88_DOWN = [i for i in range(115, 37, -1) if i != 89]


class TestK64G(unittest.TestCase):
    def test_g_gate_batch_kg(self):
        self.assertEqual(len(LEFT88_DOWN), 77)
        rep = G.gate_run("kg-v1", [(8, 8, list(LEFT88_DOWN))], unit_seconds=300.0,
                         stop_seconds=320.0, control_seconds=250.0)
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "kg-v1.json"), "w") as fh:
                json.dump(rep, fh, indent=1)
        except Exception:
            pass
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertEqual(rep.get("control_errors"), {})
        self.assertEqual(rep["orbit_reps"], {"8": 116})
        self.assertEqual(rep["totals"]["hits_literal_fail"], 0)
        self.assertEqual(rep["totals"]["out_of_range"], 0)


if __name__ == "__main__":
    unittest.main()
