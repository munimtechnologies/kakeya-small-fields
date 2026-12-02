# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Shared driver for the k59 gate batches: loads the k58 batch reports (for the per-orbit
signature comparison), runs x59.gate_run, writes the report, and checks integrity only.
Whether anything with at most 45 points is found is recorded, never asserted."""
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import x59 as X  # noqa: E402

OUT = os.environ.get("K59_OUT") or os.path.join(
    r"E:\MV2-Pursuit\work", "20261202T223758Z-mathematics", "gate-out", "k59")
K58_RESULTS = os.path.join(os.path.dirname(_HERE), "k58", "results")
K58_LABELS = ("ka-v1", "kb-v1", "kc-v1")


def load_k58():
    reps, info = [], {}
    for lab in K58_LABELS:
        path = os.path.join(K58_RESULTS, lab + ".json")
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
    k58, info = load_k58()
    rep = X.gate_run(label, plan, controls=controls, k58_reports=k58)
    rep["k58_reports"] = info
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, label + ".json"), "w") as fh:
        json.dump(rep, fh, indent=1)
    return rep


def assert_integrity(tc, rep, controls):
    tc.assertEqual(rep["errors"], {})
    tc.assertEqual(rep["unit_errors"], [])
    for lab in K58_LABELS:
        tc.assertNotIn("error", rep["k58_reports"][lab])
    if controls:
        tc.assertTrue(rep["controls_ok"], rep.get("controls"))
    chk = rep["check"]
    tc.assertTrue(chk["orbit_counts_ok"], rep["orbit_reps"])
    tc.assertEqual(chk["known_mismatch"], [])
    tc.assertEqual(chk["k58_signature_mismatch"], [])
    tc.assertTrue(chk["found_literal_ok"])
