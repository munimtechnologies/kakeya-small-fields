# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""k72 route 3, start-method safe: k71/kak71.py (route 1 with the profile prune) run so that
EVERY worker process uses the pruned enumeration, whatever the multiprocessing start method.

Why this file exists.  kak71 installs its prune (kak58.leaves -> leaves71) when it is imported.
kak68's pool runs kak68._work.  Under "fork" (Python <= 3.13 on Linux, the sealed containers)
the workers inherit the patched module, so kak71 alone is pruned there.  Under "forkserver"
(the Linux default from Python 3.14, e.g. Inspiron) or "spawn" (Windows) a worker imports
kak68 afresh, never imports kak71, and would silently run the UNPRUNED search: still correct,
just slow, and the timing would be mislabelled.  Here kak68._work is replaced by _work72,
which lives in this module (so unpickling it in a worker imports kak72 -> kak71 -> install)
and re-installs the prune before every task.  Each unit record gets pruned = True/False
(K.leaves is leaves71 in that process) and the runner name.

Nothing else changes: the search, the controls and the summary are kak71 -> kak68.

Run: python kak72.py --out DIR --T 50 [--workers 4] [--hours 11] [--cells "8,9"] [--reverse]
                     [--sample N] [--unit-cap SECONDS]        (the kak68 options)"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR71 = os.path.join(ROOT, "k71")
for _p in (HERE, DIR71):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kak71 as P  # noqa: E402  (installs leaves71 on import)

H = P.H            # k68/kak68.py
K = P.K            # k58/kak58.py
if not hasattr(H, "_work_orig72"):
    H._work_orig72 = H._work


def module_hash():
    with open(os.path.abspath(__file__), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _work72(task):
    P.install()
    r = H._work_orig72(task)
    if isinstance(r, dict):
        r["pruned"] = K.leaves is P.leaves71
        r["pid"] = os.getpid()
        if r.get("kind") == "unit":
            r["runner"] = "k72/kak72 (k71 leaves71 in every worker)"
            out_dir = task[10] if len(task) > 10 else None
            sub = {"done": "units", "partial": "partial"}.get(r.get("status"))
            if out_dir and sub:
                try:   # kak68._work wrote the file before these fields existed
                    H.G._write_json(os.path.join(out_dir, sub, "%d-%d-%d.json" % (
                        r["a"], r["b"], r["rep_index"])), r)
                except Exception:
                    pass
    return r


def install():
    P.install()
    H._work = _work72


install()


def main(argv=None):
    install()
    print("k72: route 3 with leaves71 installed in every worker; kak72 sha256 %s"
          % module_hash(), flush=True)
    return P.main(argv)


if __name__ == "__main__":
    sys.exit(main())
