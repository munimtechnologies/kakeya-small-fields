# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Setup for job kakeya-r7c-52-v1 (k84, lineage A at T = 52): route 7c (k81) over every cell.

Unchanged from the boot10.py of job kakeya-r7c-51-v1 (k83), which passed: download the
published k81 files from munimtechnologies/kakeya-small-fields (main) and check that every
file's sha256 equals the hash job kakeya-r7c-sample-v1 recorded in its boot8.json (the same
hashes kakeya-r7c-51-v1 matched on 2026-12-23). Any download failure or hash mismatch stops
the job before anything runs. Then run boot8.py (build kak81.c, then boot7.py -> boot.py ->
fetch.py, unchanged)."""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main/"
FILES = {   # repo path: (local path, sha256 recorded by kakeya-r7c-sample-v1 in boot8.json)
    "k81/__init__.py": ("k81/__init__.py",
                        "6c6ec57de9f82ef42d82760f144a4571cb16b3cd6de33aaa7aa9fd65e8ab1fa1"),
    "k81/kak81.c": ("k81/kak81.c",
                    "dc6ec617984b80cb2439043db2b552f6364b6c2b36dd688ad972ca5d1306674c"),
    "k81/kern81.py": ("k81/kern81.py",
                      "13d2a2b1f69e701e09acb37cfaec6312fd61c9d3ad056ba1bbeb06b93f6d9a89"),
    "k81/route7c.py": ("k81/route7c.py",
                       "b95004f77784bbfe0fc54b90781bd2e18f3dd30519e6b0b5a11b7ecef46d7cf5"),
    "k81/test_kern81.py": ("k81/test_kern81.py",
                           "ae9c54b885801d27708abf98e2bd4857741781e8a889df26f62ac999ceae7515"),
    "k81/container/run8.py": ("run8.py",
                              "06bbc172765ef2b2a90f008a0a87a0ba86d1a4da35ff1a2d2f8b04e3da671afb"),
    "k81/container/compare8.py": ("compare8.py",
                                  "51f4fa27eaac54a16a1d3492e715cb2d374baeeadd4e01e191cab062a0a853ac"),
    "k81/container/tests8.py": ("tests8.py",
                                "e7b53fbe90c89bc8c575387617112cd75e38debe6207f54bb20f6e77ffdb3c6b"),
    "k81/container/boot8.py": ("boot8.py",
                               "9b7a1d1eb7b78a6fd702108d76dfc9ceecf444d54fe99f4b34c22829a2a45ad5"),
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
        h = hashlib.sha256(data).hexdigest()
        got[rel] = h
        ok = h == want
        print("%s sha256 %s %s" % (rel, h, "ok" if ok else "MISMATCH (want %s)" % want),
              flush=True)
        if not ok:
            bad.append(rel + " (hash mismatch)")
            continue
        with open(dst, "wb") as fh:
            fh.write(data)
    rec = {"base": BASE, "sha256": got, "failed": bad,
           "made_with": "AI agents working in MV2's name"}
    for d in (here, "/out"):
        if os.path.isdir(d):
            try:
                with open(os.path.join(d, "boot10.json"), "w") as fh:
                    json.dump(rec, fh, indent=1)
            except Exception as exc:
                print("could not write boot10.json in", d, repr(exc), flush=True)
    if bad:
        print("BOOT10 FAILED:", bad, flush=True)
        return 1
    print("boot10 ok: all %d k81 files equal the passing sample's" % len(FILES), flush=True)
    return subprocess.call([sys.executable, os.path.join(here, "boot8.py")])


if __name__ == "__main__":
    sys.exit(main())
