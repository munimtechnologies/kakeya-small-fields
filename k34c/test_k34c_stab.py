# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Fourth independent check of the k34c classification (stabcheck.py, no shared code):

* controls with known answers: four affinely independent points have a stabiliser of order
  4! * 2 = 48; the 8 points with coordinates in {0, 1} have AGL(3, 2) * 2 = 1,344 * 2 = 2,688;
  a moved copy of the Kopparty-Saraf-Sudan set is found again, with the same stabiliser order;
* for every class in classes-q4.json: its canonical set and its first listed member are 28-point
  Kakeya sets; the stabiliser order computed here equals canon.py's, and so does the orbit size;
  an explicit element of AGammaL(3, 4) maps the first member onto the canonical set (checked
  point by point, and checked to be a collineation of all 336 lines);
* no two classes are equivalent (exhaustive maps() search between every pair of canonical sets);
* the Kopparty-Saraf-Sudan set, built here from its definition, lies in exactly one class, the one
  classes-q4.json names;
* a deterministic sample of the listed sets (every 4th in sorted order, 100 s budget) is mapped
  explicitly onto the canonical set of its recorded class.

Writes stabcheck.json (stabilisers, orbit sizes, their sum, explicit maps) to the k34c output
folder. Whether the listing itself is complete is read, not asserted, here."""
import json
import os
import sys
import time
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import stabcheck as sc  # noqa: E402

OUT = os.environ.get("K34C_OUT") or r"E:\MV2-Pursuit\work\20261128T130947Z-mathematics\gate-out\k34c"
SAMPLE_BUDGET = 100.0


def moved(S, A, t, phi):
    out = set()
    for p in S:
        x = tuple(sc.FROB[c] for c in p) if phi else p
        y = tuple(sc.MUL[A[i][0]][x[0]] ^ sc.MUL[A[i][1]][x[1]] ^ sc.MUL[A[i][2]][x[2]] ^ t[i]
                  for i in range(3))
        out.add(y)
    return frozenset(out)


def as_lists(m):
    fr, img, phi = m
    return {"frame": [list(p) for p in fr], "images": [list(p) for p in img], "frobenius": phi}


class TestStab(unittest.TestCase):
    def test_a_controls(self):
        self.assertEqual(sc.GROUP_ORDER, 23224320)
        self.assertEqual(len(sc.DIRS), 21)
        tet = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
        self.assertEqual(len(sc.maps(tet, tet)), 48)
        cube = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
        self.assertEqual(len(sc.maps(cube, cube)), 2688)
        K = sc.kss_q4()
        self.assertEqual(len(K), 28)
        self.assertTrue(sc.is_kakeya(K))
        self.assertFalse(sc.is_kakeya(K - {sorted(K)[0]}) and sc.is_kakeya(K - {sorted(K)[-1]}))
        A = [[2, 1, 3], [0, 3, 1], [0, 0, 1]]
        K2 = moved(K, A, (1, 2, 3), 1)
        self.assertEqual(len(K2), 28)
        self.assertTrue(sc.is_kakeya(K2))
        m = sc.maps(K, K2, first_only=True)
        self.assertTrue(m)
        g = sc.element(*m[0])
        self.assertTrue(sc.is_collineation(g))
        self.assertEqual(frozenset(g[p] for p in K), K2)
        self.assertEqual(len(sc.maps(K2, K2)), len(sc.maps(K, K)))
        # a set that is not Kakeya-equivalent: KSS with one point moved off it
        bad = (K - {sorted(K)[-1]}) | {next(p for p in sc.POINTS if p not in K)}
        self.assertEqual(sc.maps(K, bad, first_only=True) != [], sc.maps(bad, K, first_only=True) != [])

    def test_b_classes(self):
        with open(os.path.join(OUT, "classes-q4.json")) as fh:
            st = json.load(fh)
        classes = st["classes"]
        self.assertTrue(classes)
        canon = {}
        rows = []
        for c in classes:
            C = sc.from_mask(int(c["canon"], 16))
            F = sc.from_mask(int(c["first_member"], 16))
            for S in (C, F):
                self.assertEqual(len(S), 28)
                self.assertTrue(sc.is_kakeya(S))
            stab = len(sc.maps(C, C))
            self.assertEqual(stab, c["stabiliser_order"], c["id"])
            self.assertEqual(sc.GROUP_ORDER % stab, 0)
            self.assertEqual(c["orbit_size"], sc.GROUP_ORDER // stab)
            self.assertEqual(len(sc.maps(F, F)), stab, c["id"])
            m = sc.maps(F, C, first_only=True)
            self.assertTrue(m, c["id"])
            g = sc.element(*m[0])
            self.assertTrue(sc.is_collineation(g))
            self.assertEqual(frozenset(g[p] for p in F), C)
            canon[c["id"]] = C
            rows.append({"id": c["id"], "canon": c["canon"], "first_member": c["first_member"],
                         "stabiliser_order": stab, "orbit_size": sc.GROUP_ORDER // stab,
                         "map_first_member_to_canon": as_lists(m[0])})
        ids = sorted(canon)
        for i in ids:
            for j in ids:
                if i < j:
                    self.assertEqual(sc.maps(canon[i], canon[j], first_only=True), [], (i, j))
        K = sc.kss_q4()
        kss_hits = [i for i in ids if sc.maps(K, canon[i], first_only=True)]
        self.assertEqual(kss_hits, [st["kss_class"]])
        done = st["done"]
        keys = sorted(done)[::4]
        t0 = time.time()
        checked = 0
        for h in keys:
            if time.time() - t0 > SAMPLE_BUDGET:
                break
            S = sc.from_mask(int(h, 16))
            self.assertTrue(sc.maps(S, canon[done[h]], first_only=True), h)
            checked += 1
        self.assertGreaterEqual(checked, min(50, len(keys)))
        try:
            with open(os.path.join(OUT, "enum-q4-T29.json")) as fh:
                en = json.load(fh)
            listing = {"complete": en.get("complete"), "n_sets": en.get("n_sets"),
                       "todo_items": len(en.get("todo", []))}
        except (OSError, ValueError):
            listing = None
        out = {
            "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
            "checker": "k34c/stabcheck.py (independent of classify.py, canon.py, check_examples.py, "
                       "k34b/indep.py)",
            "group": "AGammaL(3, 4), order 23,224,320",
            "classes": rows,
            "n_classes": len(rows),
            "pairwise_inequivalent": True,
            "kss_class": kss_hits[0],
            "sum_of_orbit_sizes": sum(r["orbit_size"] for r in rows),
            "listed_sets_classified": len(done),
            "sample_rule": "every 4th listed set in sorted hex order",
            "sample_size": len(keys),
            "sample_checked_explicit_maps": checked,
            "listing_state_when_run": listing,
        }
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "stabcheck.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    unittest.main()
