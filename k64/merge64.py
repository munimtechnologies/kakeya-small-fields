# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k64 merge: one summary.json from several gate batch reports and unit folders.

The 47-point search (kak64.py) is run in pieces: timed batches on the publish gate
(gate_run reports such as results/kb-v1.json, each holding its finished units under "units")
and long runs on MV2's own machines (units/a-b-i.json files).  This tool collects every
finished unit from all of them, keeps the first copy of each (cell, orbit), checks that any
second copy agrees count for count, checks that every source ran the same code (the four
module hashes), writes the units into OUT/units/ and OUT/controls.json, and calls the
unchanged kak64.write_summary, whose "statement" says what the merged units establish.

The merged result is only "no 47-point Kakeya set" when every one of the 432 units of all 20
cells is present, every source's controls passed, every source ran the same code, and no
allowed hit was found.  Anything less is "not established".

Run: python merge64.py --out DIR report1.json report2.json ... [--units-dir FOLDER ...]"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import kak64 as G  # noqa: E402

HASH_KEYS = ("indep52_sha256", "kak58_sha256", "kak60_sha256", "kak64_sha256")
COMPARE = tuple(G.COUNTS) + ("rep", "by_total", "hits_by_kind")


def _load(path):
    with open(path) as fh:
        return json.load(fh)


def _same(u, v):
    return all(u.get(k) == v.get(k) for k in COMPARE)


def merge(reports, out_dir, unit_folders=()):
    """reports: paths of gate_run reports.  unit_folders: folders holding units/a-b-i.json
    (and controls.json) from long runs.  Returns the summary written to out_dir."""
    info = {"reports": [], "unit_folders": [], "duplicates": 0, "duplicate_mismatch": 0,
            "controls_ok_all": True, "hashes": {k: [] for k in HASH_KEYS}}
    units = {}

    def take(u, source):
        key = (u["a"], u["b"], u["rep_index"])
        if key in units:
            info["duplicates"] += 1
            if not _same(units[key], u):
                info["duplicate_mismatch"] += 1
                info.setdefault("mismatches", []).append([list(key), units[key]["source"], source])
            return
        u = dict(u)
        u["source"] = source
        u.setdefault("T", G.T47)
        units[key] = u

    def note_hashes(obj):
        for k in HASH_KEYS:
            v = obj.get(k)
            if v and v not in info["hashes"][k]:
                info["hashes"][k].append(v)

    for p in reports:
        rep = _load(p)
        if rep.get("T") != G.T47 or rep.get("q") != G.Q or rep.get("m") != G.M:
            raise ValueError("report %s is not a T=%d F_%d^%d run" % (p, G.T47, G.Q, G.M + 1))
        note_hashes(rep)
        ok = bool(rep.get("controls_ok")) and not rep.get("control_errors") and not rep.get("errors")
        if not ok:
            info["controls_ok_all"] = False
        done = [u for u in rep.get("units", []) if u.get("status") == "done"]
        info["reports"].append({"file": os.path.basename(p), "label": rep.get("label"),
                                "controls_ok": ok, "units_done": len(done),
                                "partial": len(rep.get("partial", [])),
                                "unit_errors": len(rep.get("unit_errors", []))})
        for u in done:
            take(u, rep.get("label") or os.path.basename(p))
    for folder in unit_folders:
        c = _load(os.path.join(folder, "controls.json")) if os.path.exists(
            os.path.join(folder, "controls.json")) else None
        ok = bool(c and c.get("ok"))
        if not ok:
            info["controls_ok_all"] = False
        n = 0
        udir = os.path.join(folder, "units")
        names = sorted(os.listdir(udir)) if os.path.isdir(udir) else []
        for name in names:
            if not name.endswith(".json"):
                continue
            u = _load(os.path.join(udir, name))
            if u.get("status") != "done" or u.get("T") != G.T47:
                continue
            note_hashes(u)
            take(u, "folder:" + os.path.basename(os.path.abspath(folder)))
            n += 1
        info["unit_folders"].append({"folder": os.path.abspath(folder), "controls_ok": ok,
                                     "units_done": n})
    info["same_code"] = all(len(v) == 1 for v in info["hashes"].values())
    controls_ok = bool(info["controls_ok_all"] and info["same_code"]
                       and info["duplicate_mismatch"] == 0 and units)
    os.makedirs(os.path.join(out_dir, "units"), exist_ok=True)
    for (a, b, i), u in sorted(units.items()):
        G._write_json(G.unit_path(out_dir, a, b, i), u)
    G._write_json(os.path.join(out_dir, "controls.json"),
                  {"ok": controls_ok, "made_with": G.MADE, "merge": info})
    missing = [[a, b, i] for a, b in G.CELLS47 for i in range(G.ORBITS[a]) if (a, b, i) not in units]
    extra = {"merge": info, "units_missing": len(missing)}
    if len(missing) <= 80:
        extra["missing"] = missing
    return G.write_summary(out_dir, G.T47, list(G.CELLS47), dict(G.ORBITS), controls_ok, extra=extra)


def main(argv=None):
    ap = argparse.ArgumentParser(description="merge k64 gate reports and unit folders")
    ap.add_argument("--out", required=True)
    ap.add_argument("--units-dir", action="append", default=[])
    ap.add_argument("reports", nargs="*")
    a = ap.parse_args(argv)
    s = merge(a.reports, os.path.abspath(a.out), a.units_dir)
    t = s["totals"]
    print("units %d/%d, cells complete %d/20, hits %d (allowed %d), controls_ok=%s, same_code=%s" % (
        t["units_done"], t["units_total"], t["cells_complete"], t["hits_total"], t["hits_allowed"],
        s["controls_ok"], s["merge"]["same_code"]))
    print("statement:", s["statement"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
