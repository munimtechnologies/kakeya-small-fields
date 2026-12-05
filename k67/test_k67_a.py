# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k67 tests: the new 3-point finisher (case D) and the T = 48 facts.

1. plus_three equals plain brute force over all triples of outside points on 24 random F_5^3
   slice configurations (Kakeya ones with 0-3 points removed, so the brute force is non-empty in
   many of them); plus_two is compared the same way.
2. Threshold 485 and the 22 cells at T = 48, computed by route 1 (kak58.cells58) and by route 2
   (route48.cells), both equal the hand list.
3. The new controls with k = 3 (F_3^2 at 9, F_5^2 at 18; every leaf checked literally, hits closed
   under AGL(2, q) against brute force) run in route 1 and route 2; their results are recorded.
Writes gate-out/k67/a-v1.json in run 20261205T143237Z's folder BEFORE asserting; asserts only
invariants (no mismatch, no error)."""
import json
import os
import random
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261205T143237Z-mathematics", "gate-out", "k67")

import kak67 as P  # noqa: E402
import route2_48 as Q2  # noqa: E402

G, I, K = P.G, P.I, P.K


def _write(name, obj):
    try:
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name), "w") as fh:
            json.dump(obj, fh, indent=1)
    except Exception:
        pass


def random_config(rng, geo, classes, removed):
    n = geo.n
    slices = [0] * geo.q
    for t, lo, hi in ((0, 3, 6), (1, 4, 8)):
        for x in rng.sample(range(n), rng.randint(lo, hi)):
            slices[t] |= 1 << x
    for t in range(2, geo.q):
        for x in range(n):
            if rng.random() < 0.2:
                slices[t] |= 1 << x
    for cls in classes:
        slices[rng.randrange(geo.q)] |= rng.choice(cls)
    cand = [(t, x) for t in range(2, geo.q) for x in range(n) if (slices[t] >> x) & 1]
    for t, x in rng.sample(cand, removed):
        slices[t] &= ~(1 << x)
    return slices


class TestK67(unittest.TestCase):
    def test_a_plus_three_and_cells(self):
        note = {"label": "k67-a-v1", "errors": {}, "configs": []}
        mism3 = mism2 = nonempty3 = 0
        t0 = time.time()
        try:
            geo = I.Geometry(5, 2)
            classes = K.planar_line_classes(geo)
            ts = [2, 3, 4]
            rng = random.Random(20261205)
            for j in range(24):
                removed = j % 4
                sl = random_config(rng, geo, classes, removed)
                p3 = P.plus_three(sl, ts, classes, geo.n)
                b3 = P.brute_extra(sl, ts, classes, geo.n, 3)
                p2 = G.plus_two(sl, ts, classes, geo.n)
                b2 = P.brute_extra(sl, ts, classes, geo.n, 2)
                mism3 += int(p3 != b3)
                mism2 += int(p2 != b2)
                nonempty3 += int(bool(b3))
                note["configs"].append({"removed": removed,
                                        "outside": len(G.outside_points(sl, ts, geo.n)),
                                        "plus_three": len(p3), "brute3": len(b3),
                                        "plus_two": len(p2), "brute2": len(b2)})
            thr = K.threshold(5, 3, 48)
            note["thr48_route1"] = thr
            note["thr48_route2"] = Q2.R.threshold(5, 3, 48)
            note["cells48_route1"] = [list(c) for c in K.cells58(5, 2, 48, thr)]
            note["cells48_route2"] = [list(c) for c in Q2.R.cells(5, 2, 48, thr)]
            note["hand48"] = [list(c) for c in P.HAND48]
        except Exception:
            note["errors"]["run"] = traceback.format_exc()[-2000:]
        note.update({"mismatch3": mism3, "mismatch2": mism2, "nonempty3": nonempty3,
                     "seconds": round(time.time() - t0, 1)})
        _write("a-v1.json", note)
        self.assertEqual(note["errors"], {})
        self.assertEqual(mism3, 0)
        self.assertEqual(mism2, 0)
        self.assertGreater(nonempty3, 0)
        self.assertEqual(note["thr48_route1"], 485)
        self.assertEqual(note["thr48_route2"], 485)
        self.assertEqual(note["cells48_route1"], note["hand48"])
        self.assertEqual(note["cells48_route2"], note["hand48"])

    def test_b_k3_controls(self):
        note = {"label": "k67-b-v1", "errors": {}, "route1": {}, "route2": {}}
        t0 = time.time()
        for name, secs in (("F3_2_T9", 60.0), ("F5_2_T18", 150.0)):
            try:
                note["route1"][name] = P.run_control(name, secs)
            except Exception:
                note["errors"]["route1_" + name] = traceback.format_exc()[-2000:]
        for name, secs in (("F3_2_T9", 60.0), ("F5_2_T18", 120.0)):
            try:
                Q2.patch()
                note["route2"][name] = Q2.R.run_control(name, secs)
            except Exception:
                note["errors"]["route2_" + name] = traceback.format_exc()[-2000:]
        note["seconds"] = round(time.time() - t0, 1)
        _write("b-v1.json", note)
        self.assertEqual(note["errors"], {})
        for r in note["route1"].values():
            for k in P.MISMATCH_KEYS:
                if k != "out_of_range" or r.get("complete"):
                    self.assertEqual(r.get(k), 0, k)
        for r in note["route2"].values():
            self.assertEqual(r.get("horizontal_mismatch"), 0)
            self.assertEqual(r.get("hits_literal_fail"), 0)
            self.assertEqual(r.get("literal_not_almost"), 0)


if __name__ == "__main__":
    unittest.main()
