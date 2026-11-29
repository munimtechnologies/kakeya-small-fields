# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k39 run seed3d-v1: unrestricted local search in F_p^3 started from the structured sets.

Random starts reach 128 at p = 7 but stay far above the Station family at p = 11 (517 against
439, run deep7-v1). Here the iterated local search of k38/gsearch.py (trivial group, one line
per direction) starts instead from piece 1 + the best planar completion that kcomp.py finds in
a few seconds (and, for comparison, from the Station's own completion), at p = 7, 11 and 19.
Every set reported is re-checked by kcomp.kakeya_report, which shares no code with gsearch.
Asserts only correctness. Output: OUT/seed3d-v1.json (written before any assertion)."""
import json
import os
import random
import sys
import time
import traceback
import unittest
from math import comb

_HERE = os.path.dirname(os.path.abspath(__file__))
_K38 = os.path.normpath(os.path.join(_HERE, "..", "k38"))
for _p in (_K38, _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import gsearch  # noqa: E402
import ils2  # noqa: E402
import kcomp  # noqa: E402

OUT = os.environ.get("K39_OUT") or r"E:\MV2-Pursuit\work\20261129T040548Z-mathematics\gate-out\k39"
# (p, [(start, seconds), ...])
PLAN = [(7, [("best_completion", 30.0), ("station", 20.0)]),
        (11, [("best_completion", 100.0), ("station", 60.0)]),
        (19, [("best_completion", 150.0)])]
DEADLINE = 530.0


def choice_from_set(lines, idx):
    out = []
    for k, ch in enumerate(lines):
        j = next((j for j, L in enumerate(ch) if all(i in idx for i in L)), None)
        if j is None:
            raise AssertionError("direction %d has no line in the start set" % k)
        out.append(j)
    return out


class TestK39Seeded(unittest.TestCase):
    def test_seeded(self):
        T0 = time.time()
        out = {"label": "seed3d-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "plan": [[p, runs] for p, runs in PLAN], "fields": {}, "errors": {}}
        for p, runs in PLAN:
            if time.time() - T0 > DEADLINE - 30:
                break
            try:
                rec = {"p": p, "station_formula": kcomp.station_formula(p), "runs": []}
                cp = kcomp.Comp(p, seed=7 * p)
                best_v, best_c = None, None
                t = time.time()
                k = 0
                while time.time() - t < 6.0:
                    k += 1
                    cp.rng = random.Random(70000 + 100 * p + k)
                    start = kcomp.station_choice(p) if k == 1 else cp.random_choice()
                    r = cp.ils(start, 1.5)
                    if best_v is None or r["best_value"] < best_v:
                        best_v, best_c = r["best_value"], r["best_choice"]
                rec["completion_found"] = best_v
                rec["completion_choice"] = best_c
                F = gsearch.Field(p)
                _, lines = ils2.build_lines(F)
                gs = gsearch.GSearch(F, lines, [tuple(range(p ** 3))], random.Random(1))
                starts = {"best_completion": kcomp.full_set(p, best_c),
                          "station": kcomp.full_set(p, kcomp.station_choice(p))}
                best = None
                for si, (name, secs) in enumerate(runs):
                    if time.time() - T0 > DEADLINE - secs * 0.5:
                        secs = max(5.0, DEADLINE - (time.time() - T0) - 10)
                        if time.time() - T0 > DEADLINE - 10:
                            break
                    K = starts[name]
                    idx = set(x + p * y + p * p * z for (x, y, z) in K)
                    ch = choice_from_set(lines, idx)
                    gs.rng = random.Random(90000 + 100 * p + si)
                    res = gs.ils(ch, secs)
                    pts = sorted(tuple(x) for x in res["best_points"])
                    chk = kcomp.kakeya_report(p, pts)
                    run = {"start": name, "start_set_size": len(K),
                           "start_union_size": res["start_size"], "best_size": res["best_size"],
                           "found_after_s": res["best_found_after_s"],
                           "iterations": res["iterations"], "seconds": secs, "check": chk}
                    rec["runs"].append(run)
                    if best is None or len(pts) < len(best):
                        best = pts
                rec["best"] = len(best) if best else None
                rec["below_station"] = bool(best) and len(best) < rec["station_formula"]
                # Station verification notebook, Table 3.1 (read 2026-11-29)
                rec["record_before"] = {7: 128, 11: 437, 19: 2030}[p]
                rec["below_record"] = bool(best) and len(best) < rec["record_before"]
                if best:
                    rec["best_points"] = [list(x) for x in best]
                out["fields"][str(p)] = rec
            except Exception:
                out["errors"][str(p)] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "seed3d-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        self.assertEqual(out["errors"], {})
        for ps, rec in out["fields"].items():
            p = int(ps)
            for run in rec["runs"]:
                self.assertTrue(run["check"]["kakeya"], (p, run["start"]))
                self.assertEqual(run["check"]["size"], run["best_size"], (p, run["start"]))
                self.assertGreaterEqual(run["best_size"], comb(p + 2, 3))
                self.assertLessEqual(run["start_union_size"], run["start_set_size"])


if __name__ == "__main__":
    unittest.main()
