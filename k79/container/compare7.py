# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Compare route 7 with route 3 unit by unit (both use kak68's orbit representatives, so unit
a-b-i is the same first slice in both).  For every unit finished by both: canonical counts must
be equal; route 7's leaves and steps must not exceed route 3's (route 7 only adds a cut to the
same depth-first search); steps7 / steps3 is the deterministic, machine-independent saving.

  python compare7.py --r3 /out/kakeya-r3-52s99 --r7 /out/kakeya-r7-52s99 --out /out/compare7.json
Always exits 0."""
import argparse
import json
import os
import sys


def load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except Exception:
        return None


def units(folder):
    out = {}
    d = os.path.join(folder, "units")
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith(".json"):
                out[f[:-5]] = load(os.path.join(d, f)) or {}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--r3", required=True)
    ap.add_argument("--r7", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    u3, u7 = units(a.r3), units(a.r7)
    rows, s3, s7 = [], 0, 0
    for k in sorted(set(u3) & set(u7)):
        x, y = u3[k], u7[k]
        row = {"unit": k,
               "canonical3": x.get("canonical"), "canonical7": y.get("canonical"),
               "leaves3": x.get("leaves"), "leaves7": y.get("leaves"),
               "steps3": x.get("steps"), "steps7": y.get("steps"),
               "seconds3": x.get("seconds"), "seconds7": y.get("seconds"),
               "hits3": x.get("hits_total"), "hits7": y.get("hits_total"),
               "pos_cuts7": y.get("pos_cuts"), "nodes7": y.get("nodes7"),
               "pruned3": x.get("pruned"), "pruned7": y.get("pruned"),
               "positional7": y.get("positional")}
        row["canonical_equal"] = (row["canonical3"] is not None
                                  and row["canonical3"] == row["canonical7"])
        try:
            row["leaves_never_more"] = row["leaves7"] <= row["leaves3"]
        except TypeError:
            row["leaves_never_more"] = None
        try:
            row["steps_never_more"] = row["steps7"] <= row["steps3"]
            row["steps_ratio"] = round(row["steps7"] / row["steps3"], 5) if row["steps3"] else None
            s3 += row["steps3"]
            s7 += row["steps7"]
        except TypeError:
            row["steps_never_more"], row["steps_ratio"] = None, None
        rows.append(row)
    res = {"r3": a.r3, "r7": a.r7, "units_route3": sorted(u3), "units_route7": sorted(u7),
           "units_compared": len(rows), "rows": rows,
           "steps3_total": s3, "steps7_total": s7,
           "steps_ratio_total": round(s7 / s3, 5) if s3 else None,
           "canonical_all_equal": bool(rows) and all(r["canonical_equal"] for r in rows),
           "leaves_never_more": bool(rows) and all(r["leaves_never_more"] for r in rows),
           "steps_never_more": bool(rows) and all(r["steps_never_more"] for r in rows),
           "hits_route3": sum((u.get("hits_total") or 0) for u in u3.values()),
           "hits_route7": sum((u.get("hits_total") or 0) for u in u7.values()),
           "check3": load(a.r3.rstrip("/") + "-check.json") is not None,
           "check7": load(a.r7.rstrip("/") + "-check.json") is not None,
           "statement": "cost sample only (no claim)",
           "made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as fh:
        json.dump(res, fh, indent=1)
    print("COMPARE7 units=%d canonical_equal=%s leaves_never_more=%s steps_never_more=%s "
          "steps_ratio_total=%s hits3=%s hits7=%s" % (
              res["units_compared"], res["canonical_all_equal"], res["leaves_never_more"],
              res["steps_never_more"], res["steps_ratio_total"], res["hits_route3"],
              res["hits_route7"]), flush=True)
    for r in rows:
        print("  %s canon %s/%s leaves %s/%s steps %s/%s ratio %s s %s/%s pos_cuts %s" % (
            r["unit"], r["canonical3"], r["canonical7"], r["leaves3"], r["leaves7"],
            r["steps3"], r["steps7"], r["steps_ratio"], r["seconds3"], r["seconds7"],
            r["pos_cuts7"]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
