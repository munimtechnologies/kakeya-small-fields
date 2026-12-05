# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k66 estimate: what would the next step, "no Kakeya set in F_5^3 has 48 points", cost?

If the 47-point search (k64 route 1, k65 route 2) ends empty, K(5,3) >= 48 and the next question
is 48.  The same reduction works at T = 48 with one change: the union of lines U still has
|U| >= 45, so K = U plus k <= 3 points (k64 handles k <= 2).  Before writing the k = 3 case we
measure, with k64's unchanged code run at T = 48:

  * the T = 48 threshold and cells (hand computation 2026-12-05: thr 485; 22 cells, the 20 of
    T = 47 plus (4,11) and (7,9); 495 first-slice orbits);
  * per sampled orbit: seconds, canonical second slices, leaves by size; leaves of 45 points
    (k = 3) are what k64 counts as "out_of_range", i.e. the work a k = 3 finisher would face;
  * leaves of 46-48 points ARE finished completely by k64's cases A-C, so any hit here would be
    a 48-point Kakeya set (better than the best known 53, re-checked literally).

Sample: orbit 0 of every T = 48 cell, all 5 orbits of the new cell (4,11), orbits 0-2 of the
new cell (7,9); heaviest cells first.  Limits 240/260 s.  Controls run as in every k64 batch.
This is a cost estimate and a partial search, never a proof of anything.

Writes gate-out/k66/est-v1.json in run 20261205T102842Z's folder BEFORE asserting; asserts only
that the code ran and that no hit failed its literal check."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_K64 = os.path.join(os.path.dirname(_HERE), "k64")
for _p in (_HERE, _K64):
    if _p not in sys.path:
        sys.path.insert(0, _p)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261205T102842Z-mathematics", "gate-out", "k66")

import kak64 as G  # noqa: E402

T48 = 48
HAND48 = [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11), (5, 5), (5, 6),
          (5, 7), (5, 8), (5, 9), (5, 10), (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8),
          (7, 9), (8, 8)]
HEAVY_FIRST = [(8, 8), (7, 9), (7, 8), (7, 7), (6, 9), (6, 8), (5, 10), (4, 11)]


def build_plan(cells):
    order = [c for c in HEAVY_FIRST if c in cells] + [c for c in cells if c not in HEAVY_FIRST]
    plan = []
    for a, b in order:
        if (a, b) == (4, 11):
            idx = [0, 1, 2, 3, 4]
        elif (a, b) == (7, 9):
            idx = [0, 1, 2]
        else:
            idx = [0]
        plan.append((a, b, idx))
    return plan


class TestK66Estimate(unittest.TestCase):
    def test_estimate_t48(self):
        note = {"label": "est-v1", "T": T48, "errors": {}}
        rep = {}
        try:
            thr = G.K.threshold(5, 3, T48)
            cells = [tuple(c) for c in G.K.cells58(5, 2, T48, thr)]
            note.update({"thr48": thr, "cells48": [list(c) for c in cells],
                         "cells48_equals_hand": cells == HAND48,
                         "new_cells_vs_47": [list(c) for c in cells if c not in G.CELLS47]})
            plan = build_plan(cells)
            rep = G.gate_run("k66-est-v1", plan, T=T48, unit_seconds=240.0, stop_seconds=260.0,
                             control_seconds=200.0)
            orb = rep.get("orbit_reps", {})
            if all(str(a) in orb for a, _ in cells):
                note["units48_total"] = sum(orb[str(a)] for a, _ in cells)
        except Exception as exc:  # recorded
            note["errors"]["setup"] = repr(exc)
        note["report"] = rep
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "est-v1.json"), "w") as fh:
                json.dump(note, fh, indent=1)
        except Exception:
            pass
        self.assertEqual(note["errors"], {})
        self.assertEqual(rep.get("errors"), {})
        self.assertEqual(rep.get("unit_errors"), [])
        self.assertEqual(rep.get("control_errors"), {})
        self.assertEqual(rep["totals"]["hits_literal_fail"], 0)


if __name__ == "__main__":
    unittest.main()
