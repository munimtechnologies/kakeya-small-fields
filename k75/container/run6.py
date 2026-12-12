# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Run k75 route 6 (k72/route4.py + the positional profile cut) in a sealed container.

Order: boot.py (run as the job's setup) has fetched k72/route4.py and the older modules.
  1. control6 (k75/route6.py): lambda check and, in F_5^2, the AGL(2,5) closure of every a = b
     cell's allowed hits with route 4's cut and route 6's cut must agree.  If it fails, no search.
  2. route 6 itself (route4.main with the cut installed; its 12 controls run through the cut).
  3. pack OUT_ROOT/<name> into <name>.tar.gz and write <name>-check.json, which compares every
     finished unit with route 4's archived numbers for the same unit (k74, kakeya-r4-52hA):
     canonical must be equal; nodes6 / nodes4 is the exact saving.
Always exits 0.  Name: kakeya-r6-<T><tag>."""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tarfile
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, "k75"), os.path.join(HERE, "k72")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# Route 4, T = 52, cell (9, 9): (nodes, canonical, survivors, seconds on the Blade) from
# k74/kakeya-r4-52hA.tar.gz (job kakeya-t52-r4h-v1), unit files 9-9-<i>.json.
BASE4_T52_99 = {
    1: (1169140277, 72663, 261, 9917.27),
    2: (1923725469, 72652, 1391, 14472.28),
    4: (1016747764, 72338, 296, 7715.72),
    5: (787219072, 71639, 218, 6108.12),
    6: (437404559, 71280, 31, 2981.68),
    7: (528720710, 71254, 114, 4149.32),
    8: (536316004, 71254, 68, 4493.86),
    9: (525106792, 71335, 28, 4422.34),
    10: (623924151, 71327, 78, 5021.6),
    11: (625282636, 71327, 30, 4879.58),
    12: (523569102, 71303, 56, 4036.16),
    13: (688328623, 71311, 88, 5536.2),
    14: (692276643, 71296, 129, 5475.7),
    15: (1742656856, 72460, 208, 11959.72),
    16: (1534832166, 71787, 48, 10344.32),
    17: (202665798, 71155, 0, 1667.84),
    18: (357129175, 70817, 53, 2613.76),
    19: (510802785, 70851, 28, 3611.42),
    20: (382017323, 70783, 32, 2678.5),
}


def load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except Exception:
        return None


def pick_dir(persist, fallback):
    if persist:
        try:
            os.makedirs(persist, exist_ok=True)
            probe = os.path.join(persist, ".probe")
            with open(probe, "w") as fh:
                fh.write("ok")
            os.remove(probe)
            return persist
        except Exception:
            print("persist dir not writable; using", fallback, flush=True)
    os.makedirs(fallback, exist_ok=True)
    return fallback


def compare(units_dir, T):
    rows, done = [], {}
    if os.path.isdir(units_dir):
        for fn in sorted(os.listdir(units_dir)):
            if not fn.endswith(".json"):
                continue
            u = load(os.path.join(units_dir, fn)) or {}
            done[fn[:-5]] = {"s": u.get("seconds"), "nodes": u.get("nodes"),
                             "canonical": u.get("canonical"), "survivors": u.get("survivors"),
                             "unions": u.get("unions"), "hits": u.get("hits_total"),
                             "allowed": u.get("hits_allowed"), "cuts": u.get("prune_cuts"),
                             "pruned": u.get("pruned"), "positional": u.get("positional"),
                             "runner": u.get("runner")}
            if T == 52 and (u.get("a"), u.get("b")) == (9, 9) and u.get("rep_index") in BASE4_T52_99:
                n4, c4, s4, sec4 = BASE4_T52_99[u["rep_index"]]
                rows.append({"unit": u["rep_index"], "nodes6": u.get("nodes"), "nodes4": n4,
                             "node_ratio": round(u.get("nodes", 0) / float(n4), 5),
                             "canonical6": u.get("canonical"), "canonical4": c4,
                             "canonical_equal": u.get("canonical") == c4,
                             "survivors6": u.get("survivors"), "survivors4": s4,
                             "seconds6": u.get("seconds"), "seconds4_blade": sec4})
    agg = {}
    if rows:
        n6 = sum(r["nodes6"] or 0 for r in rows)
        n4 = sum(r["nodes4"] for r in rows)
        agg = {"units_compared": len(rows), "nodes6": n6, "nodes4": n4,
               "node_ratio_total": round(n6 / float(n4), 5),
               "canonical_all_equal": all(r["canonical_equal"] for r in rows),
               "survivors_never_more": all((r["survivors6"] or 0) <= r["survivors4"]
                                           for r in rows)}
    return done, rows, agg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--T", type=int, required=True)
    ap.add_argument("--cells", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--unit-cap", type=float, default=0.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=11.0)
    ap.add_argument("--control-seconds", type=float, default=1800.0)
    ap.add_argument("--out-root", default="/out")
    ap.add_argument("--persist", default="")
    a = ap.parse_args()
    t_start = time.time()
    name = "kakeya-r6-%d%s" % (a.T, a.tag)
    final = os.path.join(a.out_root, name)
    wd = pick_dir(a.persist, final)
    print("job %s workdir %s" % (name, wd), flush=True)
    err = None
    rc = None
    c6 = None
    try:
        import route6
        c6 = load(os.path.join(wd, "control6.json"))
        if not (c6 and c6.get("ok")):
            c6 = route6.control6(a.control_seconds)
            with open(os.path.join(wd, "control6.json"), "w") as fh:
                json.dump(c6, fh, indent=1)
        print("control6 ok=%s lambda=%s bites=%s bites_nonempty=%s cells=%s s=%s" % (
            c6.get("ok"), c6.get("lambda_check_ok"), c6.get("bites"), c6.get("bites_nonempty"),
            [(c["T"], c["a"], c["b"], c["closure_route4"], c["closure_route6"], c["equal"])
             for c in c6.get("cells", [])], c6.get("seconds")), flush=True)
        if c6.get("ok"):
            hours = max(0.1, a.hours - (time.time() - t_start) / 3600.0)
            argv = ["--out", wd, "--T", str(a.T), "--workers", str(a.workers),
                    "--hours", "%.3f" % hours, "--reverse"]
            if a.cells:
                argv += ["--cells", a.cells.replace("+", ";")]
            if a.sample:
                argv += ["--sample", str(a.sample)]
            if a.unit_cap:
                argv += ["--unit-cap", str(a.unit_cap)]
            route6.install6(True)
            rc = route6.main(argv)
        else:
            print("CONTROL6 FAILED; no search", flush=True)
            rc = 3
    except SystemExit as exc:
        rc = exc.code
    except Exception:
        err = traceback.format_exc()[-3000:]
        print(err, flush=True)
    secs = round(time.time() - t_start, 1)
    tar_path, tar_sha = "", None
    try:
        if os.path.abspath(wd) != os.path.abspath(final):
            shutil.copytree(wd, final, dirs_exist_ok=True)
        tar_path = os.path.join(a.out_root, name + ".tar.gz")
        with tarfile.open(tar_path, "w:gz") as tf:
            tf.add(final, arcname=name)
        with open(tar_path, "rb") as fh:
            tar_sha = hashlib.sha256(fh.read()).hexdigest()
    except Exception:
        err = (err or "") + traceback.format_exc()[-1500:]
    s = load(os.path.join(final, "summary.json")) or {}
    c = load(os.path.join(final, "controls.json")) or {}
    done, rows, agg = compare(os.path.join(final, "units"), a.T)
    part = sorted(os.listdir(os.path.join(final, "partial"))) if os.path.isdir(
        os.path.join(final, "partial")) else []
    r6hash = None
    try:
        with open(os.path.join(HERE, "k75", "route6.py"), "rb") as fh:
            r6hash = hashlib.sha256(fh.read()).hexdigest()
    except Exception:
        pass
    check = {"job": name, "route": 6, "T": a.T, "cells_arg": a.cells, "sample": a.sample,
             "unit_cap": a.unit_cap, "rc": rc, "error": err, "seconds": secs,
             "statement": s.get("statement"), "control6_ok": bool(c6 and c6.get("ok")),
             "control6": {k: (c6 or {}).get(k) for k in ("lambda_check_ok", "bites",
                                                         "bites_nonempty", "seconds")},
             "control6_cells": [{k: cc.get(k) for k in ("T", "a", "b", "bites",
                                                        "closure_route4", "closure_route6",
                                                        "equal", "clean", "timeout")}
                                for cc in (c6 or {}).get("cells", [])],
             "controls_ok": bool(c.get("ok")), "controls_cuts": c.get("prune_cuts"),
             "totals": s.get("totals"), "unit_files": len(done), "partial_files": part,
             "units_positional_all": all(v.get("positional") for v in done.values())
             if done else None,
             "done_units": done, "compare_route4": rows, "compare_route4_total": agg,
             "hits": (s.get("hits") or [])[:5], "tarball": os.path.basename(tar_path),
             "tarball_sha256": tar_sha, "route6_sha256": r6hash,
             "module_hashes": {k: v for k, v in s.items() if k.endswith("_sha256")},
             "boot": load(os.path.join(HERE, "boot.json")),
             "fetched": load(os.path.join(HERE, "fetched.json")),
             "made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    os.makedirs(a.out_root, exist_ok=True)
    with open(os.path.join(a.out_root, name + "-check.json"), "w") as fh:
        json.dump(check, fh, indent=1)
    print("CHECK %s rc=%s control6=%s controls=%s units=%d partial=%d compare=%s statement=%s" % (
        name, rc, check["control6_ok"], check["controls_ok"], len(done), len(part),
        json.dumps(agg), check["statement"]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
