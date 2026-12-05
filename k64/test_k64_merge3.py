# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""merge64 on the four stored batch reports kb-v1, kc-v1, kd-v1 and ke-v1 (a few seconds).

Expected, read off the reports by hand on 2026-12-05: kb-v1 31 units, kc-v1 229, kd-v1 71
((7,8) 1-57 and (8,8) 0-13), ke-v1 24 ((8,8) 14-37; 38-43 partial, the rest not run).  So: 355
units, no duplicates, 19 of 20 cells complete, every control passed, one set of code hashes, no
hit, statement "not established", and exactly the 77 units (8,8) 38-115 except 89 missing.

If this pass's batch kg-v1 has already written its report into the run folder, a second merge
including it is written to gate-out/k64/merge-all.json (no assertion on it).  Writes
gate-out/k64/merge3-check.json in run 20261205T102842Z's folder."""
import json
import os
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
OUT = os.path.join(r"E:\MV2-Pursuit\work", "20261205T102842Z-mathematics", "gate-out", "k64")
RES = os.path.join(_HERE, "results")
REPORTS = [os.path.join(RES, n) for n in ("kb-v1.json", "kc-v1.json", "kd-v1.json", "ke-v1.json")]

import kak64 as G  # noqa: E402
import merge64 as M  # noqa: E402

LEFT88 = [i for i in range(38, 116) if i != 89]


def _missing(units_dir):
    have = set(os.listdir(units_dir))
    return [[a, b, i] for a, b in G.CELLS47 for i in range(G.ORBITS[a])
            if "%d-%d-%d.json" % (a, b, i) not in have]


class TestMerge3(unittest.TestCase):
    def test_merge_kb_to_ke(self):
        note = {}
        with tempfile.TemporaryDirectory(prefix="mv2-k64-merge3-") as d:
            out1 = os.path.join(d, "m")
            s = M.merge(REPORTS, out1)
            missing = _missing(os.path.join(out1, "units"))
            note["kb_to_ke"] = {"totals": s["totals"], "statement": s["statement"],
                                "controls_ok": s["controls_ok"], "merge": s["merge"],
                                "units_missing": s["units_missing"], "missing": missing,
                                "cells_incomplete": [k for k, c in s["cells"].items()
                                                     if not c["complete"]]}
            extra = [os.path.join(OUT, n) for n in ("kg-v1.json",)
                     if os.path.exists(os.path.join(OUT, n))]
            if extra:
                try:
                    s2 = M.merge(REPORTS + extra, os.path.join(d, "all"))
                    note["all"] = {"reports": [os.path.basename(p) for p in REPORTS + extra],
                                   "totals": s2["totals"], "statement": s2["statement"],
                                   "controls_ok": s2["controls_ok"], "merge": s2["merge"],
                                   "units_missing": s2["units_missing"],
                                   "missing": _missing(os.path.join(d, "all", "units"))}
                except Exception as exc:  # recorded, never fatal
                    note["all_error"] = repr(exc)
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, "merge3-check.json"), "w") as fh:
                json.dump(note, fh, indent=1)
            if "all" in note:
                with open(os.path.join(OUT, "merge-all.json"), "w") as fh:
                    json.dump(note["all"], fh, indent=1)
        except Exception:
            pass
        self.assertEqual(s["totals"]["units_done"], 355)
        self.assertEqual(s["totals"]["units_total"], 432)
        self.assertEqual(s["totals"]["cells_complete"], 19)
        self.assertEqual(s["totals"]["hits_total"], 0)
        self.assertEqual(s["totals"]["hits_allowed"], 0)
        self.assertEqual(s["totals"]["out_of_range"], 0)
        self.assertTrue(s["controls_ok"])
        self.assertTrue(s["merge"]["same_code"])
        self.assertEqual(s["merge"]["duplicates"], 0)
        self.assertEqual(s["units_missing"], 77)
        self.assertEqual(missing, [[8, 8, i] for i in LEFT88])
        self.assertTrue(s["statement"].startswith("not established"))


if __name__ == "__main__":
    unittest.main()
