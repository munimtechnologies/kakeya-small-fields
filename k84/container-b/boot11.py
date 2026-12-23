# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Setup for job kakeya-r4c-52-v1 (k84, lineage B at T = 52): route 4c (k82) over every cell.

boot9.py of job kakeya-r4c-check-v1 (whose kernel gate passed on 2026-12-16, K82 CHECK
gate_pass=True), with one change: every downloaded k82 file must have the sha256 that job
recorded in its boot9.json. A download failure or a mismatch stops the job before anything
runs. Then run boot.py (the k73 bootstrap: k72 container and modules, then fetch.py for the
older modules) and build the kernel once, so parallel workers only load it."""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/munimtechnologies/kakeya-small-fields/main/"
FILES = {   # repo path: (local path, sha256 recorded by kakeya-r4c-check-v1 in boot9.json)
    "k82/__init__.py": ("k82/__init__.py",
                        "6c6ec57de9f82ef42d82760f144a4571cb16b3cd6de33aaa7aa9fd65e8ab1fa1"),
    "k82/kak82.c": ("k82/kak82.c",
                    "b4014a90bfbc127179eec7116c88eaca30b93cdc820bfbcfbc21dc6d8be2d14d"),
    "k82/kern82.py": ("k82/kern82.py",
                      "0273eb611855ae14c65cab076d293013cdfa8573497d30b135c540509060f359"),
    "k82/route4c.py": ("k82/route4c.py",
                       "b7c911a895b90682f034569eda8e918185527b6d99f3230beffdee110476a7f0"),
    "k82/test_kern82.py": ("k82/test_kern82.py",
                           "455d49c15074a8eee1b1b5879f4b8b4b36b6649354c6cdd177d0fbbfc560ff7b"),
    "k82/container/run9.py": ("run9.py",
                              "03c890da919ab24c6fef092c0f00900a2015399e5b213afb262818836d799e23"),
    "k82/container/tests9.py": ("tests9.py",
                                "a46b56689af0742dedc80666f124134d0b1f3e2c4dbc62d9c21923cc60430415"),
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
                print("retry", rel, attempt, repr(exc)[:200], flush=True)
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
    for d in (here, "/out"):
        if os.path.isdir(d):
            for name in ("boot11.json", "boot9.json"):   # boot9.json: the name the k82 scripts know
                try:
                    with open(os.path.join(d, name), "w") as fh:
                        json.dump(rec, fh, indent=1)
                except Exception as exc:
                    print("could not write", name, "in", d, repr(exc), flush=True)
    if bad:
        print("BOOT11 FAILED:", bad, flush=True)
        return 1
    print("boot11 ok: all %d k82 files equal kakeya-r4c-check-v1's; kernel_ok=%s"
          % (len(FILES), rec.get("kernel_ok")), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
