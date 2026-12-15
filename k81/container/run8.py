# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Run route 7c (k81/route7c.py: k79's route 7 with its search in C) in a sealed container and
pack its output.

Order: control8 first (leaves7c against the Python search pair by pair, kernel really used,
no fallback, hit closures equal); if it fails, the search is not run.  Then kak68.main with
route 7c installed (kak68's 12 controls run through leaves7c and stop the run if they fail),
then the folder is packed into OUT_ROOT/<name>.tar.gz and a check is written to
OUT_ROOT/<name>-check.json.

  python run8.py --T 52 --cells 9,9 --tag s99 --sample 3 --workers 4 --hours 3
  python run8.py ... --positional 0      the positional cut off: route 3's search in C
Output name: kakeya-r7c-<T><tag> (kakeya-r3c-<T><tag> with --positional 0).
--control-from FILE reuses a passed control8.json of an earlier step of the same job.
--sample/--unit-cap make it a cost sample (no claim).  Always exits 0."""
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
for _p in (os.path.join(HERE, "k81"),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

UNIT_KEYS = ("seconds", "steps", "b_sets", "canonical", "leaves", "hits_total", "hits_allowed",
             "prune_cuts", "pos_cuts", "nodes7", "pruned", "positional", "kernel_calls",
             "py_fallbacks", "runner", "status", "k0", "k1", "k2", "k3", "k4", "k5", "k6", "k7")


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
                out[u[:-5]] = {k: r.get(k) for k in UNIT_KEYS}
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
    ap.add_argument("--positional", type=int, default=1)
    ap.add_argument("--control-from", default="")
    a = ap.parse_args()
    positional = a.positional != 0
    os.environ["KAK81_POSITIONAL"] = "1" if positional else "0"   # read in every worker
    name = "kakeya-r%s-%d%s" % ("7c" if positional else "3c", a.T, a.tag)
    final = os.path.join(a.out_root, name)
    wd = pick_dir(a.persist, final)
    print("job %s workdir %s positional=%s" % (name, wd, positional), flush=True)
    t0 = time.time()
    rc, err, c8, kernel = None, None, None, None
    try:
        import route7c
        kernel = route7c.C8.info()
        c8 = load(os.path.join(wd, "control8.json"))
        if not (c8 and c8.get("ok")) and a.control_from:
            c8 = load(a.control_from)
            if c8 and c8.get("ok"):
                c8["reused_from"] = a.control_from
        if not (c8 and c8.get("ok")):
            c8 = route7c.control8()
        with open(os.path.join(wd, "control8.json"), "w") as fh:
            json.dump(c8, fh, indent=1, default=str)
        print("control8 ok=%s pairs=%s mismatches=%s nodes=%s pos_cuts=%s kernel_calls=%s "
              "fallbacks=%s python_slow=%s small_ok=%s real_ok=%s closure_ok=%s error=%s" % (
                  c8.get("ok"), c8.get("pairs_compared"), c8.get("mismatches"),
                  c8.get("nodes_compared"), c8.get("pos_cuts_compared"), c8.get("kernel_calls"),
                  c8.get("py_fallbacks"), c8.get("python_slow"), c8.get("small_ok"),
                  c8.get("real_ok"), c8.get("closure_ok"), c8.get("error")), flush=True)
        if c8.get("ok"):
            argv = ["--out", wd, "--T", str(a.T), "--workers", str(a.workers),
                    "--hours", str(a.hours), "--reverse"]
            if a.cells:
                argv += ["--cells", a.cells.replace("+", ";")]
            if a.sample:
                argv += ["--sample", str(a.sample)]
            if a.unit_cap:
                argv += ["--unit-cap", str(a.unit_cap)]
            rc = route7c.main(argv)
        else:
            rc = 8
            print("CONTROL8 FAILED; search not run", flush=True)
    except SystemExit as exc:
        rc = exc.code
    except Exception:
        err = traceback.format_exc()[-3000:]
        print(err, flush=True)
    secs = round(time.time() - t0, 1)
    tar_path, tar_sha = "", None
    try:
        os.makedirs(final, exist_ok=True)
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
    check = {"job": name, "route": "7c" if positional else "3c", "positional": positional,
             "T": a.T, "cells_arg": a.cells, "sample": a.sample, "unit_cap": a.unit_cap,
             "rc": rc, "error": err, "seconds": secs, "statement": s.get("statement"),
             "kernel": kernel, "control8_ok": bool(c8 and c8.get("ok")), "control8": c8,
             "controls_ok": bool(c.get("ok")),
             "unit_files": len(done), "partial_files": len(part),
             "units_pruned_all": all(v.get("pruned") for v in done.values()) if done else None,
             "units_positional_all": (all(v.get("positional") == positional
                                          for v in done.values()) if done else None),
             "units_kernel_all": (all((v.get("kernel_calls") or 0) > 0
                                      and (v.get("py_fallbacks") or 0) == 0
                                      for v in done.values()) if done else None),
             "totals": s.get("totals"), "done_units": done, "partial_units": part,
             "hits": (s.get("hits") or [])[:5], "tarball": os.path.basename(tar_path),
             "tarball_sha256": tar_sha,
             "made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    with open(os.path.join(a.out_root, name + "-check.json"), "w") as fh:
        json.dump(check, fh, indent=1, default=str)
    tot = s.get("totals") or {}
    print("CHECK %s rc=%s control8=%s controls=%s units=%s/%s files=%d partial=%d kernel_all=%s "
          "hits=%s allowed=%s statement=%s" % (
              name, rc, check["control8_ok"], check["controls_ok"], tot.get("units_done"),
              tot.get("units_total"), len(done), len(part), check["units_kernel_all"],
              tot.get("hits_total"), tot.get("hits_allowed"), check["statement"]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
