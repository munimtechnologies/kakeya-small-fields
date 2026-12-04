# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k64 gate batch kc-v1: the small and middle cells of the 47-point search in F_5^3.

Batch kb-v1 (2026-12-04 12:xxZ, results/kb-v1.json) ran every control and 31 of the 432
first-slice orbits: orbit 0 of each cell, all of (3,11) and (5,10), and orbit 89 of (8,8),
the slowest orbit of the 46-point search.  Every control passed, no hit, 382 CPU seconds in
all, 104 s for the slowest unit.  So the whole search fits in a few timed gate batches.

kc-v1 = every remaining orbit (index 1 and up) of the 16 cells other than (3,11), (5,10),
(7,8) and (8,8), cheapest cells first so the hard stop cuts only the dear ones.  All seven
controls run again (they take about 2 s).  Limits 460/490 s.  Whatever is left over is
listed under "partial" / "not_run" in the report and goes into the next batch.

The test asserts only that the code runs without errors, the orbit counts, and that no hit
fails its literal check; whether a unit is done is read from the report.  Predictions are in
the run folder's predictions.md.  Writes gate-out/k64/kc-v1.json in run 20261204T191130Z's
folder BEFORE asserting."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261204T191130Z-mathematics", "gate-out", "k64")

import kak64 as G  # noqa: E402

ORDER = [(3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7), (6, 6),
         (6, 7), (7, 7), (5, 8), (6, 8), (5, 9), (6, 9)]


class TestK64B(unittest.TestCase):
    def test_b_gate_batch_kc(self):
        self.assertEqual(sorted(ORDER), sorted(c for c in G.CELLS47
                                               if c not in ((3, 11), (5, 10), (7, 8), (8, 8))))
        plan = [(a, b, list(range(1, G.ORBITS[a]))) for a, b in ORDER]
        rep = G.gate_run("kc-v1", plan, unit_seconds=460.0, stop_seconds=490.0,
                         control_seconds=400.0)
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "kc-v1.json"), "w") as fh:
                json.dump(rep, fh, indent=1)
        except Exception:
            pass
        self.assertEqual(rep["errors"], {})
        self.assertEqual(rep["unit_errors"], [])
        self.assertEqual(rep.get("control_errors"), {})
        self.assertEqual(rep["orbit_reps"], {"3": 2, "4": 5, "5": 11, "6": 27, "7": 58})
        self.assertEqual(rep["totals"]["hits_literal_fail"], 0)
        self.assertEqual(rep["totals"]["out_of_range"], 0)


if __name__ == "__main__":
    unittest.main()
