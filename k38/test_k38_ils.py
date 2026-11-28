# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k38 run ils-v1: is there a Kakeya set in F_8^3 with fewer than 176 points (the
Kopparty-Saraf-Sudan size)? Iterated local search over unions of one line per direction.

Controls first: the line tables reproduce the KSS sets exactly (q = 4 and 8, checked by the
independent checker), and from a random start the search must stay >= 28 at q = 4
(K(3, 4) = 28, our exhaustive result); whether it reaches 28 is recorded. Then q = 8 from a
random start and from KSS. Every best set is re-checked by kcheck38 and pruned greedily.
Results go to OUT/ils-v1.json, written before any assertion."""
import json
import os
import sys
import time
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import ils38  # noqa: E402
import kcheck38  # noqa: E402

OUT = os.environ.get("K38_OUT") or r"E:\MV2-Pursuit\work\20261128T211520Z-mathematics\gate-out\k38"
LABEL = "ils-v1"
BUDGET = {"q4_random": 20.0, "q8_random": 60.0, "q8_kss": 160.0}
SEEDS = {"q4_random": 4001, "q8_random": 8001, "q8_kss": 8002}


def greedy_prune(points, q):
    # one pass suffices: if S - {r} is not Kakeya, no subset of S - {r} is either
    pts = [tuple(p) for p in points]
    for p in sorted(pts):
        rest = [r for r in pts if r != p]
        if kcheck38.is_kakeya(rest, q):
            pts = rest
    return sorted(list(p) for p in pts)


def check_run(res, q):
    pts = res["best_points"]
    res["n_points"] = len(pts)
    res["kakeya_independent_check"] = kcheck38.is_kakeya(pts, q)
    pruned = greedy_prune(pts, q) if res["kakeya_independent_check"] else pts
    res["pruned_size"] = len(pruned)
    if len(pruned) < len(pts):
        res["pruned_points"] = pruned
        res["pruned_kakeya_independent_check"] = kcheck38.is_kakeya(pruned, q)
    return res


class TestK38ILS(unittest.TestCase):
    def test_ils(self):
        t0 = time.time()
        os.makedirs(OUT, exist_ok=True)
        out = {
            "label": LABEL,
            "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
            "question": "is there a Kakeya set in F_8^3 with fewer than 176 points?",
            "method": "iterated local search over unions of one line per direction (k38/ils38.py); "
                      "independent re-check by k38/kcheck38.py",
            "budgets_s": BUDGET,
            "seeds": SEEDS,
        }
        controls = {}
        for q, want in ((4, 28), (8, 176)):
            s = ils38.Search(q, 1)
            s.load(s.kss_choice())
            pts = set(ils38.point_of(p, q) for p in s.points())
            kss = kcheck38.kss_points(q)
            controls["q%d" % q] = {
                "kss_size_tables": len(pts),
                "kss_size_checker": len(kss),
                "tables_equal_checker": pts == kss,
                "kss_is_kakeya": kcheck38.is_kakeya(sorted(kss), q),
                "expected": want,
                "kss_removable_points": len(kcheck38.minimal_points(sorted(kss), q)) if q == 4 else None,
            }
        # negative control: KSS minus one plane point is not Kakeya
        kss8 = sorted(kcheck38.kss_points(8))
        controls["q8_kss_minus_origin_missing"] = len(
            kcheck38.missing_directions([p for p in kss8 if p != (0, 0, 0)], 8))
        out["controls"] = controls

        runs = {}
        s4 = ils38.Search(4, SEEDS["q4_random"])
        runs["q4_random"] = check_run(s4.ils(s4.random_choice(), BUDGET["q4_random"]), 4)
        s8 = ils38.Search(8, SEEDS["q8_random"])
        runs["q8_random"] = check_run(s8.ils(s8.random_choice(), BUDGET["q8_random"]), 8)
        s8k = ils38.Search(8, SEEDS["q8_kss"])
        runs["q8_kss"] = check_run(s8k.ils(s8k.kss_choice(), BUDGET["q8_kss"]), 8)
        out["runs"] = runs
        best8 = min(min(r["best_size"], r["pruned_size"]) for k, r in runs.items() if k.startswith("q8"))
        out["best_q8"] = best8
        out["below_176"] = best8 < 176
        out["q4_reached_28"] = min(runs["q4_random"]["best_size"], runs["q4_random"]["pruned_size"]) == 28
        out["seconds_total"] = round(time.time() - t0, 1)
        with open(os.path.join(OUT, "ils-v1.json"), "w") as f:
            json.dump(out, f, indent=1)

        for q in (4, 8):
            c = controls["q%d" % q]
            self.assertTrue(c["tables_equal_checker"])
            self.assertEqual(c["kss_size_checker"], c["expected"])
            self.assertTrue(c["kss_is_kakeya"])
        self.assertEqual(controls["q4"]["kss_removable_points"], 0)
        self.assertGreater(controls["q8_kss_minus_origin_missing"], 0)
        for name, r in runs.items():
            q = 4 if name.startswith("q4") else 8
            self.assertTrue(r["kakeya_independent_check"], name)
            self.assertEqual(r["n_points"], r["best_size"], name)
            if "pruned_points" in r:
                self.assertTrue(r["pruned_kakeya_independent_check"], name)
            if q == 4:
                self.assertGreaterEqual(min(r["best_size"], r["pruned_size"]), 28)
        self.assertLessEqual(runs["q8_kss"]["best_size"], 176)


if __name__ == "__main__":
    unittest.main()
