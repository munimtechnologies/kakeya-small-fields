# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k68 tests: the finishing step for any k, and the facts for T = 49 ... 52.

a. On 12 random F_5^3 slice configurations (one line per horizontal class placed in slices 2..4,
   then 1-4 points removed from those lines, so the finishing step has real work), plus_k and
   plus_generic at k = 4 equal plain brute force over all 4-sets of outside points; at k = 3
   they equal k67's published plus_three, at k = 2 k64's plus_two.
b. Thresholds 505 / 525 / 566 and the cells at T = 49, 50, 52 by route 1 (kak58.cells58) and
   route 2 (route48.cells), against the hand lists in kak68.HAND.  The number of AGL(2,5)
   orbits on a-subsets by Burnside's lemma, a = 3..9 (a = 3..8 must equal the known counts).
c. The k = 4 control F_5^2 at 19 in route 1 (every leaf literal, every finishing step against
   brute force, hits closed under AGL(2,5) against brute force over all 19-subsets) and in
   route 2; F_3^2 at 9 in both; F_3^3 at 16 in route 1 (time-capped, recorded).
Writes gate-out/k68/a-v1.json and b-v1.json in run 20261205T191730Z's folder BEFORE asserting;
asserts only invariants (no mismatch, no error) and the T = 49 cell list."""
import json
import os
import random
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
for _p in (_HERE, os.path.join(_ROOT, "k67")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261205T191730Z-mathematics", "gate-out", "k68")

import kak68 as P  # noqa: E402
import route2_t as Q2  # noqa: E402

G, I, K = P.G, P.I, P.K


def _write(name, obj):
    try:
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name), "w") as fh:
            json.dump(obj, fh, indent=1)
    except Exception:
        pass


def random_config4(rng, geo, classes, removed):
    n = geo.n
    slices = [0] * geo.q
    for t, lo, hi in ((0, 3, 6), (1, 4, 8)):
        for x in rng.sample(range(n), rng.randint(lo, hi)):
            slices[t] |= 1 << x
    for t in range(2, geo.q):
        for x in range(n):
            if rng.random() < 0.25:
                slices[t] |= 1 << x
    placed = []
    for cls in classes:
        t = rng.choice([2, 3, 4])
        L = rng.choice(cls)
        slices[t] |= L
        placed += [(t, x) for x in I.members(L)]
    placed = sorted(set(placed))
    for t, x in rng.sample(placed, removed):
        slices[t] &= ~(1 << x)
    return slices


class TestK68(unittest.TestCase):
    def test_a_finishing_and_cells(self):
        note = {"label": "k68-a-v1", "errors": {}, "configs": []}
        mism = {"k4_plus_k": 0, "k4_generic": 0, "k3_plus_k": 0, "k3_generic": 0,
                "k2_generic": 0}
        nonempty4 = uncovered_cfgs = 0
        t0 = time.time()
        try:
            import kak67 as H
            geo = I.Geometry(5, 2)
            classes = K.planar_line_classes(geo)
            ts = [2, 3, 4]
            rng = random.Random(20261205)
            for j in range(12):
                removed = 1 + j % 4
                sl = random_config4(rng, geo, classes, removed)
                unc = len(G.uncovered(sl, classes))
                b4 = P.brute_extra(sl, ts, classes, geo.n, 4)
                p4 = P.plus_k(sl, ts, classes, geo.n, 4)
                g4 = P.plus_generic(sl, ts, classes, geo.n, 4)
                h3 = H.plus_three(sl, ts, classes, geo.n)
                p3 = P.plus_k(sl, ts, classes, geo.n, 3)
                g3 = P.plus_generic(sl, ts, classes, geo.n, 3)
                p2 = G.plus_two(sl, ts, classes, geo.n)
                g2 = P.plus_generic(sl, ts, classes, geo.n, 2)
                mism["k4_plus_k"] += int(p4 != b4)
                mism["k4_generic"] += int(g4 != b4)
                mism["k3_plus_k"] += int(p3 != h3)
                mism["k3_generic"] += int(g3 != h3)
                mism["k2_generic"] += int(g2 != p2)
                nonempty4 += int(bool(b4))
                uncovered_cfgs += int(unc > 0)
                note["configs"].append({"removed": removed, "uncovered_classes": unc,
                                        "outside": len(G.outside_points(sl, ts, geo.n)),
                                        "brute4": len(b4), "plus_k4": len(p4),
                                        "generic4": len(g4), "plus_three": len(h3),
                                        "plus_k3": len(p3), "plus_two": len(p2)})
            note["thr"] = {str(T): [K.threshold(5, 3, T), Q2.R.threshold(5, 3, T)]
                           for T in (48, 49, 50, 51, 52)}
            note["cells"] = {}
            for T in (49, 50, 51, 52):
                thr = K.threshold(5, 3, T)
                c1 = [list(c) for c in K.cells58(5, 2, T, thr)]
                c2 = [list(c) for c in Q2.R.cells(5, 2, T, thr)]
                hand = [list(c) for c in P.HAND[T]] if T in P.HAND else None
                note["cells"][str(T)] = {"route1": c1, "route2": c2, "hand": hand,
                                         "r1_eq_r2": c1 == c2,
                                         "r1_eq_hand": (c1 == hand) if hand else None}
            group = geo.affine_group()
            note["burnside"] = {str(a): I.burnside_orbits(geo.n, a, group) for a in range(3, 10)}
        except Exception:
            note["errors"]["run"] = traceback.format_exc()[-2000:]
        note.update({"mismatch": mism, "nonempty4": nonempty4,
                     "configs_with_uncovered": uncovered_cfgs,
                     "seconds": round(time.time() - t0, 1)})
        _write("a-v1.json", note)
        self.assertEqual(note["errors"], {})
        for k, v in mism.items():
            self.assertEqual(v, 0, k)
        self.assertGreater(nonempty4, 0)
        self.assertEqual(note["thr"]["49"], [505, 505])
        self.assertTrue(note["cells"]["49"]["r1_eq_r2"])
        self.assertTrue(note["cells"]["49"]["r1_eq_hand"])
        for a in range(3, 9):
            self.assertEqual(note["burnside"][str(a)], P.ORBITS[a])

    def test_b_k4_controls(self):
        note = {"label": "k68-b-v1", "errors": {}, "route1": {}, "route2": {}}
        t0 = time.time()
        for name, secs in (("F3_2_T9", 60.0), ("F5_2_T19", 150.0), ("F3_3_T16", 120.0)):
            try:
                note["route1"][name] = P.run_control(name, secs)
            except Exception:
                note["errors"]["route1_" + name] = traceback.format_exc()[-2000:]
        for name, secs in (("F3_2_T9", 60.0), ("F5_2_T19", 120.0)):
            try:
                Q2.patch(49)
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
