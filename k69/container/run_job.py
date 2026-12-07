# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Run one full Kakeya search in a sealed container and pack its output.

  --job r1-47   route 1 at T = 47 (k64/kak64.py, unchanged)
  --job r2-47   route 2 at T = 47 (k65/route48.py, unchanged)
  --job r1-48   route 1 at T = 48 (k67/kak67.py)
  --job r2-48   route 2 at T = 48 (k67/route2_48.py = route48 with KMAX 3)

The search writes into --persist (a kept data volume, so a later version of the job resumes) if
it is writable, else into OUT_ROOT/<name>.  At the end the folder is copied to OUT_ROOT/<name>,
packed into OUT_ROOT/<name>.tar.gz, and a short check (statement, controls, per-cell canonical
counts, hits) is written to OUT_ROOT/<name>-check.json and printed."""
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


def run_search(job, argv):
    if job == "r1-47":
        sys.path.insert(0, os.path.join(HERE, "k64"))
        import kak64 as mod
    elif job == "r2-47":
        sys.path.insert(0, os.path.join(HERE, "k65"))
        import route48 as mod
    elif job == "r1-48":
        sys.path.insert(0, os.path.join(HERE, "k67"))
        import kak67 as mod
    elif job == "r2-48":
        sys.path.insert(0, os.path.join(HERE, "k67"))
        import route2_48 as mod
    else:
        raise SystemExit("unknown job " + job)
    return mod.main(argv)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True, choices=["r1-47", "r2-47", "r1-48", "r2-48"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hours", type=float, default=11.0)
    ap.add_argument("--out-root", default="/out")
    ap.add_argument("--persist", default="")
    a = ap.parse_args()
    name = "kakeya-" + a.job
    final = os.path.join(a.out_root, name)
    wd = pick_dir(a.persist, final)
    print("job %s workdir %s" % (a.job, wd), flush=True)
    argv = ["--out", wd, "--workers", str(a.workers), "--hours", str(a.hours), "--reverse"]
    t0 = time.time()
    rc = None
    err = None
    try:
        rc = run_search(a.job, argv)
    except SystemExit as exc:
        rc = exc.code
    except Exception:
        err = traceback.format_exc()[-3000:]
        print(err, flush=True)
    secs = round(time.time() - t0, 1)
    if os.path.abspath(wd) != os.path.abspath(final):
        shutil.copytree(wd, final, dirs_exist_ok=True)
    tar_path = os.path.join(a.out_root, name + ".tar.gz")
    with tarfile.open(tar_path, "w:gz") as tf:
        tf.add(final, arcname=name)
    with open(tar_path, "rb") as fh:
        tar_sha = hashlib.sha256(fh.read()).hexdigest()
    s = load(os.path.join(final, "summary.json")) or {}
    c = load(os.path.join(final, "controls.json")) or {}
    tot = s.get("totals", {})
    cells = {}
    for key, cc in (s.get("cells") or {}).items():
        cells[key] = {"done": cc.get("reps_done"), "of": cc.get("reps_total"),
                      "canonical": cc.get("canonical"), "hits": cc.get("hits_total"),
                      "allowed": cc.get("hits_allowed"), "by_total": cc.get("by_total")}
    units = os.listdir(os.path.join(final, "units")) if os.path.isdir(
        os.path.join(final, "units")) else []
    check = {"job": a.job, "rc": rc, "error": err, "seconds": secs, "T": s.get("T"),
             "statement": s.get("statement"), "controls_ok": bool(c.get("ok")),
             "unit_files": len([u for u in units if u.endswith(".json")]),
             "totals": tot, "cells": cells, "hits": (s.get("hits") or [])[:5],
             "tarball": os.path.basename(tar_path), "tarball_sha256": tar_sha,
             "module_hashes": {k: v for k, v in s.items() if k.endswith("_sha256")},
             "made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    with open(os.path.join(a.out_root, name + "-check.json"), "w") as fh:
        json.dump(check, fh, indent=1)
    print("CHECK %s rc=%s units=%s/%s files=%d controls_ok=%s hits=%s allowed=%s statement=%s" % (
        a.job, rc, tot.get("units_done"), tot.get("units_total"), check["unit_files"],
        check["controls_ok"], tot.get("hits_total"), tot.get("hits_allowed"),
        check["statement"]), flush=True)
    # Always 0, so a later step of the same job still runs; rc is in the CHECK line and file.
    return 0


if __name__ == "__main__":
    sys.exit(main())
