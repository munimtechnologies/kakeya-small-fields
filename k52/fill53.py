# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 fill runner: uses the time a k51 gate batch leaves over to run the independent program
(indep52.run_rep through par53.gate_run, both unchanged) on more (cell, orbit) units, and
compares every finished unit with the main program's stored per-unit results, orbit by orbit.

Imports nothing from k50/k51 code; the main program's results are read from
k51/results/<run>.json only.  The comparison key is the orbit key (smallest bit mask in the
AGL(2,5)-orbit, in indep52's numbering), so it does not depend on which representative either
program picked.  A main unit is used only if it is listed under "units" (finished) and has a
first slice "A"; a main orbit stored twice with different counts is itself a mismatch.

run_fill(label, plan, unit_end, stop_at) runs only if at least MIN_WINDOW seconds are left
before unit_end (absolute times from time.time()); otherwise it returns {"skipped": reason}."""
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import indep52 as I  # noqa: E402
import par53 as P  # noqa: E402

MIN_WINDOW = 90.0
# main-program runs that stored finished per-unit results, by cell
MAIN_RUNS = {(7, 9): ("g2-v1", "g4-v1", "g5-v1")}


def _load(path):
    with open(path) as fh:
        return json.load(fh)


def main_per_orbit(cell, geo, group, root=ROOT):
    per = {}
    for name in MAIN_RUNS[cell]:
        d = _load(os.path.join(root, "k51", "results", name + ".json"))
        for u in d["units"]:
            if (u.get("a"), u.get("b")) != cell or "A" not in u:
                continue
            if "status" in u and u["status"] != "done":
                continue
            key = I.orbit_key(I.main_mask_to_rep(geo, u["A"]), group)
            per.setdefault(key, set()).add((u["b_sets"], u["canonical"]))
    return per


def compare_main(rep, root=ROOT):
    geo = I.Geometry(5, 2)
    group = geo.affine_group()
    out = {}
    for cell in sorted({(u["a"], u["b"]) for u in rep.get("units", [])}):
        if cell not in MAIN_RUNS:
            continue
        per = main_per_orbit(cell, geo, group, root)
        rows, mism, unmatched = [], [], []
        for u in rep["units"]:
            if (u["a"], u["b"]) != cell:
                continue
            vals = per.get(u["orbit_key"])
            row = {"rep_index": u["rep_index"], "orbit_key": u["orbit_key"],
                   "indep": [u["b_sets"], u["canonical"]],
                   "main": sorted(list(v) for v in vals) if vals else None}
            rows.append(row)
            if vals is None:
                unmatched.append(row)
            elif vals != {(u["b_sets"], u["canonical"])}:
                mism.append(row)
        out["%d,%d" % cell] = {"main_orbits_loaded": len(per),
                               "main_duplicates_disagree": sum(1 for v in per.values()
                                                               if len(v) > 1),
                               "rows": rows, "mismatches": mism, "unmatched": unmatched}
    return out


def run_fill(label, plan, unit_end, stop_at):
    now = time.time()
    if unit_end - now < MIN_WINDOW:
        return {"label": label, "skipped": "only %.1f s left before the unit deadline"
                % (unit_end - now)}
    rep = P.gate_run(label, plan, unit_seconds=unit_end - now, stop_seconds=stop_at - now)
    try:
        rep["vs_main"] = compare_main(rep)
    except Exception:
        rep["errors"]["vs_main"] = traceback.format_exc()[-2500:]
    return rep
