# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k81: compare route 7c's unit files (T = 52, cell (9,9), units 0, 1, 2, 206) with the same
units run by route 7 in plain Python in the sealed job kakeya-r7-sample-v1 (2026-12-15, the
Blade, 4 workers; numbers copied below from that job's published check file).  Every count
must be identical: the search is deterministic and the C kernel is meant to be the same search.
With --r3c it also checks route 3c (positional cut off) against what is known of route 3 in
Python on these units: it never finished them, so only "at least this many steps" is known.

  python compare8.py --r7c /out/kakeya-r7c-52s99 [--r3c /out/kakeya-r3c-52s99] --out /out/k81.json
Grades C4-C7 of k81/README.md.  A cost sample: never a claim about K(5,3).  Always exits 0."""
import argparse
import json
import os
import statistics
import sys

EXACT = ("steps", "b_sets", "canonical", "leaves", "prune_cuts", "pos_cuts", "nodes7",
         "k0", "k1", "k2", "k3", "k4", "k5", "k6", "k7", "hits_total", "hits_allowed")
REF7 = {   # route 7, CPython 3.12, kakeya-r7-sample-v1
    0: {"seconds": 7277.73, "steps": 587943776, "b_sets": 668970, "canonical": 74330,
        "leaves": 56052, "prune_cuts": 292523697, "pos_cuts": 79885048, "nodes7": 586939653,
        "k0": 32660, "k1": 20752, "k2": 2640, "k3": 0},
    1: {"seconds": 3540.2, "steps": 320809198, "b_sets": 653967, "canonical": 72663,
        "leaves": 498, "prune_cuts": 168887028, "pos_cuts": 27650862, "nodes7": 319804841,
        "k0": 468, "k1": 30, "k2": 0, "k3": 0},
    2: {"seconds": 3815.96, "steps": 340725965, "b_sets": 653868, "canonical": 72652,
        "leaves": 3622, "prune_cuts": 183772225, "pos_cuts": 27107525, "nodes7": 339721057,
        "k0": 2785, "k1": 753, "k2": 76, "k3": 8},
    206: {"seconds": 10421.48, "steps": 902774590, "b_sets": 634239, "canonical": 70471,
          "leaves": 1361, "prune_cuts": 471131370, "pos_cuts": 56201065, "nodes7": 901757962,
          "k0": 1043, "k1": 281, "k2": 35, "k3": 2},
}
for _r in REF7.values():
    for _k in ("k4", "k5", "k6", "k7", "hits_total", "hits_allowed"):
        _r.setdefault(_k, 0)
# route 3, CPython 3.12, same job: stopped unfinished after 16,735 s with this many steps
REF3_STEPS_AT_LEAST = {0: 990820352, 1: 865357824, 2: 911040512, 206: 870146048}


def read_units(folder, sub="units"):
    out = {}
    d = os.path.join(folder, sub)
    if not os.path.isdir(d):
        return out
    for name in sorted(os.listdir(d)):
        if not (name.startswith("9-9-") and name.endswith(".json")):
            continue
        try:
            with open(os.path.join(d, name)) as fh:
                out[int(name[4:-5])] = json.load(fh)
        except Exception:
            pass
    return out


def compare7c(done):
    rows, ratios, bad = [], [], []
    for i in sorted(REF7):
        ref, rec = REF7[i], done.get(i)
        row = {"unit": i, "ref_seconds": ref["seconds"]}
        if rec is None:
            row["status"] = "not finished"
            bad.append(i)
        else:
            diff = {k: [ref[k], rec.get(k)] for k in EXACT if rec.get(k) != ref[k]}
            row.update({"status": "done", "seconds": rec.get("seconds"), "identical": not diff,
                        "differences": diff, "kernel_calls": rec.get("kernel_calls"),
                        "py_fallbacks": rec.get("py_fallbacks"),
                        "positional": rec.get("positional")})
            if diff or rec.get("py_fallbacks") or not rec.get("kernel_calls") \
                    or rec.get("positional") is not True:
                bad.append(i)
            if rec.get("seconds"):
                row["speed_ratio"] = round(ref["seconds"] / float(rec["seconds"]), 2)
                ratios.append(row["speed_ratio"])
        rows.append(row)
    return {"rows": rows, "units_identical": len(REF7) - len(bad), "units_bad": bad,
            "median_speed_ratio": round(statistics.median(ratios), 2) if ratios else None,
            "min_speed_ratio": min(ratios) if ratios else None,
            "max_speed_ratio": max(ratios) if ratios else None,
            "hits_total": sum(int(r.get("hits_total") or 0) for r in done.values())}


def compare3c(done3, done7):
    rows, bad = [], []
    for i in sorted(REF3_STEPS_AT_LEAST):
        rec, r7 = done3.get(i), done7.get(i)
        row = {"unit": i, "route3_python_steps_at_least": REF3_STEPS_AT_LEAST[i]}
        if rec is None:
            row["status"] = "not finished"
        else:
            row.update({"status": "done", "seconds": rec.get("seconds"),
                        "steps": rec.get("steps"), "canonical": rec.get("canonical"),
                        "leaves": rec.get("leaves"), "positional": rec.get("positional"),
                        "pos_cuts": rec.get("pos_cuts"),
                        "steps_at_least_python_partial":
                            (rec.get("steps") or 0) >= REF3_STEPS_AT_LEAST[i]})
            ok = (row["steps_at_least_python_partial"] and rec.get("positional") is False
                  and (rec.get("pos_cuts") or 0) == 0 and not rec.get("py_fallbacks"))
            if r7 is not None:
                row["canonical_equal_7c"] = rec.get("canonical") == r7.get("canonical")
                row["b_sets_equal_7c"] = rec.get("b_sets") == r7.get("b_sets")
                row["steps_7c"], row["leaves_7c"] = r7.get("steps"), r7.get("leaves")
                try:
                    row["steps_ratio_7c_over_3c"] = round(r7["steps"] / rec["steps"], 5)
                    row["never_more"] = (r7["steps"] <= rec["steps"]
                                         and r7["leaves"] <= rec["leaves"])
                except Exception:
                    row["steps_ratio_7c_over_3c"], row["never_more"] = None, None
                ok = ok and row["canonical_equal_7c"] and row["b_sets_equal_7c"] \
                    and bool(row["never_more"])
            if not ok:
                bad.append(i)
        rows.append(row)
    both = [r for r in rows if r.get("steps_ratio_7c_over_3c")]
    s7 = sum(r["steps_7c"] for r in both)
    s3 = sum(r["steps"] for r in both)
    return {"rows": rows, "units_done": sum(1 for r in rows if r["status"] == "done"),
            "units_bad": bad, "units_compared_with_7c": len(both),
            "steps_ratio_total_7c_over_3c": round(s7 / s3, 5) if s3 else None,
            "hits_total": sum(int(r.get("hits_total") or 0) for r in done3.values())}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--r7c", required=True)
    ap.add_argument("--r3c", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    d7 = read_units(a.r7c)
    r7 = compare7c(d7)
    res = {"what": "k81 route 7c against route 7 (Python) on T = 52, cell (9,9), units "
                   "0, 1, 2, 206; cost sample, no claim",
           "reference_job": "kakeya-r7-sample-v1 (route 7 and route 3 in CPython 3.12, the "
                            "Blade, 4 workers, 2026-12-15)",
           "route7c": r7,
           "partial_units_7c": sorted(read_units(a.r7c, "partial")),
           "made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    grades = {"C4_four_units_identical_to_route7": r7["units_identical"] == len(REF7),
              "C5_median_speed_ratio_ge_10": (r7["median_speed_ratio"] or 0) >= 10,
              "C6_median_speed_ratio_ge_30": (r7["median_speed_ratio"] or 0) >= 30,
              "median_speed_ratio": r7["median_speed_ratio"],
              "C7_no_hit_route7c": r7["hits_total"] == 0}
    if a.r3c:
        r3 = compare3c(read_units(a.r3c), d7)
        res["route3c"] = r3
        res["partial_units_3c"] = sorted(read_units(a.r3c, "partial"))
        grades["route3c_units_done"] = r3["units_done"]
        grades["route3c_consistent"] = r3["units_done"] > 0 and not r3["units_bad"]
        grades["steps_ratio_total_7c_over_3c"] = r3["steps_ratio_total_7c_over_3c"]
        grades["C7_no_hit_route3c"] = r3["hits_total"] == 0
    res["grades"] = grades
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as fh:
        json.dump(res, fh, indent=1)
    print("K81", json.dumps(grades), flush=True)
    for row in r7["rows"]:
        print("  7c unit %s: %s" % (row["unit"], json.dumps(row)), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
