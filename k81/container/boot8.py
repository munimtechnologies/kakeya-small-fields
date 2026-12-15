# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Setup for the k81 route-7c jobs.

1. Record the sha256 of the k81 files in this folder (they are the files committed as k81/ in
   munimtechnologies/kakeya-small-fields in the same run that filed the job) in boot8.json.
2. Build kak81.c into k81/libkak81.so with the container's C compiler (gcc in the official
   python image).  If no compiler is found, try once to install gcc with apt-get.
3. Run boot7.py (k79 files, then the k73 bootstrap and fetch.py for k50 ... k72).
A kernel that does not build is recorded, and the job goes on: run8.py then reports that the
kernel is missing and runs no search."""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
K81 = os.path.join(HERE, "k81")
FILES = ("k81/__init__.py", "k81/kak81.c", "k81/kern81.py", "k81/route7c.py",
         "k81/test_kern81.py", "run8.py", "compare8.py", "tests8.py", "boot8.py")


def sha(path):
    try:
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except Exception:
        return None


def write(rec):
    for d in (HERE, "/out"):
        if os.path.isdir(d):
            try:
                with open(os.path.join(d, "boot8.json"), "w") as fh:
                    json.dump(rec, fh, indent=1)
            except Exception as exc:
                print("could not write boot8.json in", d, repr(exc), flush=True)


def main():
    rec = {"sha256": {f: sha(os.path.join(HERE, *f.split("/"))) for f in FILES},
           "made_with": "AI agents working in MV2's name"}
    if K81 not in sys.path:
        sys.path.insert(0, K81)
    import kern81
    lib = kern81.load()
    rec["first_try"] = kern81.info()
    if lib is None:
        print("kernel not built:", kern81.info()["error"], flush=True)
        try:
            r1 = subprocess.run(["apt-get", "update"], capture_output=True, text=True,
                                timeout=600)
            r2 = subprocess.run(["apt-get", "install", "-y", "--no-install-recommends", "gcc",
                                 "libc6-dev"], capture_output=True, text=True, timeout=900)
            rec["apt"] = {"update_rc": r1.returncode, "install_rc": r2.returncode,
                          "tail": (r2.stdout or "")[-800:] + (r2.stderr or "")[-800:]}
        except Exception as exc:
            rec["apt"] = {"error": repr(exc)[:500]}
        kern81.reset()
        lib = kern81.load()
    rec["kernel"] = kern81.info()
    rec["kernel_ok"] = lib is not None
    try:
        rec["gcc_version"] = subprocess.run(["gcc", "--version"], capture_output=True,
                                            text=True, timeout=60).stdout.splitlines()[0]
    except Exception as exc:
        rec["gcc_version"] = repr(exc)[:200]
    write(rec)
    print("boot8 kernel_ok=%s %s" % (rec["kernel_ok"], rec["kernel"]), flush=True)
    return subprocess.call([sys.executable, os.path.join(HERE, "boot7.py")])


if __name__ == "__main__":
    sys.exit(main())
