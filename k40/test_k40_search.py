# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k40 run search-v1: local search for cheap completions of the split KSS construction.

For q = 8, 16, 32: iterated local search (many short restarts) over completions in which each
of the q + 1 lines with direction (0, *, *) picks a plane x = t and an offset, with the plane
menu [0], [0, 1] or all planes. Total = q^3/4 + q^2/2 + completion; KSS = q^3/4 + 3q^2/4.
Every best set is rebuilt and checked by kcheck40.py (independent code).
Asserts correctness only. Output OUT/search-v1.json (written before any assertion)."""
import json
import os
import random
import sys
import time
import traceback
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import kcheck40  # noqa: E402
import split  # noqa: E402

OUT = os.environ.get("K40_OUT") or r"E:\MV2-Pursuit\work\20261129T052218Z-mathematics\gate-out\k40"
RECORD = {8: 174, 16: 1216, 32: 8960}   # 174 ours (k38); KSS for 16 and 32
PLAN = [  # (q, plane menu name, seconds, short run seconds)
    (8, "0", 25, 1.5), (8, "01", 35, 2.0), (8, "all", 50, 3.0),
    (16, "01", 80, 8.0), (16, "all", 90, 15.0),
    (32, "01", 110, 25.0),
]
DEADLINE = 520.0


def menu(name, q):
    return {"0": [0], "01": [0, 1], "all": list(range(q))}[name]


class TestK40Search(unittest.TestCase):
    def test_search(self):
        T0 = time.time()
        out = {"label": "search-v1",
               "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
               "runs": [], "errors": {}, "summary": []}
        builders = {}
        for (q, mname, secs, short) in PLAN:
            if time.time() - T0 > DEADLINE - secs * 0.5:
                out["runs"].append({"q": q, "menu": mname, "skipped": "deadline"})
                continue
            try:
                S = builders.get(q) or split.Split(q, seed=q)
                builders[q] = S
                slices = menu(mname, q)
                t = time.time()
                hist = {}
                best = None
                i = 0
                while time.time() - t < secs and time.time() - T0 < DEADLINE:
                    i += 1
                    S.rng = random.Random(100000 * q + 1000 * len(slices) + i)
                    r = S.ils(S.random_choice(slices), short, slices)
                    hist[r["best_value"]] = hist.get(r["best_value"], 0) + 1
                    if best is None or r["best_value"] < best["best_value"]:
                        best = r
                rec = {"q": q, "menu": mname, "seconds": secs, "short_run_s": short, "runs": i,
                       "histogram": {str(k): hist[k] for k in sorted(hist)},
                       "best_completion": best["best_value"], "best_choice": best["best_choice"],
                       "piece1": S.piece1, "kss": split.kss_size(q),
                       "record_before": RECORD[q], "bukh_chao": split.bukh_chao(q)}
                rec["recount"] = S.comp_value([tuple(o) for o in best["best_choice"]])
                K = S.build_general([tuple(o) for o in best["best_choice"]])
                rec["total"] = len(K)
                rec["total_formula"] = S.piece1 + best["best_value"]
                rec["structure"] = S.describe_general(best["best_choice"])
                rec["check"] = kcheck40.check(K, q)
                rec["below_kss"] = len(K) < split.kss_size(q)
                rec["below_record"] = len(K) < RECORD[q]
                if rec["below_record"] or (q == 8 and len(K) <= 174):
                    rec["points"] = [list(p) for p in sorted(K)]
                out["runs"].append(rec)
                out["summary"].append({k: rec[k] for k in (
                    "q", "menu", "runs", "best_completion", "total", "kss", "record_before",
                    "below_kss", "below_record")})
            except Exception:
                out["errors"]["q%d_%s" % (q, mname)] = traceback.format_exc()[-2500:]
        out["seconds_total"] = round(time.time() - T0, 1)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "search-v1.json"), "w") as fh:
            json.dump(out, fh, indent=1)
        # ---- correctness only
        self.assertEqual(out["errors"], {})
        for rec in out["runs"]:
            if "skipped" in rec:
                continue
            self.assertEqual(rec["recount"], rec["best_completion"])
            self.assertEqual(rec["total"], rec["total_formula"])
            self.assertTrue(rec["check"]["kakeya"], (rec["q"], rec["menu"]))
            self.assertGreaterEqual(rec["total"], rec["bukh_chao"])


if __name__ == "__main__":
    unittest.main()
