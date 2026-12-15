# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Setup for the k79 route-7 jobs: download the published k79 files from
munimtechnologies/kakeya-small-fields (route7.py, its test, run7.py, compare7.py), record their
sha256 in boot7.json, then run boot.py (the k73 bootstrap: k72 container and modules, then
fetch.py for k50 ... k71).  Nothing unpublished runs: a missing file stops the job."""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main/"
FILES = {   # repo path: local path
    "k79/__init__.py": "k79/__init__.py",
    "k79/route7.py": "k79/route7.py",
    "k79/test_route7.py": "k79/test_route7.py",
    "k79/container/run7.py": "run7.py",
    "k79/container/compare7.py": "compare7.py",
}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    got, bad = {}, []
    for rel, local in FILES.items():
        dst = os.path.join(here, *local.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        data = None
        for attempt in range(5):
            try:
                with urllib.request.urlopen(BASE + rel, timeout=60) as r:
                    data = r.read()
                break
            except Exception as exc:
                print("retry", rel, attempt, repr(exc), flush=True)
        if data is None:
            bad.append(rel + " (download failed)")
            continue
        with open(dst, "wb") as fh:
            fh.write(data)
        got[rel] = hashlib.sha256(data).hexdigest()
        print("%s sha256 %s recorded" % (rel, got[rel]), flush=True)
    rec = {"base": BASE, "sha256": got, "failed": bad}
    with open(os.path.join(here, "boot7.json"), "w") as fh:
        json.dump(rec, fh, indent=1)
    if os.path.isdir("/out"):
        try:
            with open(os.path.join("/out", "boot7.json"), "w") as fh:
                json.dump(rec, fh, indent=1)
        except Exception as exc:
            print("could not write /out/boot7.json", repr(exc), flush=True)
    if bad:
        print("BOOT7 FAILED:", bad, flush=True)
        return 1
    print("boot7 ok", flush=True)
    return subprocess.call([sys.executable, os.path.join(here, "boot.py")])


if __name__ == "__main__":
    sys.exit(main())
