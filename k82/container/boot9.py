# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Setup for the k82 jobs: download the published k82 files from
munimtechnologies/kakeya-small-fields (the kernel, its wrapper, route4c, the test and the job
scripts), record their sha256 in boot9.json, run boot.py (the k73 bootstrap: k72 container and
modules, then fetch.py for the older modules), then build the kernel once (so parallel workers
only load it) and record the compiler result.  Nothing unpublished runs: the files are taken
from the public repository, and a file still missing after about an hour stops the job."""
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main/"
FILES = {   # repo path: local path
    "k82/__init__.py": "k82/__init__.py",
    "k82/kak82.c": "k82/kak82.c",
    "k82/kern82.py": "k82/kern82.py",
    "k82/route4c.py": "k82/route4c.py",
    "k82/test_kern82.py": "k82/test_kern82.py",
    "k82/container/run9.py": "run9.py",
    "k82/container/tests9.py": "tests9.py",
}
WAIT_ROUNDS = 60       # a file not yet published: look again every minute, about an hour


def fetch(rel):
    for rnd in range(WAIT_ROUNDS):
        for attempt in range(3):
            try:
                with urllib.request.urlopen(BASE + rel, timeout=60) as r:
                    return r.read()
            except Exception as exc:
                code = getattr(exc, "code", None)
                print("retry", rel, rnd, attempt, repr(exc)[:200], flush=True)
                if code == 404:
                    break
        time.sleep(60)
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    got, bad = {}, []
    for rel, local in FILES.items():
        dst = os.path.join(here, *local.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        data = fetch(rel)
        if data is None:
            bad.append(rel + " (download failed)")
            continue
        with open(dst, "wb") as fh:
            fh.write(data)
        got[rel] = hashlib.sha256(data).hexdigest()
        print("%s sha256 %s recorded" % (rel, got[rel]), flush=True)
    rec = {"base": BASE, "sha256": got, "failed": bad}
    if not bad:
        rc = subprocess.call([sys.executable, os.path.join(here, "boot.py")])
        rec["boot_rc"] = rc
        if rc != 0:
            bad.append("boot.py rc=%s" % rc)
    if not bad:
        sys.path.insert(0, os.path.join(here, "k82"))
        try:
            import kern82 as K
            K.load()
            rec["kernel"] = K.info()
            rec["kernel_ok"] = K.info()["available"]
        except Exception as exc:
            rec["kernel_ok"] = False
            rec["kernel"] = {"error": repr(exc)[-1500:]}
    rec["failed"] = bad
    with open(os.path.join(here, "boot9.json"), "w") as fh:
        json.dump(rec, fh, indent=1)
    if os.path.isdir("/out"):
        try:
            with open(os.path.join("/out", "boot9.json"), "w") as fh:
                json.dump(rec, fh, indent=1)
        except Exception as exc:
            print("could not write /out/boot9.json", repr(exc), flush=True)
    if bad:
        print("BOOT9 FAILED:", bad, flush=True)
        return 1
    print("boot9 ok kernel_ok=%s" % rec.get("kernel_ok"), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
