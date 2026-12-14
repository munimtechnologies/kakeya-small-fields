# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Setup for the k75 route-6 rerun: download the published k75 files (route6.py must be the exact
file whose control ran on 2026-12-12, sha256 71728a3f...), then run boot.py for k72 and older."""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main/"
FILES = {
    "k75/__init__.py": ("k75/__init__.py", ""),
    "k75/route6.py": ("k75/route6.py",
                      "71728a3f643337a9a239d01a60aa42080e319e886ee02c64bfad4071fc8127cb"),
    "k75/test_route6.py": ("k75/test_route6.py", ""),
    "k75/container/run6.py": ("run6.py", ""),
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
    with open(os.path.join(here, "boot6.json"), "w") as fh:
        json.dump({"base": BASE, "sha256": got, "failed": bad}, fh, indent=1)
    if bad:
        print("BOOT6 FAILED:", bad, flush=True)
        return 1
    print("boot6 ok", flush=True)
    return subprocess.call([sys.executable, os.path.join(here, "boot.py")])


if __name__ == "__main__":
    sys.exit(main())
