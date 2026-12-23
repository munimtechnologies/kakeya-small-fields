# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name.
"""k73 bootstrap for sealed jobs: download the published k72 container (run_job.py, fetch.py)
and the k72 search modules from munimtechnologies/kakeya-small-fields into this folder, record
their sha256 in boot.json, then run fetch.py (which downloads and checks the older modules).
An empty expected hash means no earlier run recorded it; it is recorded here."""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main/"
FILES = {   # repo path: (local path, expected sha256 prefix)
    "k72/container/run_job.py": ("run_job.py", ""),
    "k72/container/fetch.py": ("fetch.py", ""),
    "k72/__init__.py": ("k72/__init__.py", ""),
    "k72/kak72.py": ("k72/kak72.py", ""),
    "k72/route4.py": ("k72/route4.py",
                      "f7f0dfe2c09163eb42e080eee4d5668be78a66c7f5a8e7a0b2601ebfd7cd4f67"),
}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    got, bad = {}, []
    for rel, (local, want) in FILES.items():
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
        h = hashlib.sha256(data).hexdigest()
        got[rel] = h
        ok = h.startswith(want)
        print("%s sha256 %s %s" % (rel, h, ("ok" if want else "recorded") if ok
                                   else "MISMATCH (want %s)" % want), flush=True)
        if not ok:
            bad.append(rel)
    with open(os.path.join(here, "boot.json"), "w") as fh:
        json.dump({"base": BASE, "sha256": got, "failed": bad}, fh, indent=1)
    out = "/out"
    if os.path.isdir(out):
        try:
            with open(os.path.join(out, "boot.json"), "w") as fh:
                json.dump({"base": BASE, "sha256": got, "failed": bad}, fh, indent=1)
        except Exception as exc:
            print("could not write /out/boot.json", repr(exc), flush=True)
    if bad:
        print("BOOT FAILED:", bad, flush=True)
        return 1
    print("boot ok", flush=True)
    return subprocess.call([sys.executable, os.path.join(here, "fetch.py")])


if __name__ == "__main__":
    sys.exit(main())
