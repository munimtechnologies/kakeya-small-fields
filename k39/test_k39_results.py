# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-check of the committed k39 results (runs comp-v1 and seed3d-v1).

For every prime in results/comp-v1.json: the recorded completion values are recomputed with
kcomp.Comp.value, totals are |Q_p| + completion with |Q_p| = p((p+1)/2)^2, the completion is
at least the Blokhuis-Mazzocca bound (p^2 + 2p - 3)/4, and for p <= 13 the best sets are rebuilt
and checked to be Kakeya. For seed3d-v1 the recorded best sizes are never below the comp-v1
totals' records claimed (no claim of a record is made by either run)."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import kcomp  # noqa: E402

RES = os.path.join(_HERE, "results")


class TestK39Results(unittest.TestCase):
    def test_comp_v1(self):
        with open(os.path.join(RES, "comp-v1.json")) as fh:
            d = json.load(fh)
        self.assertEqual(d.get("errors"), {})
        for ps, rec in d["primes"].items():
            p = int(ps)
            self.assertEqual(rec["piece1"], p * ((p + 1) // 2) ** 2)
            self.assertEqual(rec["best_total"], rec["piece1"] + rec["best_completion"])
            self.assertGreaterEqual(rec["best_completion"], (p * p + 2 * p - 3) // 4)
            self.assertLessEqual(rec["best_completion"], rec["station_completion_value"])
            if p <= 13:
                cp = kcomp.Comp(p, seed=1)
                self.assertEqual(cp.value(rec["best_choice"]), rec["best_completion"])
                self.assertEqual(cp.value(rec["station_choice"]), rec["station_completion_value"])
                rep = kcomp.kakeya_report(p, sorted(kcomp.full_set(p, rec["best_choice"])))
                self.assertTrue(rep["kakeya"])
                self.assertEqual(rep["size"], rec["best_total"])
        exact = {s["p"]: s["exact"] for s in d["summary"]}
        self.assertEqual(exact[7], 16)
        self.assertEqual(exact[11], 41)

    def test_seed3d_v1(self):
        with open(os.path.join(RES, "seed3d-v1.json")) as fh:
            d = json.load(fh)
        self.assertEqual(sorted(d["fields"]), ["11", "19", "7"])
        for ps, rec in d["fields"].items():
            p = int(ps)
            sizes = []
            for run in rec["runs"]:
                self.assertTrue(run["check"]["kakeya"], p)
                self.assertEqual(run["check"]["size"], run["best_size"], p)
                sizes.append(run["best_size"])
            self.assertEqual(rec["best"], min(sizes), p)
            self.assertGreaterEqual(rec["best"], rec["record_before"], p)
            if rec.get("best_points"):
                pts = [tuple(x) for x in rec["best_points"]]
                rep = kcomp.kakeya_report(p, sorted(pts))
                self.assertTrue(rep["kakeya"], p)
                self.assertEqual(rep["size"], rec["best"], p)


if __name__ == "__main__":
    unittest.main()
