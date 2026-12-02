# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Stored-result check of the k52 batch reports h3-v1 and h4-v1 (run 20261202T140843Z).

h3 (own orbits 14-45 of cell (8,9)) and h4 (46-57 and 71-90) passed their gate tests on
2026-12-02, which wrote these reports.  This check (stdlib only) re-reads the committed
copies: label and plan as filed, no errors, controls passed, AGL(2,5) of order 12000,
116 orbits of 8-sets, every finished unit inside the plan and in cell (8,9), no unit both
finished and partial, and every finished unit present in the stored orbit-by-orbit
comparison with exactly the main program's counts.  It records (does not assert) how many
units finished and how many sets were found.  Writes OUT/h34-stored-check.json first."""
import json
import os
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("K52_OUT") or \
    r"E:\MV2-Pursuit\work\20261202T140843Z-mathematics\gate-out\k52"
PLANS = {
    "h3-v1": [[8, 9, list(range(14, 46))]],
    "h4-v1": [[8, 9, list(range(46, 58)) + list(range(71, 91))]],
}


def _load(label):
    with open(os.path.join(_HERE, "results", label + ".json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


class TestK52H34Stored(unittest.TestCase):
    def test_h3_h4_reports(self):
        reps = {label: _load(label) for label in PLANS}
        info = {}
        for label, rep in reps.items():
            fin = [u for u in rep["units"] if u.get("status", "done") == "done"]
            info[label] = {
                "finished": sorted(u["rep_index"] for u in fin),
                "partial": sorted(u["rep_index"] for u in rep.get("partial", [])),
                "not_run": sorted(t[2] for t in rep.get("not_run", [])),
                "found": sum(len(u.get("found") or []) for u in fin),
                "sum_b_sets": sum(u["b_sets"] for u in fin),
                "sum_canonical": sum(u["canonical"] for u in fin),
                "total_seconds": rep.get("total_seconds"),
            }
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "h34-stored-check.json"), "w") as fh:
            json.dump(info, fh, indent=1)

        for label, rep in reps.items():
            plan = PLANS[label][0][2]
            self.assertEqual(rep["label"], label)
            self.assertEqual(rep["plan"], PLANS[label])
            self.assertEqual(rep["errors"], {}, label)
            self.assertEqual(rep["unit_errors"], [], label)
            self.assertTrue(rep["controls_ok"], label)
            self.assertEqual(rep["group_order"], 12000, label)
            self.assertEqual(rep["orbit_reps"], {"8": 116}, label)
            fin = rep["units"]
            idx = [u["rep_index"] for u in fin]
            self.assertEqual(len(idx), len(set(idx)), label)
            part = {u["rep_index"] for u in rep.get("partial", [])}
            self.assertEqual(part & set(idx), set(), label)
            for u in fin:
                self.assertEqual(u["status"], "done", label)
                self.assertEqual((u["a"], u["b"]), (8, 9), label)
                self.assertIn(u["rep_index"], plan, label)
                for f in u["found"]:
                    self.assertTrue(f["literal_ok"], label)
            for i in part | {t[2] for t in rep.get("not_run", [])}:
                self.assertIn(i, plan, label)
            e = rep["vs_main"]["8,9"] if fin else None
            if e is not None:
                self.assertEqual(e["main_orbits_loaded"], 116, label)
                self.assertEqual(e["main_duplicates_disagree"], 0, label)
                self.assertEqual(e["mismatches"], [], label)
                self.assertEqual(e["unmatched"], [], label)
                rows = {r["rep_index"]: r for r in e["rows"]}
                self.assertEqual(sorted(rows), sorted(idx), label)
                for u in fin:
                    r = rows[u["rep_index"]]
                    self.assertEqual(r["orbit_key"], u["orbit_key"], label)
                    self.assertEqual(r["indep"], [u["b_sets"], u["canonical"]], label)
                    self.assertEqual(r["main"], [[u["b_sets"], u["canonical"]]], label)


if __name__ == "__main__":
    unittest.main()
