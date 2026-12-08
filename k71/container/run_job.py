# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Run one Kakeya search in a sealed container and pack its output (k71 jobs).

  --route 1   route 1 (k68/kak68.py, fetched and hash-checked, unchanged)
  --route 3   route 1 with the profile prune (k71/kak71.py: kak58.leaves -> leaves71, then
              kak68.main unchanged)
  --T 52      the number of points searched for (48 ... 52)
  --cells     optional "a,b+a,b" subset of the cells (a job may cover part of the cells)
  --tag       suffix of the output name: kakeya-r<route>-<T><tag>
  --sample N / --unit-cap S   routes 1 and 3: a cost sample (no claim)

The search writes into --persist (a kept data volume, so a later version of the job resumes) if
it is writable, else into OUT_ROOT/<name>.  At the end the folder is copied to OUT_ROOT/<name>,
packed into OUT_ROOT/<name>.tar.gz, and a short check (statement, controls, per-cell canonical
counts, hits, unit seconds) is written to OUT_ROOT/<name>-check.json and printed.  Always
exits 0."""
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


def load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except Exception:
        return None


def run_search(route, argv):
    if route == 3:
        sys.path.insert(0, os.path.join(HERE, "k71"))
        import kak71 as mod
    else:
        sys.path.insert(0, os.path.join(HERE, "k68"))
        import kak68 as mod
    return mod.main(argv)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--route", type=int, required=True, choices=[1, 3])
    ap.add_argument("--T", type=int, required=True)
    ap.add_argument("--cells", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--unit-cap", type=float, default=0.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=11.0)
    ap.add_argument("--out-root", default="/out")
    ap.add_argument("--persist", default="")
    a = ap.parse_args()
    name = "kakeya-r%d-%d%s" % (a.route, a.T, a.tag)
    final = os.path.join(a.out_root, name)
    wd = pick_dir(a.persist, final)
    print("job %s workdir %s" % (name, wd), flush=True)
    argv = ["--out", wd, "--T", str(a.T), "--workers", str(a.workers), "--hours", str(a.hours),
            "--reverse"]
    if a.cells:
        argv += ["--cells", a.cells.replace("+", ";")]   # "+" avoids ";" on a shell line
    if a.sample:
        argv += ["--sample", str(a.sample)]
    if a.unit_cap:
        argv += ["--unit-cap", str(a.unit_cap)]
    t0 = time.time()
    rc = None
    err = None
    try:
        rc = run_search(a.route, argv)
    except SystemExit as exc:
        rc = exc.code
    except Exception:
        err = traceback.format_exc()[-3000:]
        print(err, flush=True)
    secs = round(time.time() - t0, 1)
    try:
        if os.path.abspath(wd) != os.path.abspath(final):
            shutil.copytree(wd, final, dirs_exist_ok=True)
        tar_path = os.path.join(a.out_root, name + ".tar.gz")
        with tarfile.open(tar_path, "w:gz") as tf:
            tf.add(final, arcname=name)
        with open(tar_path, "rb") as fh:
            tar_sha = hashlib.sha256(fh.read()).hexdigest()
    except Exception:
        tar_path, tar_sha = "", None
        err = (err or "") + traceback.format_exc()[-1500:]
    s = load(os.path.join(final, "summary.json")) or {}
    c = load(os.path.join(final, "controls.json")) or {}
    tot = s.get("totals", {})
    cells = {}
    for key, cc in (s.get("cells") or {}).items():
        cells[key] = {"done": cc.get("reps_done"), "of": cc.get("reps_total"),
                      "canonical": cc.get("canonical"), "leaves": cc.get("leaves"),
                      "hits": cc.get("hits_total"), "allowed": cc.get("hits_allowed"),
                      "seconds": cc.get("seconds"), "by_total": cc.get("by_total")}
    units_dir = os.path.join(final, "units")
    units = os.listdir(units_dir) if os.path.isdir(units_dir) else []
    partial = os.listdir(os.path.join(final, "partial")) if os.path.isdir(
        os.path.join(final, "partial")) else []
    unit_seconds = {}
    for u in units:
        if u.endswith(".json"):
            rec = load(os.path.join(units_dir, u)) or {}
            unit_seconds[u[:-5]] = rec.get("seconds")
    k71_hash = None
    if a.route == 3:
        try:
            with open(os.path.join(HERE, "k71", "kak71.py"), "rb") as fh:
                k71_hash = hashlib.sha256(fh.read()).hexdigest()
        except Exception:
            pass
    check = {"job": name, "route": a.route, "pruned": a.route == 3, "T": a.T,
             "cells_arg": a.cells, "sample": a.sample, "unit_cap": a.unit_cap, "rc": rc,
             "error": err, "seconds": secs, "statement": s.get("statement"),
             "controls_ok": bool(c.get("ok")), "reps_count": s.get("reps_count"),
             "unit_files": len([u for u in units if u.endswith(".json")]),
             "partial_files": len([u for u in partial if u.endswith(".json")]),
             "partial_names": sorted(u[:-5] for u in partial if u.endswith(".json")),
             "totals": tot, "cells": cells, "unit_seconds": unit_seconds,
             "hits": (s.get("hits") or [])[:5],
             "tarball": os.path.basename(tar_path), "tarball_sha256": tar_sha,
             "module_hashes": {k: v for k, v in s.items() if k.endswith("_sha256")},
             "kak71_sha256": k71_hash,
             "made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    with open(os.path.join(a.out_root, name + "-check.json"), "w") as fh:
        json.dump(check, fh, indent=1)
    print("CHECK %s rc=%s units=%s/%s files=%d partial=%d controls_ok=%s hits=%s allowed=%s "
          "leaves=%s statement=%s" % (name, rc, tot.get("units_done"), tot.get("units_total"),
                                      check["unit_files"], check["partial_files"],
                                      check["controls_ok"], tot.get("hits_total"),
                                      tot.get("hits_allowed"), tot.get("leaves"),
                                      check["statement"]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
