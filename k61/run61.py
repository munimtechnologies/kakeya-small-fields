# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Shared driver for the k61 gate batches: loads the stored k60 batch reports (for the
per-orbit signature comparison), runs x61.gate_run, writes the report, and checks integrity
only.  Whether anything with at most 46 points is found is recorded, never asserted."""
import glob
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import x61 as X  # noqa: E402

OUT = os.environ.get("K61_OUT") or os.path.join(
    r"E:\MV2-Pursuit\work", "20261203T011109Z-mathematics", "gate-out", "k61")
K60_RESULTS = os.path.join(os.path.dirname(_HERE), "k60", "results")


def load_k60():
    reps, info = [], {}
    for path in sorted(glob.glob(os.path.join(K60_RESULTS, "*.json"))):
        lab = os.path.splitext(os.path.basename(path))[0]
        try:
            with open(path) as fh:
                r = json.load(fh)
            reps.append(r)
            info[lab] = {"sha256": X.sha256_of(path),
                         "leaves_total": r.get("check", {}).get("leaves_total"),
                         "units": len(r.get("units", []))}
        except Exception as exc:
            info[lab] = {"error": repr(exc)}
    return reps, info


def run_batch(label, plan, controls):
    k60, info = load_k60()
    rep = X.gate_run(label, plan, controls=controls, k60_reports=k60)
    rep["k60_reports"] = info
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, label + ".json"), "w") as fh:
        json.dump(rep, fh, indent=1)
    return rep


def assert_integrity(tc, rep, controls):
    tc.assertEqual(rep["errors"], {})
    tc.assertEqual(rep["unit_errors"], [])
    tc.assertGreaterEqual(len(rep["k60_reports"]), 7)
    for lab, inf in rep["k60_reports"].items():
        tc.assertNotIn("error", inf, lab)
    if controls:
        tc.assertTrue(rep["controls_ok"], rep.get("controls"))
    chk = rep["check"]
    tc.assertTrue(chk["orbit_counts_ok"], rep["orbit_reps"])
    tc.assertEqual(chk["known_mismatch"], [])
    tc.assertEqual(chk["k60_signature_mismatch"], [])
    tc.assertTrue(chk["found_literal_ok"])
