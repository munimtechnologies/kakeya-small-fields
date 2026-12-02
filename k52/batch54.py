# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k52 full batches (added 2026-12-02, run 20261202T070523Z): after the main program (k50/k51)
finished every cell of the F_5^3 search, the independent program runs whole gate batches of its
own on the last two cells, (8,8) and (8,9), through par53.gate_run (unchanged), and every
finished unit is compared orbit by orbit with the main program's stored per-unit results.

Like fill53.py (which stays unchanged, as it ran in k51 g12/g13), this module imports nothing
from k50/k51 code; the main program's results are read from k51/results/<run>.json only.  The
comparison key is the orbit key (smallest bit mask in the AGL(2,5)-orbit, in indep52's
numbering).  A main unit is used only if it is listed under "units" (finished) and has a first
slice "A"; a main orbit stored twice with different counts is itself a disagreement.

MAIN_RUNS lists, per cell, the main-program runs that hold finished units of that cell (their
union covers every representative, as k51/test_k51_results.py checks).  k51 g2 is left out of
(8,9) on purpose: its (8,9) representative 0 was cut off and is stored under "partial" only."""
import os
import sys
import time
import traceback
import json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import indep52 as I  # noqa: E402
import par53 as P  # noqa: E402

MAIN_RUNS = {
    (7, 9): ("g2-v1", "g4-v1", "g5-v1"),
    (8, 8): ("g2-v1", "g3-v1", "g5-v1", "g6-v1"),
    (8, 9): ("g6-v1", "g7-v1", "g8-v1", "g9-v1", "g10-v1", "g11-v1", "g12-v1", "g13-v1"),
}


def _load(path):
    with open(path) as fh:
        return json.load(fh)


def main_per_orbit(cell, geo, group, root=ROOT):
    """{orbit_key: set of (b_sets, canonical)} from the main program's finished units."""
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
        main_total = None
        if all(len(v) == 1 for v in per.values()):
            main_total = [sum(next(iter(v))[0] for v in per.values()),
                          sum(next(iter(v))[1] for v in per.values())]
        out["%d,%d" % cell] = {"main_orbits_loaded": len(per),
                               "main_duplicates_disagree": sum(1 for v in per.values()
                                                               if len(v) > 1),
                               "main_cell_total": main_total,
                               "rows": rows, "mismatches": mism, "unmatched": unmatched}
    return out


def run_batch(label, plan, unit_seconds, stop_seconds):
    """par53.gate_run on plan, then the orbit-by-orbit comparison.  Never raises."""
    t0 = time.time()
    rep = P.gate_run(label, plan, unit_seconds=unit_seconds, stop_seconds=stop_seconds)
    rep["runner"] = "k52/batch54 (par53)"
    try:
        rep["vs_main"] = compare_main(rep)
    except Exception:
        rep["errors"]["vs_main"] = traceback.format_exc()[-2500:]
    rep["total_seconds"] = round(time.time() - t0, 1)
    return rep
