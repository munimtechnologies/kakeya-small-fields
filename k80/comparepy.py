# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k80: compare PyPy unit runs of routes 3 and 4 (T = 51, cell (9,9)) with the same units run
under CPython 3.12 on the same machine (the Blade, 4 workers) in kakeya-t51-r3-v2 and
kakeya-t51-r4h-v1.  The CPython numbers below are copied from those jobs' published logs.
Grades PY2-PY5 of k80/README.md.  A cost sample: never a claim about K(5,3).

Run: python comparepy.py --r4 /out/kakeya-r4-51py --r3 /out/kakeya-r3-51py --out /out/k80.json"""
import argparse
import json
import os
import statistics

# unit index in cell (9,9): (CPython seconds, canonical count), T = 51, Blade, 4 workers
REF_R4 = {4: (1176, 72338), 5: (958, 71639), 6: (663, 71280), 7: (723, 71254), 8: (727, 71254),
          9: (694, 71335), 10: (792, 71327), 11: (842, 71327), 12: (747, 71303)}
REF_R3 = {0: (13591, 74330), 1: (2479, 72663), 2: (3171, 72652)}
SOURCES = {"r4": "kakeya-t51-r4h-v1 (route 4, started 2026-12-15T06:59Z)",
           "r3": "kakeya-t51-r3-v2 (route 3, started 2026-12-14T16:59Z)"}


def read_units(folder, sub="units"):
    """{unit index: record} for cell (9,9) unit files a-b-i.json in folder/sub."""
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


def compare(ref, done, partial=None):
    """Pair finished units with the CPython reference.  ratio = CPython s / PyPy s."""
    partial = partial or {}
    rows, ratios, mismatches, hits = [], [], [], 0
    for i in sorted(set(ref) | set(done) | set(partial)):
        rec = done.get(i)
        row = {"unit": i, "ref_seconds": ref.get(i, (None, None))[0],
               "ref_canonical": ref.get(i, (None, None))[1]}
        if rec is not None:
            s = rec.get("seconds")
            row.update({"status": "done", "pypy_seconds": s, "canonical": rec.get("canonical"),
                        "hits_total": rec.get("hits_total", 0)})
            hits += int(rec.get("hits_total") or 0)
            if i in ref:
                row["canonical_equal"] = rec.get("canonical") == ref[i][1]
                if not row["canonical_equal"]:
                    mismatches.append(i)
                if s:
                    row["ratio"] = round(ref[i][0] / float(s), 3)
                    ratios.append(row["ratio"])
        elif i in partial:
            row.update({"status": "partial (capped)",
                        "pypy_seconds_at_least": partial[i].get("seconds")})
        else:
            row["status"] = "not run"
        rows.append(row)
    return {"rows": rows, "paired": len(ratios),
            "median_ratio": round(statistics.median(ratios), 3) if ratios else None,
            "min_ratio": min(ratios) if ratios else None,
            "max_ratio": max(ratios) if ratios else None,
            "canonical_mismatches": mismatches, "hits_total": hits}


def grade(r4, r3):
    paired = r4["paired"] + r3["paired"]
    allr = [x["ratio"] for x in r4["rows"] + r3["rows"] if "ratio" in x]
    med = statistics.median(allr) if allr else None
    return {
        "PY2_canonical_equal_on_all_paired": (paired > 0 and not r4["canonical_mismatches"]
                                              and not r3["canonical_mismatches"]),
        "PY3_median_ratio_ge_2": med is not None and med >= 2.0,
        "PY4_median_ratio_ge_4": med is not None and med >= 4.0,
        "PY5_no_hit": r4["hits_total"] == 0 and r3["hits_total"] == 0,
        "median_ratio_all_paired": round(med, 3) if med is not None else None,
        "paired_units": paired}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--r4", required=True)
    ap.add_argument("--r3", required=True)
    ap.add_argument("--pypy-json", default="/out/pypy.json")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    r4 = compare(REF_R4, read_units(a.r4), read_units(a.r4, "partial"))
    r3 = compare(REF_R3, read_units(a.r3), read_units(a.r3, "partial"))
    pypy = None
    if os.path.exists(a.pypy_json):
        with open(a.pypy_json) as fh:
            pypy = json.load(fh)
    res = {"what": "k80 PyPy cost sample, routes 3 and 4, T = 51, cell (9,9); no claim",
           "reference_jobs": SOURCES, "pypy": pypy, "route4": r4, "route3": r3,
           "grades": grade(r4, r3),
           "made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    with open(a.out, "w") as fh:
        json.dump(res, fh, indent=1)
    print("K80", json.dumps(res["grades"]), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
