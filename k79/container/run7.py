# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Run route 7 (k79/route7.py) in a sealed container and pack its output.

Order: control7 (F_5^2, kak71's sorted cut against route 7's positional cut) first; if it fails,
the search is not run.  Then kak68.main with route 7 installed (which runs kak68's 12 controls
through leaves7 and stops if they fail), then the folder is packed into OUT_ROOT/<name>.tar.gz
and a short check is written to OUT_ROOT/<name>-check.json.

  python run7.py --T 52 --cells 9,9 --tag s99 --sample 3 --workers 4 --hours 5.5
Output name: kakeya-r7-<T><tag>.  --sample/--unit-cap make it a cost sample (no claim).
Always exits 0 (the check file says what happened)."""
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
for _p in (os.path.join(HERE, "k79"),):
    if _p not in sys.path:
        sys.path.insert(0, _p)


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


def units_of(folder):
    out = {}
    if os.path.isdir(folder):
        for u in sorted(os.listdir(folder)):
            if u.endswith(".json"):
                r = load(os.path.join(folder, u)) or {}
                out[u[:-5]] = {k: r.get(k) for k in (
                    "seconds", "steps", "canonical", "leaves", "hits_total", "hits_allowed",
                    "prune_cuts", "pos_cuts", "nodes7", "pruned", "positional", "runner",
                    "status")}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--T", type=int, required=True)
    ap.add_argument("--cells", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--unit-cap", type=float, default=0.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=11.0)
    ap.add_argument("--out-root", default="/out")
    ap.add_argument("--persist", default="")
    ap.add_argument("--control-seconds", type=float, default=1800.0)
    a = ap.parse_args()
    name = "kakeya-r7-%d%s" % (a.T, a.tag)
    final = os.path.join(a.out_root, name)
    wd = pick_dir(a.persist, final)
    print("job %s workdir %s" % (name, wd), flush=True)
    t0 = time.time()
    rc, err, c7 = None, None, None
    try:
        import route7
        c7 = load(os.path.join(wd, "control7.json"))
        if not (c7 and c7.get("ok")):
            c7 = route7.control7(a.control_seconds)
            with open(os.path.join(wd, "control7.json"), "w") as fh:
                json.dump(c7, fh, indent=1, default=str)
        print("control7 ok=%s bites=%s bites_nonempty=%s %s" % (
            c7.get("ok"), c7.get("bites"), c7.get("bites_nonempty"),
            [(r.get("T"), r.get("closure_route3"), r.get("closure_route7"), r.get("equal"),
              r.get("clean"), r.get("bite_cells")) for r in c7.get("Ts", [])]), flush=True)
        if c7.get("ok"):
            argv = ["--out", wd, "--T", str(a.T), "--workers", str(a.workers),
                    "--hours", str(a.hours), "--reverse"]
            if a.cells:
                argv += ["--cells", a.cells.replace("+", ";")]
            if a.sample:
                argv += ["--sample", str(a.sample)]
            if a.unit_cap:
                argv += ["--unit-cap", str(a.unit_cap)]
            rc = route7.main(argv)
        else:
            rc = 8
            print("CONTROL7 FAILED; search not run", flush=True)
    except SystemExit as exc:
        rc = exc.code
    except Exception:
        err = traceback.format_exc()[-3000:]
        print(err, flush=True)
    secs = round(time.time() - t0, 1)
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
    done = units_of(os.path.join(final, "units"))
    part = units_of(os.path.join(final, "partial"))
    r7hash = None
    try:
        import route7
        r7hash = route7.module_hash()
    except Exception:
        pass
    check = {"job": name, "route": 7, "T": a.T, "cells_arg": a.cells, "sample": a.sample,
             "unit_cap": a.unit_cap, "rc": rc, "error": err, "seconds": secs,
             "statement": s.get("statement"),
             "control7_ok": bool(c7 and c7.get("ok")), "control7": c7,
             "controls_ok": bool(c.get("ok")),
             "unit_files": len(done), "partial_files": len(part),
             "units_pruned_all": all(v.get("pruned") for v in done.values()) if done else None,
             "units_positional_all": all(v.get("positional") for v in done.values())
             if done else None,
             "totals": s.get("totals"), "done_units": done, "partial_units": part,
             "hits": (s.get("hits") or [])[:5], "tarball": os.path.basename(tar_path),
             "tarball_sha256": tar_sha, "route7_sha256": r7hash,
             "made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    with open(os.path.join(a.out_root, name + "-check.json"), "w") as fh:
        json.dump(check, fh, indent=1, default=str)
    tot = s.get("totals") or {}
    print("CHECK %s rc=%s control7=%s controls=%s units=%s/%s files=%d partial=%d hits=%s "
          "allowed=%s statement=%s" % (name, rc, check["control7_ok"], check["controls_ok"],
                                       tot.get("units_done"), tot.get("units_total"), len(done),
                                       len(part), tot.get("hits_total"), tot.get("hits_allowed"),
                                       check["statement"]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
