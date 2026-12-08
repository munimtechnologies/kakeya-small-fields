# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name.
"""Fetch the unchanged, already published search modules of munimtechnologies/kakeya-small-fields
into this folder and check their sha256 (k72 jobs).  k72/ itself ships inside the job folder.
An empty expected prefix means: no earlier run recorded the hash; it is printed and written to
fetched.json so the run records exactly which code it used."""
import hashlib
import json
import os
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main/"
FILES = {
    "k50/exact50.py": "bbc661ce",
    "k52/indep52.py": "47cb3efb5339d2930719979013793774ff152e0771ec3ceaa5397da6fe63d587",
    "k58/kak58.py": "c7aa6c6d1adfc7cd7c490f9e355165183971fbcd79935b0faed7dd935012353d",
    "k60/kak60.py": "0fd96d97174bad753ab1cf0b49a15b9f95d273595875d8feb8361cb80107e267",
    "k64/kak64.py": "280e7b350aed1e067474d59bc87068515219c4ff8c7dd370f81c763fdbe8318f",
    "k65/route48.py": "59e9291a",
    "k68/kak68.py": "591f598d70c15dc2981d5678dbf805bb041bd4c182d4e886c495b9df1dce4dd3",
    "k68/route2_t.py": "",
    "k71/kak71.py": "",
}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    bad = []
    got = {}
    for rel, want in FILES.items():
        dst = os.path.join(here, *rel.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        init = os.path.join(os.path.dirname(dst), "__init__.py")
        if not os.path.exists(init):
            with open(init, "w") as fh:
                fh.write("# SPDX-License-Identifier: Apache-2.0\n")
        data = None
        for attempt in range(5):
            try:
                with urllib.request.urlopen(BASE + rel, timeout=60) as r:
                    data = r.read()
                break
            except Exception as exc:  # retry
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
    with open(os.path.join(here, "fetched.json"), "w") as fh:
        json.dump({"base": BASE, "sha256": got, "failed": bad}, fh, indent=1)
    if bad:
        print("FETCH FAILED:", bad, flush=True)
        return 1
    print("fetch ok", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
