# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Shared driver for the gsearch runs: search each field, re-check the best set of each field
with verify3.py (no shared code with the search), prune it, and write one JSON summary."""
import json
import os
import time
import traceback
from math import comb

import gsearch
import verify3

# best sizes known to us before this run (upper bounds), with where they come from
REFERENCE = {
    3: (13, "exact: K(3,3) = 13 (our earlier exhaustive result)"),
    4: (28, "exact: K(3,4) = 28 (our earlier exhaustive result)"),
    5: (53, "AlphaEvolve family (2p^3+7p^2-1)/8, arXiv:2511.02864"),
    7: (129, "Station family (2p^3+7p^2+3)/8, arXiv:2608.23691"),
    8: (174, "our ils-v1 set (KSS gives 176)"),
    11: (439, "Station family (2p^3+7p^2+3)/8, arXiv:2608.23691"),
    13: (697, "AlphaEvolve family (2p^3+7p^2-1)/8, arXiv:2511.02864"),
    16: (1216, "Kopparty-Saraf-Sudan q^3/4 + 3q^2/4"),
}
KSS_SIZE = {4: 28, 8: 176, 16: 1216}


def run_plan(plan, label, out_dir):
    """plan: list of dicts with q, budget, per_group, seed, trivial_runs, trivial_seconds."""
    for p in (11, 13):
        if p not in verify3.PRIMES:
            verify3.PRIMES = tuple(verify3.PRIMES) + (p,)
    t0 = time.time()
    fields, errors = {}, {}
    for spec in plan:
        q = spec["q"]
        try:
            r = gsearch.run_field(q, spec["budget"], spec["per_group"], spec["seed"],
                                  spec.get("trivial_runs", 0), spec.get("trivial_seconds", 0.0))
            best = r["best"]
            F = verify3.GF(q)
            pts = [tuple(x) for x in best["points"]]
            best["n_points"] = len(set(pts))
            best["kakeya_verify3"] = verify3.is_kakeya(F, pts)
            if best["kakeya_verify3"]:
                pr = verify3.prune(F, pts)
                best["pruned_size"] = len(pr)
                if len(pr) < len(pts):
                    best["pruned_points"] = [list(x) for x in pr]
                    best["pruned_kakeya_verify3"] = verify3.is_kakeya(F, pr)
            ref, src = REFERENCE[q]
            low = min(best["size"], best.get("pruned_size", best["size"]))
            r["reference"] = ref
            r["reference_source"] = src
            r["dvir_bound"] = comb(q + 2, 3)
            r["best_low"] = low
            r["below_reference"] = low < ref
            r["kss_start_sizes"] = sorted(set(x["start_size"] for x in r["runs"]
                                              if x.get("start") == "kss"))
            per = {}
            for x in r["runs"]:
                per[x["best_size"]] = per.get(x["best_size"], 0) + 1
            r["run_best_histogram"] = {str(k): per[k] for k in sorted(per)[:15]}
            if q > 8:
                best.pop("choice", None)
            fields[str(q)] = r
        except Exception:  # record and go on with the other fields
            errors[str(q)] = traceback.format_exc()[-3000:]
    out = {"label": label,
           "made_with": "AI agents working in MV2's name; not checked by a human mathematician",
           "question": "do Kakeya sets in F_q^3 that are invariant under a group of affine maps "
                       "beat the best known sizes?",
           "plan": plan, "fields": fields, "errors": errors,
           "summary": {q: {"best": f["best_low"], "reference": f["reference"],
                           "below_reference": f["below_reference"],
                           "best_group": f["best"]["group"],
                           "groups_tried": f["groups_tried"]} for q, f in fields.items()},
           "seconds_total": round(time.time() - t0, 1)}
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, label + ".json"), "w") as fh:
        json.dump(out, fh, indent=1)
    return out


def check(tc, out):
    """Assertions shared by the gsearch tests."""
    tc.assertEqual(out["errors"], {})
    for qs, f in out["fields"].items():
        q = int(qs)
        b = f["best"]
        tc.assertTrue(b["kakeya_verify3"], q)
        tc.assertEqual(b["n_points"], b["size"], q)
        if "pruned_points" in b:
            tc.assertTrue(b["pruned_kakeya_verify3"], q)
        tc.assertGreaterEqual(f["best_low"], comb(q + 2, 3), q)
        for x in f["runs"]:
            tc.assertGreaterEqual(x["best_size"], comb(q + 2, 3), (q, x["group"]))
            if q == 3:
                tc.assertGreaterEqual(x["best_size"], 13, x["group"])
            if q == 4:
                tc.assertGreaterEqual(x["best_size"], 28, x["group"])
        if q in KSS_SIZE:
            for s in f["kss_start_sizes"]:
                tc.assertGreaterEqual(s, KSS_SIZE[q])
            if f["kss_start_sizes"]:
                tc.assertEqual(min(f["kss_start_sizes"]), KSS_SIZE[q], q)
        if q in (3, 4):
            tc.assertEqual(f["best_low"], REFERENCE[q][0], q)
