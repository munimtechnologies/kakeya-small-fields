# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name.
"""k73: the two pruned searches (route 3 = k71/k72 kak72, route 4 = k72 route4) at T = 48 against
the published unpruned result k69.  Reads both archives unit by unit.  Also checks the first
finished cell group of the 50-point question (route 4, cells (8,8) and (8,9)): progress, no claim."""
import hashlib
import json
import os
import tarfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))

# canonical second slices per cell, from k69/RESULT49.md (routes 1 and 2, unpruned)
K69 = {"3,9": 0, "3,10": 132, "3,11": 1373, "4,7": 1, "4,8": 36, "4,9": 1203, "4,10": 15817,
       "4,11": 74538, "5,5": 135, "5,6": 1275, "5,7": 6772, "5,8": 28361, "5,9": 108891,
       "5,10": 335275, "6,6": 1976, "6,7": 21430, "6,8": 151524, "6,9": 625570, "7,7": 156601,
       "7,8": 809536, "7,9": 2506240, "8,8": 2742430}


def load(name):
    with open(os.path.join(HERE, name)) as fh:
        return json.load(fh)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


class PrunedRoutesAt48(unittest.TestCase):
    def route(self, name, route4):
        c = load(name + "-check.json")
        self.assertEqual(c["T"], 48)
        self.assertEqual(c["rc"], 0)
        self.assertTrue(c["controls_ok"])
        self.assertEqual(c["unit_files"], 495)
        self.assertEqual(c["partial_files"], 0)
        self.assertEqual(c["totals"]["hits_total"], 0)
        self.assertEqual(c["totals"]["cells_complete"], 22)
        self.assertEqual({k: v["canonical"] for k, v in c["cells"].items()}, K69)
        tar = os.path.join(HERE, name + ".tar.gz")
        self.assertEqual(sha(tar), c["tarball_sha256"])
        n, canon = 0, {}
        with tarfile.open(tar) as tf:
            for m in tf.getmembers():
                if not (m.isfile() and "/units/" in m.name and m.name.endswith(".json")):
                    continue
                u = json.load(tf.extractfile(m))
                n += 1
                self.assertEqual(u["status"], "done", m.name)
                self.assertEqual(u["T"], 48, m.name)
                self.assertEqual(u["thr"], 485, m.name)
                for key in ("hits_total", "hits_allowed", "hits_literal_fail", "out_of_range"):
                    self.assertEqual(u[key], 0, m.name + " " + key)
                if route4:
                    self.assertIs(u["pruned"], True, m.name)
                    self.assertEqual(u["survivor_without_union"], 0, m.name)
                cell = "%d,%d" % (u["a"], u["b"])
                canon[cell] = canon.get(cell, 0) + u["canonical"]
        self.assertEqual(n, 495)
        self.assertEqual(canon, K69)
        return c

    def test_both_pruned_routes_reproduce_k69(self):
        r3 = self.route("kakeya-r3-48p", False)
        r4 = self.route("kakeya-r4-48p", True)
        self.assertIs(r3["pruned"], True)
        self.assertTrue(r3["kak71_sha256"])
        self.assertTrue(all(r4["controls_pruned"].values()))
        self.assertEqual(len(r4["controls_pruned"]), 12)
        # the unions that survive the prune: the same six in both programs, all with 48 points
        b3 = {k: v["by_total"] for k, v in r3["cells"].items() if v["by_total"]}
        b4 = {k: v["by_total"] for k, v in r4["cells"].items() if v["by_total"]}
        self.assertEqual(b3, b4)
        self.assertEqual(b3, {"6,7": {"48": 2}, "6,9": {"48": 4}})
        self.assertEqual(r3["totals"]["leaves"], 6)
        self.assertEqual(r4["totals"]["unions"], 6)

    def test_cost_samples_are_not_claims(self):
        for name in ("kakeya-r3-52hvy", "kakeya-r1-52hvy", "kakeya-r4-50hvy"):
            c = load(name + "-check.json")
            self.assertIn("cost sample only", c["statement"])
            self.assertTrue(c["controls_ok"])
            self.assertEqual(c["totals"]["hits_total"], 0)


class Route4At50GroupA(unittest.TestCase):
    """Cells (8,8) and (8,9) of the 50-point question, route 4, job kakeya-t50-r4a-v1
    (2026-12-10, Blade).  A cell group, not the whole question: no claim on its own."""

    def test_group_a_complete_and_empty(self):
        c = load("kakeya-r4-50pA-check.json")
        self.assertEqual(c["T"], 50)
        self.assertEqual(c["route"], 4)
        self.assertTrue(c["controls_ok"])
        self.assertTrue(c["units_pruned_all"])
        self.assertEqual(c["statement"], "not established by this run")
        self.assertEqual(c["unit_files"], 232)
        self.assertEqual(c["partial_files"], 0)
        t = c["totals"]
        self.assertEqual(t["hits_total"], 0)
        self.assertEqual(t["hits_allowed"], 0)
        self.assertEqual(t["units_done"], 232)
        self.assertEqual(t["units_total"], 649)
        for cell in ("8,8", "8,9"):
            self.assertTrue(c["cells"][cell]["complete"], cell)
            self.assertEqual(c["cells"][cell]["reps_done"], 116, cell)
            self.assertEqual(c["cells"][cell]["hits_total"], 0, cell)
        # canonical second slices do not depend on T: (8,8) equals k69's count at T = 48
        self.assertEqual(c["cells"]["8,8"]["canonical"], K69["8,8"])
        self.assertEqual(sha(os.path.join(HERE, "kakeya-r4-50pA.tar.gz")), c["tarball_sha256"])


if __name__ == "__main__":
    unittest.main()
