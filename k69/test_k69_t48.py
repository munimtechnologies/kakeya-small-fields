# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k69: check the full runs of both routes to "no Kakeya set in F_5^3 has 48 points".

kakeya-r1-48.tar.gz (route 1, k67/kak67.py on k52/k58/k60/k64) and kakeya-r2-48.tar.gz (route 2,
k67/route2_48.py = k65/route48.py at KMAX 3, built only on k50/exact50.py) are the complete
output folders of two sealed CPU jobs on MV2's own machine (2026-12-07, jobs kakeya-t48-r1-v1 and
kakeya-t48-r2-v1; their short check files are kakeya-r1-48-check.json and kakeya-r2-48-check.json).
This test reads every unit file in both archives and checks:

  * each route has all 495 units (22 cells x their AGL(2,5) first-slice orbits), each finished
    ("status": "done") at T = 48 with threshold 485;
  * every control of each route passed (controls.json "ok": true), the cell list in the controls
    equals the hand list, and the 3-point finishing step was exercised by the controls;
  * no unit has a hit, an allowed hit, a failed literal check or an out-of-range union; route 2
    has no survivor without a union and no horizontal-test mismatch;
  * for every cell, the number of admissible second slices and the number of canonical second
    slices (invariants of the cell) are the same in both routes;
  * each summary states the result and covers 495 of 495 units with no hit;
  * the module hashes in each summary are the hashes of the published code (k67 files are read
    from this repository next to this folder);
  * the sha256 of each archive equals the one recorded by the job.

Writes gate-out/k69/t48-check.json in run 20261207T082149Z's folder BEFORE asserting."""
import hashlib
import json
import os
import tarfile
import traceback
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261207T082149Z-mathematics", "gate-out", "k69")
HAND48 = [(3, 9), (3, 10), (3, 11), (4, 7), (4, 8), (4, 9), (4, 10), (4, 11), (5, 5), (5, 6),
          (5, 7), (5, 8), (5, 9), (5, 10), (6, 6), (6, 7), (6, 8), (6, 9), (7, 7), (7, 8),
          (7, 9), (8, 8)]
ORBITS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58, 8: 116}
HASH1 = {"indep52_sha256": "47cb3efb5339d2930719979013793774ff152e0771ec3ceaa5397da6fe63d587",
         "kak58_sha256": "c7aa6c6d1adfc7cd7c490f9e355165183971fbcd79935b0faed7dd935012353d",
         "kak60_sha256": "0fd96d97174bad753ab1cf0b49a15b9f95d273595875d8feb8361cb80107e267",
         "kak64_sha256": "280e7b350aed1e067474d59bc87068515219c4ff8c7dd370f81c763fdbe8318f"}
HASH2 = {"exact50_sha256": "bbc661cea076fbdd3f26ed0410bfd26e20e03c497c72c6fb5a1f7620510fbeff",
         "route48_sha256": "59e9291af0541dd0c3eef49f4bfe8f3224e3c5fcfde56de9a9a94939844261f4"}
LOCAL = {"kak67_sha256": os.path.join(ROOT, "k67", "kak67.py"),
         "route2_48_sha256": os.path.join(ROOT, "k67", "route2_48.py")}
BAD1 = ("hits_total", "hits_allowed", "hits_literal_fail", "out_of_range", "literal_mismatch",
        "literal_not_almost", "plus_one_mismatch", "plus_two_mismatch", "plus_three_mismatch")
BAD2 = ("hits_total", "hits_allowed", "hits_literal_fail", "out_of_range",
        "survivor_without_union", "literal_not_almost", "horizontal_mismatch")
ROUTES = (("route1", "kakeya-r1-48", BAD1), ("route2", "kakeya-r2-48", BAD2))
STATEMENT = "no Kakeya set in F_5^3 with 48 points in any of the 22 cells"


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read_route(top, bad):
    path = os.path.join(HERE, top + ".tar.gz")
    res = {"tarball_sha256": sha256_file(path), "units": 0, "missing": [], "not_done": [],
           "wrong_T": [], "bad": [], "canonical": {}, "b_sets": {}, "k_counts": {},
           "by_total": {}}
    with tarfile.open(path, "r:gz") as tf:
        names = set(tf.getnames())
        res["tops"] = sorted({n.split("/")[0] for n in names})
        for a, b in HAND48:
            can = bs = 0
            for i in range(ORBITS[a]):
                nm = "%s/units/%d-%d-%d.json" % (top, a, b, i)
                if nm not in names:
                    res["missing"].append(nm)
                    continue
                u = json.load(tf.extractfile(nm))
                res["units"] += 1
                if u.get("status") != "done":
                    res["not_done"].append(nm)
                if u.get("T") != 48 or u.get("thr") != 485:
                    res["wrong_T"].append(nm)
                if (u.get("a"), u.get("b"), u.get("rep_index")) != (a, b, i):
                    res["bad"].append(nm + " key")
                for k in bad:
                    if u.get(k, 0) != 0:
                        res["bad"].append("%s %s=%s" % (nm, k, u.get(k)))
                can += u.get("canonical", 0)
                bs += u.get("b_sets", 0)
                for k in ("k0", "k1", "k2", "k3"):
                    res["k_counts"][k] = res["k_counts"].get(k, 0) + u.get(k, 0)
                for kk, v in (u.get("by_total") or {}).items():
                    res["by_total"][kk] = res["by_total"].get(kk, 0) + v
            res["canonical"]["%d,%d" % (a, b)] = can
            res["b_sets"]["%d,%d" % (a, b)] = bs
        for f in ("summary.json", "controls.json"):
            nm = "%s/%s" % (top, f)
            res[f] = json.load(tf.extractfile(nm)) if nm in names else None
    with open(os.path.join(HERE, top + "-check.json")) as fh:
        res["job_check"] = json.load(fh)
    return res


class TestK69T48(unittest.TestCase):
    def test_both_routes(self):
        note = {"label": "k69-t48-v1", "errors": {}}
        got = {}
        for lab, top, bad in ROUTES:
            try:
                got[lab] = read_route(top, bad)
            except Exception:
                note["errors"][lab] = traceback.format_exc()[-2000:]
        local = {}
        for k, p in LOCAL.items():
            try:
                local[k] = sha256_file(p)
            except Exception:
                local[k] = None
        note["local_hashes"] = local
        for lab, r in got.items():
            s, c, jc = r.pop("summary.json"), r.pop("controls.json"), r.pop("job_check")
            s = s or {}
            c = c or {}
            r["controls_ok"] = bool(c.get("ok"))
            r["controls_cells"] = c.get("cells_q5_T48")
            r["controls_k3"] = c.get("plus_three_checked_all", c.get("k3_all"))
            r["statement"] = s.get("statement")
            r["summary_T"] = s.get("T")
            r["summary_totals"] = s.get("totals")
            r["hashes"] = {k: v for k, v in s.items() if k.endswith("_sha256")}
            r["job_tarball_sha256"] = jc.get("tarball_sha256")
            for k in ("missing", "not_done", "wrong_T", "bad"):
                r[k + "_count"] = len(r[k])
                r[k] = r[k][:20]
            note[lab] = r
        if len(got) == 2:
            r1, r2 = got["route1"], got["route2"]
            note["canonical_equal_all_cells"] = r1["canonical"] == r2["canonical"]
            note["b_sets_equal_all_cells"] = r1["b_sets"] == r2["b_sets"]
            note["canonical_total"] = [sum(r1["canonical"].values()),
                                       sum(r2["canonical"].values())]
            note["b_sets_total"] = [sum(r1["b_sets"].values()), sum(r2["b_sets"].values())]
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "t48-check.json"), "w") as fh:
                json.dump(note, fh, indent=1)
        except Exception:
            pass
        self.assertEqual(note["errors"], {})
        hand = [list(x) for x in HAND48]
        for lab, top, _ in ROUTES:
            r = got[lab]
            self.assertEqual(r["tops"], [top])
            self.assertEqual(r["units"], 495)
            self.assertEqual(r["missing_count"], 0)
            self.assertEqual(r["not_done_count"], 0)
            self.assertEqual(r["wrong_T_count"], 0)
            self.assertEqual(r["bad_count"], 0)
            self.assertTrue(r["controls_ok"])
            self.assertEqual(r["controls_cells"], hand)
            self.assertTrue((r["controls_k3"] or 0) > 0)
            self.assertTrue((r["statement"] or "").startswith(STATEMENT))
            self.assertEqual(r["summary_T"], 48)
            tot = r["summary_totals"] or {}
            self.assertEqual(tot.get("units_done"), 495)
            self.assertEqual(tot.get("units_total"), 495)
            self.assertEqual(tot.get("cells_complete"), 22)
            self.assertEqual(tot.get("hits_total"), 0)
            self.assertEqual(tot.get("hits_allowed"), 0)
            self.assertEqual(tot.get("out_of_range"), 0)
            self.assertEqual(r["tarball_sha256"], r["job_tarball_sha256"])
        r1, r2 = got["route1"], got["route2"]
        for k, v in HASH1.items():
            self.assertEqual(r1["hashes"].get(k), v)
        self.assertEqual(r1["hashes"].get("kak67_sha256"), local["kak67_sha256"])
        for k, v in HASH2.items():
            self.assertEqual(r2["hashes"].get(k), v)
        self.assertEqual(r2["hashes"].get("route2_48_sha256"), local["route2_48_sha256"])
        self.assertTrue(note["canonical_equal_all_cells"])
        self.assertTrue(note["b_sets_equal_all_cells"])


if __name__ == "__main__":
    unittest.main()
