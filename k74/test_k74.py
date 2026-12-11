# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not checked by a human mathematician.
"""k74: (1) route 3 (k72/kak72, pruned) has now searched EVERY cell of the 50-point question
(two sealed jobs, 232 + 417 = 649 units): no hit.  One route only, so no claim yet; the claim
K(5,3) >= 51 needs route 4 on the other 23 cells as well.  (2) Route 4 agrees with route 3 on the
two cells both have finished.  (3) The first 19 units of the 52-point question (cell (9,9),
route 4): progress and cost, no claim.  Reads every archive unit by unit."""
import hashlib
import json
import os
import tarfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))

# AGL(2,5) orbits of a-subsets containing 0 (one unit per orbit and cell)
ORBITS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116, 9: 207}

# canonical second slices per cell.  Shared cells: k69/RESULT49.md (routes 1 and 2 at T = 48;
# these counts do not depend on T).  New at T = 50: (5,11), (6,10), (8,9).
CANON50 = {"3,9": 0, "3,10": 132, "3,11": 1373, "4,7": 1, "4,8": 36, "4,9": 1203,
           "4,10": 15817, "4,11": 74538, "5,5": 135, "5,6": 1275, "5,7": 6772, "5,8": 28361,
           "5,9": 108891, "5,10": 335275, "5,11": 755469, "6,6": 1976, "6,7": 21430,
           "6,8": 151524, "6,9": 625570, "6,10": 1655790, "7,7": 156601, "7,8": 809536,
           "7,9": 2506240, "8,8": 2742430, "8,9": 6954351}


def load(name):
    with open(os.path.join(HERE, name)) as fh:
        return json.load(fh)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def units(tar_name):
    """Yield (member name, unit record) for every finished unit file in an archive."""
    with tarfile.open(os.path.join(HERE, tar_name)) as tf:
        for m in tf.getmembers():
            if m.isfile() and "/units/" in m.name and m.name.endswith(".json"):
                yield m.name, json.load(tf.extractfile(m))


class Route3At50AllCells(unittest.TestCase):
    def group(self, name, n_units):
        c = load(name + "-check.json")
        self.assertEqual(c["route"], 3)
        self.assertEqual(c["T"], 50)
        self.assertTrue(c["controls_ok"])
        self.assertTrue(c["units_pruned_all"])
        self.assertEqual(c["statement"], "not established by this run")
        self.assertEqual(c["unit_files"], n_units)
        self.assertEqual(c["partial_files"], 0)
        t = c["totals"]
        self.assertEqual(t["hits_total"], 0)
        self.assertEqual(t["hits_allowed"], 0)
        self.assertEqual(t["units_done"], n_units)
        self.assertEqual(t["units_total"], 649)
        self.assertEqual(sha(os.path.join(HERE, name + ".tar.gz")), c["tarball_sha256"])
        return c

    def test_all_25_cells_once_and_empty(self):
        a = self.group("kakeya-r3-50pA", 232)
        b = self.group("kakeya-r3-50pB", 417)
        complete = {}
        for c in (a, b):
            for cell, v in c["cells"].items():
                if v["complete"]:
                    self.assertNotIn(cell, complete, "cell finished twice: " + cell)
                    complete[cell] = v
        self.assertEqual(set(complete), set(CANON50))
        for cell, v in complete.items():
            aa = int(cell.split(",")[0])
            self.assertEqual(v["reps_done"], ORBITS[aa], cell)
            self.assertEqual(v["hits_total"], 0, cell)
            self.assertEqual(v["canonical"], CANON50[cell], cell)
        # unit by unit, from the archives
        seen, canon = set(), {}
        for tar in ("kakeya-r3-50pA.tar.gz", "kakeya-r3-50pB.tar.gz"):
            for mname, u in units(tar):
                self.assertEqual(u["status"], "done", mname)
                self.assertEqual(u["T"], 50, mname)
                self.assertEqual(u["thr"], 525, mname)
                self.assertIs(u["pruned"], True, mname)
                for key in ("hits_total", "hits_allowed", "hits_literal_fail", "out_of_range"):
                    self.assertEqual(u[key], 0, mname + " " + key)
                key = os.path.basename(mname)
                self.assertNotIn(key, seen, mname)
                seen.add(key)
                cell = "%d,%d" % (u["a"], u["b"])
                canon[cell] = canon.get(cell, 0) + u["canonical"]
        self.assertEqual(len(seen), 649)
        self.assertEqual(sum(ORBITS[int(k.split(",")[0])] for k in CANON50), 649)
        self.assertEqual(canon, CANON50)


class Route4AgreesWhereFinished(unittest.TestCase):
    def test_route4_group_a_matches_route3(self):
        c = load("kakeya-r4-50pA-check.json")
        self.assertEqual(c["route"], 4)
        self.assertEqual(c["T"], 50)
        self.assertTrue(c["controls_ok"])
        self.assertEqual(c["totals"]["hits_total"], 0)
        for cell in ("8,8", "8,9"):
            self.assertTrue(c["cells"][cell]["complete"], cell)
            self.assertEqual(c["cells"][cell]["canonical"], CANON50[cell], cell)


class First52PointUnits(unittest.TestCase):
    """Job kakeya-t52-r4h-v1 (Blade, 11 h, 4 workers, 2026-12-10/11): route 4 at T = 52 reached
    19 of the 207 units of cell (9,9) before its time limit.  Progress and cost only."""

    def test_progress_no_hit(self):
        c = load("kakeya-r4-52hA-check.json")
        self.assertEqual(c["route"], 4)
        self.assertEqual(c["T"], 52)
        self.assertTrue(c["controls_ok"])
        self.assertTrue(c["units_pruned_all"])
        self.assertEqual(c["statement"], "not established by this run")
        self.assertEqual(c["unit_files"], 19)
        self.assertEqual(c["partial_files"], 4)
        self.assertEqual(c["totals"]["hits_total"], 0)
        self.assertEqual(c["totals"]["hits_allowed"], 0)
        self.assertEqual(c["totals"]["units_done"], 19)
        self.assertEqual(c["totals"]["units_total"], 948)
        self.assertEqual(sha(os.path.join(HERE, "kakeya-r4-52hA.tar.gz")), c["tarball_sha256"])
        idx, secs = set(), []
        for mname, u in units("kakeya-r4-52hA.tar.gz"):
            self.assertEqual(u["status"], "done", mname)
            self.assertEqual((u["a"], u["b"]), (9, 9), mname)
            self.assertEqual(u["T"], 52, mname)
            self.assertEqual(u["thr"], 566, mname)
            self.assertEqual(u["hits_total"], 0, mname)
            self.assertEqual(u["hits_allowed"], 0, mname)
            idx.add(int(os.path.basename(mname)[:-5].split("-")[2]))
            secs.append(u["seconds"])
        self.assertEqual(idx, {1, 2} | set(range(4, 21)))
        # cost: about 1.6 CPU-hours per (9,9) unit on the Blade (README section 3)
        self.assertTrue(5000 < sum(secs) / len(secs) < 7000, sum(secs) / len(secs))


class CpSatIsNotAProof(unittest.TestCase):
    def test_cpsat_controls_and_no_claims(self):
        c = load("cpsat-controls.json")
        self.assertTrue(all(v["ok"] for v in c["global"].values()))
        for name in ("cpsat-t48.json", "cpsat-t50.json", "cpsat-t52.json"):
            self.assertEqual(load(name)["statement"], "sample only; no claim", name)
        self.assertEqual(load("cpsat-t48.json")["counts"], {"INFEASIBLE": 122, "UNKNOWN": 88})


if __name__ == "__main__":
    unittest.main()
