# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k57 gate run sa-v1: annealing for almost Kakeya sets in F_3^5 below 46 (run 20261202T182143Z).

Phase 1 (controls, six worker processes, about 60 s): annealing from random starts in F_3^3
(proved minimum 12, k45) and F_3^4 (proved minimum 23, k46).  Phase 2 (about 380 s): F_3^5
from MV2's 23-point set times a plane (46 points), from Dvir's set (48) and from random
starts.  Every best set is re-checked line by line by sa57.verify.

Predictions (written before the run): the F_3^3 control reaches 12 (95%); the F_3^4 control
reaches 23 (75%); F_3^5 gets to 46 or less (80%); F_3^5 gets to 45 or less (15%).

Asserts: no worker error; every reported set verified (a line in every non-horizontal
direction) with its size recounted; no set below a proved minimum (12 in F_3^3, 23 in
F_3^4) or below the Bukh-Chao bound (32 in F_3^5); the F_3^3 control reached 12.  Records
(does not assert) everything else.  Writes OUT/sa-v1.json first."""
import json
import multiprocessing
import os
import sys
import time
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import sa57  # noqa: E402

OUT = os.environ.get("K57_OUT") or \
    r"E:\MV2-Pursuit\work\20261202T182143Z-mathematics\gate-out\k57"
LABEL = "sa-v1"
FLOOR = {2: 12, 3: 23, 4: 32}   # proved minima (F_3^3, F_3^4) and Bukh-Chao bound (F_3^5)
KNOWN = {2: 12, 3: 23, 4: 46}   # best known before this run

PHASE1 = ([dict(m=2, kind="random", seconds=20.0, iters=200000, T0=1.0, T1=0.1)] * 2 +
          [dict(m=3, kind="random", seconds=60.0, iters=600000, T0=1.0, T1=0.1)] * 4)
PHASE2 = ([dict(m=4, kind="k49x", seconds=380.0, iters=1500000, T0=0.8, T1=0.1)] * 2 +
          [dict(m=4, kind="dvir", seconds=380.0, iters=1500000, T0=1.0, T1=0.1)] +
          [dict(m=4, kind="random", seconds=380.0, iters=1500000, T0=1.0, T1=0.1)] * 3)


def _jobs(specs, base_seed):
    return [dict(s, seed=base_seed + i) for i, s in enumerate(specs)]


class TestK57SA(unittest.TestCase):
    def test_sa_v1(self):
        t0 = time.time()
        rep = {"label": LABEL, "made_with": "AI agents working in MV2's name; not checked by "
               "a human mathematician", "floors": FLOOR, "known": KNOWN, "errors": {}}
        results = []
        try:
            ctx = multiprocessing.get_context("spawn")
            with ctx.Pool(6) as pool:
                results += pool.map(sa57.worker, _jobs(PHASE1, 5701), chunksize=1)
                rep["phase1_seconds"] = round(time.time() - t0, 1)
                results += pool.map(sa57.worker, _jobs(PHASE2, 5711), chunksize=1)
        except Exception:
            import traceback
            rep["errors"]["pool"] = traceback.format_exc()[-2500:]
        rep["results"] = results
        best = {}
        for r in results:
            m = r.get("args", {}).get("m")
            if r.get("best") is not None and r.get("verified"):
                best[m] = min(best.get(m, 10 ** 9), r["best"])
        rep["best_verified"] = {str(k): v for k, v in sorted(best.items())}
        rep["f35_at_most_45"] = best.get(4, 10 ** 9) <= 45
        rep["total_seconds"] = round(time.time() - t0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, LABEL + ".json"), "w") as fh:
            json.dump(rep, fh, indent=1)

        self.assertEqual(rep["errors"], {})
        self.assertEqual(len(results), len(PHASE1) + len(PHASE2))
        for r in results:
            self.assertNotIn("error", r, r.get("error"))
            m = r["args"]["m"]
            self.assertIsNotNone(r["best"])
            self.assertTrue(r["verified"], (m, r["directions_without_line"]))
            self.assertEqual(r["size_recount"], r["best"])
            self.assertGreaterEqual(r["best"], FLOOR[m])
        self.assertEqual(best.get(2), 12)


if __name__ == "__main__":
    unittest.main()
