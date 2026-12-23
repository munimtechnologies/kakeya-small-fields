# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Job kakeya-k83-cross-v1: run the k83 cross-lineage test on the PUBLIC files.

Downloads k83/cross51.py, k83/test_cross51.py and the published records of both lineages
from munimtechnologies/kakeya-small-fields (main) into a fresh folder, waiting up to about
three hours for them to appear (they are committed after the run that filed this job). Then
runs the unittest and `cross51.py --write`, prints their lines, and copies cross51.json and
the downloaded files' sha256 list to /out. Exit 0 always; the verdict is the CROSS51 line."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main/"
FILES = ["k83/cross51.py", "k83/test_cross51.py"]
for leaf in ("progress.log", "summary.json", "done.txt", "controls.json"):
    FILES.append("k83/results/r7c-51a/" + leaf)
    for d in ("kakeya-r4-51h", "kakeya-r4-51bc"):
        FILES.append("k83/results/r4c-51/%s/%s" % (d, leaf))
FILES.append("k83/results/r4c-51/k82-check.json")
WAIT_ROUNDS = 36          # every 5 minutes, about three hours


def get(rel):
    try:
        with urllib.request.urlopen(BASE + rel, timeout=60) as r:
            return r.read()
    except Exception as exc:
        print("missing", rel, repr(exc)[:120], flush=True)
        return None


def main():
    root = "/tmp/k83x"
    shutil.rmtree(root, ignore_errors=True)
    got = {}
    for rnd in range(WAIT_ROUNDS):
        for rel in FILES:
            if rel in got:
                continue
            data = get(rel)
            if data is not None:
                dst = os.path.join(root, *rel.split("/"))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, "wb") as fh:
                    fh.write(data)
                got[rel] = hashlib.sha256(data).hexdigest()
        if len(got) == len(FILES):
            break
        print("round %d: %d/%d files public" % (rnd, len(got), len(FILES)), flush=True)
        time.sleep(300)
    os.makedirs("/out", exist_ok=True)
    with open("/out/fetched.json", "w") as fh:
        json.dump({"base": BASE, "sha256": got, "missing": sorted(set(FILES) - set(got))}, fh,
                  indent=1)
    if len(got) != len(FILES):
        print("CROSS51 pass=None files_missing=%d" % (len(FILES) - len(got)), flush=True)
        return 0
    k83 = os.path.join(root, "k83")
    t = subprocess.run([sys.executable, "-m", "unittest", "-v", "test_cross51"], cwd=k83,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(t.stdout[-3000:], flush=True)
    print("TESTS_CROSS51 %s" % ("OK" if t.returncode == 0 else "FAILED"), flush=True)
    c = subprocess.run([sys.executable, "cross51.py", "--write"], cwd=k83,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(c.stdout[-3000:], flush=True)
    src = os.path.join(k83, "cross51.json")
    if os.path.exists(src):
        shutil.copy(src, "/out/cross51.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
