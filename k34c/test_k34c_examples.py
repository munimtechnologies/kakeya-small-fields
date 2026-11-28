# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Third, independent check (check_examples.py, no shared code) of one member of each of the five
classes of 28-point Kakeya sets of F_4^3 found so far by the k34c listing (classes-q4.json,
classification session p2-run-1 of 2026-11-28):

* the field tables: 21 directions, 336 lines of 4 points, 84 planes of 16 points, 5 planes
  through each line;
* each set has 28 points, contains a full line in all 21 directions, and loses that property
  when any one point is removed;
* its plane-size and line-size histograms equal the ones canon.py reported;
* class 3 has the plane-size histogram of the Kopparty-Saraf-Sudan set (a full plane);
  classes 0, 1, 2 and 4 contain no full plane, so none of them is equivalent to it;
* at least four different plane-size histograms occur, so there are at least four classes even
  without canon.py (classes 0 and 1 share their histograms and are told apart by canon.py's
  stabiliser orders 2 and 4; the finer invariants computed here are reported, not asserted);
* the class 4 set is the one checked by hand in NONUNIQUE.md: a plane with 13 points whose three
  parallel planes have 5 points each.

Writes examples-check.json to the k34c output folder."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import check_examples as ce  # noqa: E402

OUT = os.environ.get("K34C_OUT") or r"E:\MV2-Pursuit\work\20261128T130947Z-mathematics\gate-out\k34c"

EXAMPLES = [
    (0, "015d925d915f0253"),
    (1, "015d925f915b0253"),
    (2, "02ad94ab645f0253"),
    (3, "0505ffff90090033"),
    (4, "0507fbe7d0090037"),
]

PLANES_0 = {"4": 4, "5": 8, "6": 27, "7": 18, "8": 14, "9": 4, "10": 5, "11": 2, "12": 2}
LINES_0 = {"0": 30, "1": 96, "2": 162, "3": 24, "4": 24}
EXPECTED = {
    0: (PLANES_0, LINES_0),
    1: (PLANES_0, LINES_0),
    2: ({"4": 2, "5": 16, "6": 16, "7": 24, "8": 13, "9": 4, "10": 4, "11": 4, "12": 1},
        {"0": 30, "1": 97, "2": 159, "3": 27, "4": 23}),
    3: ({"4": 3, "6": 36, "7": 32, "10": 12, "16": 1},
        {"0": 18, "1": 120, "2": 162, "4": 36}),
    4: ({"4": 1, "5": 18, "6": 12, "7": 33, "8": 3, "9": 9, "10": 4, "11": 3, "13": 1},
        {"0": 27, "1": 106, "2": 150, "3": 30, "4": 23}),
}

HAND_CHECKED = {
    0: [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1)],
    1: [(0, 0), (0, 3), (3, 0), (3, 2), (3, 3)],
    3: [(0, 0), (0, 1), (0, 2), (2, 0), (2, 2)],
}
HAND_MISSING_IN_SLICE_2 = [(0, 3), (1, 0), (2, 2)]


class TestExamples(unittest.TestCase):
    def test_a_tables(self):
        self.assertEqual(len(ce.POINTS), 64)
        self.assertEqual(len(set(ce.POINTS)), 64)
        self.assertEqual([ce.index(p) for p in ce.POINTS], list(range(64)))
        self.assertEqual(len(ce.DIRECTIONS), 21)
        self.assertEqual(len(ce.ALL_LINES), 336)
        self.assertEqual(len(set(ce.ALL_LINES)), 336)
        for d in ce.DIRECTIONS:
            self.assertEqual(len(ce.LINES_BY_DIRECTION[d]), 16)
            self.assertEqual(len(set().union(*ce.LINES_BY_DIRECTION[d])), 64)
        for L in ce.ALL_LINES:
            self.assertEqual(len(L), 4)
        self.assertEqual(len(ce.PLANES), 84)
        self.assertEqual(len(set(ce.PLANES)), 84)
        for P in ce.PLANES:
            self.assertEqual(len(P), 16)
        for L in ce.ALL_LINES[::7]:
            self.assertEqual(sum(1 for P in ce.PLANES if L <= P), 5)
        # F_4 is a field: every nonzero element has an inverse, multiplication distributes over XOR
        for s in range(1, 4):
            self.assertEqual(sum(1 for t in range(1, 4) if ce.mul(s, t) == 1), 1)
        for s in range(4):
            for t in range(4):
                for u in range(4):
                    self.assertEqual(ce.mul(s, t ^ u), ce.mul(s, t) ^ ce.mul(s, u))
                    self.assertEqual(ce.mul(ce.mul(s, t), u), ce.mul(s, ce.mul(t, u)))

    def test_b_examples(self):
        rows = ce.report(EXAMPLES)
        hists = set()
        for r in rows:
            cid = r["class"]
            self.assertEqual(r["size"], 28, cid)
            self.assertTrue(r["kakeya"], cid)
            self.assertTrue(r["minimal"], cid)
            self.assertEqual(ce.to_hex(ce.from_hex(r["set"])), r["set"])
            self.assertEqual(r["plane_sizes"], EXPECTED[cid][0], cid)
            self.assertEqual(r["line_sizes"], EXPECTED[cid][1], cid)
            self.assertEqual(len(r["witness_lines"]), 21)
            full_plane = "16" in r["plane_sizes"]
            self.assertEqual(full_plane, cid == 3, cid)
            hists.add(json.dumps(r["plane_sizes"], sort_keys=True))
        self.assertGreaterEqual(len(hists), 4)
        r4 = rows[4]
        self.assertIn("5,5,5,13", r4["parallel_profiles"])
        self.assertIn("4,4,4,16", rows[3]["parallel_profiles"])
        S = ce.from_hex(EXAMPLES[4][1])
        for z, pts in HAND_CHECKED.items():
            self.assertEqual(sorted((x, y) for (x, y, zz) in S if zz == z), sorted(pts))
        self.assertEqual(sorted((x, y) for x in range(4) for y in range(4) if (x, y, 2) not in S),
                         HAND_MISSING_IN_SLICE_2)
        e0, e1 = rows[0]["extra"], rows[1]["extra"]
        differ = sorted(k for k in e0 if e0[k] != e1[k])
        out = {
            "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
            "checker": "k34c/check_examples.py (independent of classify.py, canon.py, indep.py)",
            "encoding": "points (x, y, z) over F_4 coded 0, 1, a = 2, a + 1 = 3 with a^2 = a + 1; "
                        "hex mask bit 16 z + 4 x + y",
            "distinct_plane_size_histograms": len(hists),
            "classes_0_and_1_differ_in": differ,
            "examples": rows,
        }
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "examples-check.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    unittest.main()
