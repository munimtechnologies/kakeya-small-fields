# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""merge64 on the stored gate report results/kb-v1.json (fast, about a second).

Checks: 31 units, 2 complete cells ((3,11) and (5,10)), no hit, controls ok, one set of code
hashes, statement "not established"; merging the same report twice adds 31 duplicates and no
mismatch; a report with controls_ok false makes the merged controls false.  Also records
whether the kak64.py under test has the same hash as the one kb-v1 ran (no assertion: a
later edit of kak64.py would change it on purpose).  Writes gate-out/k64/merge-check.json in
run 20261204T191130Z's folder."""
import json
import os
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261204T191130Z-mathematics", "gate-out", "k64")
KB = os.path.join(_HERE, "results", "kb-v1.json")

import kak64 as G  # noqa: E402
import merge64 as M  # noqa: E402


class TestMerge(unittest.TestCase):
    def test_merge_kb(self):
        with open(KB) as fh:
            kb = json.load(fh)
        note = {"kb_hashes": {k: kb.get(k) for k in M.HASH_KEYS}, "now_hashes": G.module_hashes()}
        note["same_kak64"] = note["kb_hashes"]["kak64_sha256"] == note["now_hashes"]["kak64_sha256"]
        with tempfile.TemporaryDirectory(prefix="mv2-k64-merge-") as d:
            s = M.merge([KB], os.path.join(d, "one"))
            note["one"] = {"totals": s["totals"], "statement": s["statement"],
                           "controls_ok": s["controls_ok"], "merge": s["merge"]}
            s2 = M.merge([KB, KB], os.path.join(d, "two"))
            note["two"] = {"totals": s2["totals"], "merge": s2["merge"]}
            bad = dict(kb)
            bad["controls_ok"] = False
            bad_path = os.path.join(d, "bad.json")
            with open(bad_path, "w") as fh:
                json.dump(bad, fh)
            s3 = M.merge([bad_path], os.path.join(d, "three"))
            note["three"] = {"controls_ok": s3["controls_ok"], "statement": s3["statement"]}
            n_files = len(os.listdir(os.path.join(d, "one", "units")))
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "merge-check.json"), "w") as fh:
                json.dump(note, fh, indent=1)
        except Exception:
            pass
        self.assertEqual(n_files, 31)
        self.assertEqual(s["totals"]["units_done"], 31)
        self.assertEqual(s["totals"]["units_total"], 432)
        self.assertEqual(s["totals"]["cells_complete"], 2)
        self.assertEqual(s["totals"]["hits_total"], 0)
        self.assertEqual(s["totals"]["hits_allowed"], 0)
        self.assertTrue(s["controls_ok"])
        self.assertTrue(s["merge"]["same_code"])
        self.assertEqual(s["merge"]["duplicates"], 0)
        self.assertTrue(s["statement"].startswith("not established"))
        self.assertEqual(s["units_missing"], 401)
        self.assertEqual(s2["totals"]["units_done"], 31)
        self.assertEqual(s2["merge"]["duplicates"], 31)
        self.assertEqual(s2["merge"]["duplicate_mismatch"], 0)
        self.assertFalse(s3["controls_ok"])
        self.assertTrue(s3["statement"].startswith("not established"))


if __name__ == "__main__":
    unittest.main()
