# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38: the 174-point Kakeya set of F_8^3 found by run ils-v1 (results/ils-v1.json), re-checked
by verify3.py, a third program that shares no code with the search (ils38.py) or the first
checker (kcheck38.py). It must have 174 distinct points, contain a line in each of the 73
directions, and be inclusion-minimal (no point can be removed). Controls: the field axioms hold
for every field verify3 builds; verify3 rebuilds the Kopparty-Saraf-Sudan sets itself (28 points
at q = 4, 176 at q = 8) and finds them Kakeya; KSS at q = 8 minus one plane point is not Kakeya;
random affine images of the 174-point set stay Kakeya; five lines checked by hand are present.
A summary goes to OUT/verify3-174.json before any assertion."""
import json
import os
import random
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import verify3  # noqa: E402

RES = os.path.join(_HERE, "results", "ils-v1.json")
FALLBACK = r"E:\MV2-Pursuit\work\20261128T211520Z-mathematics\gate-out\k38\ils-v1.json"
OUT = os.environ.get("K38_OUT") or r"E:\MV2-Pursuit\work\20261128T230804Z-mathematics\gate-out\k38"


def load_results():
    path = RES if os.path.exists(RES) else FALLBACK
    with open(path) as fh:
        return json.load(fh)


class TestK38Set174(unittest.TestCase):
    def test_fields(self):
        for q in (2, 3, 4, 5, 7, 8, 16):
            self.assertTrue(verify3.GF(q).check_axioms(), q)
        F8 = verify3.GF(8)
        # x = 2, x^2 = 4, x^3 = x + 1 = 3 in the coding shared by the k38 programs
        self.assertEqual(F8.mul(2, 2), 4)
        self.assertEqual(F8.mul(2, 4), 3)
        self.assertEqual(F8.mul(4, 4), 6)

    def test_set174(self):
        d = load_results()
        r = d["runs"]["q8_random"]
        pts = [tuple(p) for p in r["best_points"]]
        F = verify3.GF(8)
        rep = verify3.report(F, pts)
        rng = random.Random(174)
        images = [verify3.random_affine_image(F, pts, rng) for _ in range(3)]
        img_ok = [len(set(im)) == 174 and verify3.is_kakeya(F, im) for im in images]
        summary = {"label": "verify3-174",
                   "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
                   "set": "runs.q8_random.best_points of k38/results/ils-v1.json",
                   "report": rep, "affine_images_kakeya": img_ok}
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "verify3-174.json"), "w") as fh:
            json.dump(summary, fh, indent=1)

        self.assertEqual(d["best_q8"], 174)
        self.assertEqual(len(pts), 174)
        self.assertEqual(len(set(pts)), 174)
        for p in pts:
            self.assertTrue(all(0 <= c < 8 for c in p))
        self.assertTrue(rep["kakeya"])
        self.assertEqual(rep["n_directions"], 73)
        self.assertEqual(rep["missing"], 0)
        self.assertEqual(rep["removable_points"], 0)
        self.assertEqual(sum(rep["layer_sizes_z"]), 174)
        self.assertEqual(rep["layer_sizes_z"], [26, 19, 21, 23, 20, 24, 19, 22])
        self.assertTrue(all(img_ok))
        S = set(pts)
        for t in range(8):
            self.assertIn((7, 6, t), S)                    # direction (0, 0, 1)
            self.assertIn((1 ^ t, 3, t), S)                # direction (1, 0, 1)
            self.assertIn((F.add(7, F.mul(2, t)), 0, t), S)  # direction (x, 0, 1)
            self.assertIn((t, 1, 3), S)                    # direction (1, 0, 0)
            self.assertIn((4, t, 7), S)                    # direction (0, 1, 0)

    def test_controls(self):
        F8, F4 = verify3.GF(8), verify3.GF(4)
        k8 = sorted(verify3.kss(F8))
        self.assertEqual(len(k8), 176)
        self.assertTrue(verify3.is_kakeya(F8, k8))
        self.assertFalse(verify3.is_kakeya(F8, [p for p in k8 if p != (0, 0, 0)]))
        k4 = sorted(verify3.kss(F4))
        self.assertEqual(len(k4), 28)
        rep4 = verify3.report(F4, k4)
        self.assertTrue(rep4["kakeya"])
        self.assertEqual(rep4["removable_points"], 0)
        d = load_results()
        p4 = [tuple(p) for p in d["runs"]["q4_random"]["best_points"]]
        self.assertEqual(len(set(p4)), 28)
        self.assertTrue(verify3.is_kakeya(F4, p4))
        # the KSS start of ils-v1 stayed at 176 and is the KSS set
        k8r = d["runs"]["q8_kss"]
        self.assertEqual(k8r["best_size"], 176)
        self.assertTrue(verify3.is_kakeya(F8, [tuple(p) for p in k8r["best_points"]]))


if __name__ == "__main__":
    unittest.main()
