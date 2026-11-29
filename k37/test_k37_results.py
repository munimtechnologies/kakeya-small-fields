# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Re-check of the committed results of run deep7-v1 (k37/results/deep7-v1.json) and of the
128-point Kakeya set of F_7^3 (k37/results/f7-128.json), with k39/kcomp.kakeya_report, a
checker that shares no code with the search (k38/gsearch.py) or with verify3.py.
Writes OUT/k37-results-recheck.json before asserting."""
import json
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_K39 = os.path.normpath(os.path.join(_HERE, "..", "k39"))
if _K39 not in sys.path:
    sys.path.insert(0, _K39)

import kcomp  # noqa: E402

OUT = os.environ.get("K37_OUT") or r"E:\MV2-Pursuit\work\20261129T040548Z-mathematics\gate-out\k37"
RES = os.path.join(_HERE, "results")


class TestK37Results(unittest.TestCase):
    def test_recheck(self):
        out = {"made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "checker": "k39/kcomp.kakeya_report", "deep7": [], "f7_128": None}
        with open(os.path.join(RES, "deep7-v1.json")) as fh:
            d = json.load(fh)
        for qs, f in d["fields"].items():
            q = int(qs)
            for r in f["kept_sets"]:
                rep = kcomp.kakeya_report(q, r["points"])
                out["deep7"].append({"q": q, "group": r["group"], "seed": r["seed"],
                                     "claimed": len(r["points"]), "check": rep})
        with open(os.path.join(RES, "f7-128.json")) as fh:
            f7 = json.load(fh)
        out["f7_128"] = kcomp.kakeya_report(7, f7["points"])
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "k37-results-recheck.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        self.assertTrue(out["deep7"])
        for x in out["deep7"]:
            self.assertTrue(x["check"]["kakeya"], (x["q"], x["seed"]))
            self.assertEqual(x["check"]["size"], x["claimed"])
        self.assertTrue(out["f7_128"]["kakeya"])
        self.assertEqual(out["f7_128"]["size"], 128)
        self.assertEqual(d["fields"]["7"]["best"], 128)


if __name__ == "__main__":
    unittest.main()
