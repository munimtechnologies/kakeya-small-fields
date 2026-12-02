# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored-result check for cell (8,9) after k52 batches h1-h6 (run 20261202T140843Z).

Checks the committed reports k52/results/h3-v1.json ... h6-v1.json (h1/h2 are already in
the repo and are located with locate55, as is the unchanged program and the main program's
(8,9) units k51 g6-g13), recomputes the cell summary orbit by orbit with batch54.compare_main,
and requires that it equals the committed k52/results/status89-v1.json and that
k52/STATUS89.md is exactly its rendering.  It also requires zero mismatches, zero unmatched
orbits and no disagreeing duplicates, and, when all 116 orbits are finished, equal cell
totals and 116 distinct orbit keys.  Writes OUT/status89-check.json first."""
import json
import os
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import locate55 as L  # noqa: E402

OUT = os.environ.get("K52_OUT") or L.GATE_OUT
LABELS = ("h1-v1", "h2-v1", "h3-v1", "h4-v1", "h5-v1", "h6-v1")


def _load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


class TestK52Status89(unittest.TestCase):
    def test_status89(self):
        with tempfile.TemporaryDirectory(prefix="mv2-k52-status89-",
                                         ignore_cleanup_errors=True) as tmp:
            setup = L.build_tree(tmp, LABELS)
            committed = _load(os.path.join(_HERE, "results", "status89-v1.json"))
            with open(os.path.join(_HERE, "STATUS89.md"), "r", encoding="utf-8",
                      newline="") as fh:
                md = fh.read()
            check = {"missing": setup["missing"], "required_ok": L.required_ok(setup),
                     "reports_found": sorted(setup["reports"], key=L._order),
                     "files": setup["files"]}
            recomputed = None
            if check["required_ok"]:
                sys.path.insert(0, os.path.join(tmp, "k52"))
                import batch54 as B  # the located, unchanged copy
                recomputed = L.summarize(setup["reports"],
                                         lambda r: B.compare_main(r, root=tmp))
            check["recomputed"] = recomputed
            check["equal_to_committed"] = recomputed == committed
            check["markdown_equal"] = md == L.render(committed)
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "status89-check.json"), "w") as fh:
                json.dump(check, fh, indent=1)

        self.assertTrue(check["required_ok"], setup["missing"])
        self.assertEqual(check["reports_found"], list(LABELS))
        for label in LABELS[2:]:
            rep = setup["reports"][label]
            self.assertEqual(rep["errors"], {}, label)
            self.assertEqual(rep["unit_errors"], [], label)
            self.assertTrue(rep["controls_ok"], label)
            self.assertEqual(rep["group_order"], 12000, label)
            self.assertIn(rep["indep52_sha256"], setup["indep52_sha256_recorded"], label)
        self.assertEqual(len(setup["indep52_sha256_recorded"]), 1)
        self.assertEqual(recomputed, committed)
        self.assertTrue(check["markdown_equal"])
        s = committed
        self.assertEqual(s["mismatches"], 0)
        self.assertEqual(s["unmatched"], 0)
        self.assertEqual(s["row_checks_failed"], 0)
        self.assertEqual(s["duplicate_disagreements"], [])
        self.assertEqual(s["main_orbits_loaded"], 116)
        self.assertEqual(s["orbits_done"] + len(s["remaining"]), 116)
        self.assertEqual(s["distinct_orbit_keys"], s["orbits_done"])
        if s["complete"]:
            self.assertTrue(s["totals_equal"])
            self.assertEqual(s["distinct_orbit_keys"], 116)


if __name__ == "__main__":
    unittest.main()
