# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Shared driver for the k58 gate batches: runs kak58.gate_run, adds integrity checks against
the admissible-second-slice counts that k50-k52 already established for the same cells (the
second slices depend only on b, not on T, so the counts must be the same), writes the report,
and returns it.  The mathematical outcome (Kakeya hits or none) is recorded, never asserted."""
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import kak58 as K  # noqa: E402

OUT = os.environ.get("K58_OUT") or os.path.join(
    r"E:\MV2-Pursuit\work", "20261202T214128Z-mathematics", "gate-out", "k58")

# (b_sets, canonical) per cell, from k52/results/pa-v1.json and k52/RESULT.md (both programs).
KNOWN = {
    (3, 9): (0, 0), (3, 10): (1256, 132),
    (4, 7): (7, 1), (4, 8): (288, 36), (4, 9): (10827, 1203), (4, 10): (157890, 15817),
    (5, 5): (631, 135), (5, 6): (7650, 1275), (5, 7): (47404, 6772),
    (5, 8): (226888, 28361), (5, 9): (980019, 108891),
    (6, 6): (11856, 1976), (6, 7): (150010, 21430), (6, 8): (1212192, 151524),
    (7, 7): (1096207, 156601), (7, 8): (6476288, 809536),
}
KEPT = [(3, 9), (3, 10), (4, 7), (4, 8), (4, 9), (4, 10), (5, 5), (5, 6), (5, 7), (5, 8),
        (5, 9), (6, 6), (6, 7), (6, 8), (7, 7), (7, 8)]
DROPPED = [(5, 10), (6, 9), (7, 9), (8, 8), (8, 9), (9, 9)]
REPS = {3: 2, 4: 5, 5: 11, 6: 27, 7: 58}


def run_batch(label, plan, controls=True):
    rep = K.gate_run(label, plan, controls=controls)
    chk = {"count_mismatch": [], "complete_cells": [], "incomplete_cells": []}
    try:
        for key, c in rep.get("cells", {}).items():
            ab = (c["a"], c["b"])
            if c["complete"]:
                chk["complete_cells"].append(list(ab))
                if (c["b_sets"], c["canonical"]) != KNOWN[ab]:
                    chk["count_mismatch"].append([list(ab), c["b_sets"], c["canonical"],
                                                  list(KNOWN[ab])])
            else:
                chk["incomplete_cells"].append(list(ab))
        chk["hits_literal_ok"] = all(h["literal_kakeya"] for h in rep.get("kakeya_hits", []))
        chk["n_hits"] = len(rep.get("kakeya_hits", []))
        chk["n_hits_profile_pass"] = sum(1 for h in rep.get("kakeya_hits", [])
                                         if h["profile_pass"])
        chk["below_T_total"] = sum(c["below_T"] for c in rep.get("cells", {}).values())
        chk["leaves_total"] = sum(c["leaves"] for c in rep.get("cells", {}).values())
        chk["profile_pass_total"] = sum(c["profile_pass"]
                                        for c in rep.get("cells", {}).values())
    except Exception as exc:
        chk["error"] = repr(exc)
    rep["check"] = chk
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, label + ".json"), "w") as fh:
        json.dump(rep, fh, indent=1)
    return rep


def assert_integrity(tc, rep, controls=True):
    tc.assertEqual(rep["errors"], {})
    tc.assertEqual(rep["unit_errors"], [])
    tc.assertNotIn("error", rep["check"])
    tc.assertEqual(rep["thr"], 429)
    tc.assertEqual([tuple(c) for c in rep["cells_kept"]], KEPT)
    tc.assertEqual(sorted(set(tuple(c) for c in rep["cells_all"]) - set(KEPT)),
                   sorted(DROPPED))
    tc.assertEqual(rep["group_order"], 12000)
    for a, n in rep["orbit_reps"].items():
        tc.assertEqual(n, REPS[int(a)])
    if controls:
        tc.assertTrue(rep["controls_ok"], rep.get("controls"))
    tc.assertEqual(rep["check"]["count_mismatch"], [])
    tc.assertTrue(rep["check"]["hits_literal_ok"])
