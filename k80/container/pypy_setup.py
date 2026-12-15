# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k80 setup: install the official PyPy 3.12 release (v8.1.1, pypy.org) into ./pypy inside the
sealed python:3.12 container, record its sha256 and version in pypy.json (and /out/pypy.json),
then run boot.py (the k73 bootstrap) so the unchanged, hash-checked search modules are present.
The search modules are pure Python; PyPy only changes how fast they run, never what they do.
A sha256 different from the one pypy.org lists is recorded as a warning, not hidden."""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

URL = "https://downloads.python.org/pypy/pypy3.12-v8.1.1-linux64.tar.gz"
LISTED_SHA256 = "19c877d8afcdf15bd7a05cb757ed7a8ad78a2f974cbbef942c3fc7b1c8586b99"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    tgz = os.path.join(here, "pypy.tar.gz")
    data = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(URL, timeout=300) as r:
                data = r.read()
            break
        except Exception as exc:
            print("retry", attempt, repr(exc), flush=True)
    rec = {"url": URL, "listed_sha256": LISTED_SHA256}
    if data is None:
        rec["error"] = "download failed"
        print("PYPY SETUP FAILED: download", flush=True)
        _write(rec)
        return 1
    with open(tgz, "wb") as fh:
        fh.write(data)
    rec["sha256"] = hashlib.sha256(data).hexdigest()
    rec["sha256_matches_listed"] = rec["sha256"] == LISTED_SHA256
    if not rec["sha256_matches_listed"]:
        print("WARNING sha256 %s differs from the listed %s" % (rec["sha256"], LISTED_SHA256),
              flush=True)
    rc = subprocess.call(["tar", "xzf", tgz, "-C", here])
    os.remove(tgz)
    src = os.path.join(here, "pypy3.12-v8.1.1-linux64")
    dst = os.path.join(here, "pypy")
    if rc != 0 or not os.path.isdir(src):
        rec["error"] = "extract failed rc=%s" % rc
        _write(rec)
        print("PYPY SETUP FAILED: extract", flush=True)
        return 1
    os.rename(src, dst)
    exe = os.path.join(dst, "bin", "pypy3")
    try:
        ver = subprocess.check_output([exe, "-c", "import sys, platform; print(platform."
                                       "python_implementation(), sys.version.split()[0], "
                                       "sys.pypy_version_info)"], text=True).strip()
    except Exception as exc:
        rec["error"] = "pypy3 does not start: %r" % (exc,)
        _write(rec)
        print("PYPY SETUP FAILED: start", flush=True)
        return 1
    rec["version"] = ver
    rec["exe"] = exe
    _write(rec)
    print("pypy ok:", ver, flush=True)
    return subprocess.call([sys.executable, os.path.join(here, "boot.py")])


def _write(rec):
    here = os.path.dirname(os.path.abspath(__file__))
    rec["made_with"] = "AI agents working in MV2's name"
    for d in (here, "/out"):
        if os.path.isdir(d):
            try:
                with open(os.path.join(d, "pypy.json"), "w") as fh:
                    json.dump(rec, fh, indent=1)
            except Exception as exc:
                print("could not write pypy.json in", d, repr(exc), flush=True)


if __name__ == "__main__":
    sys.exit(main())
