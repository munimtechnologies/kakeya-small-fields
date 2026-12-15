# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Run the k81 unit tests inside the sealed job and write what happened to /out/tests8.json.
Always exits 0, so a failing test is recorded (and graded as a failed prediction) instead of
hiding the later steps' results; run8.py's control8 decides on its own whether a search runs."""
import io
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = "/out" if os.path.isdir("/out") else HERE
    rec = {"made_with": "AI agents working in MV2's name; not checked by a human mathematician"}
    try:
        suite = unittest.defaultTestLoader.discover(os.path.join(HERE, "k81"))
        buf = io.StringIO()
        res = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
        text = buf.getvalue()
        print(text, flush=True)
        rec.update({"run": res.testsRun, "failures": len(res.failures),
                    "errors": len(res.errors),
                    "skipped": [[str(t), why] for t, why in res.skipped],
                    "ok": bool(res.wasSuccessful() and res.testsRun > 0),
                    "all_ran": bool(res.wasSuccessful() and res.testsRun > 0
                                    and not res.skipped),
                    "details": [[str(t), tb[-1500:]] for t, tb in res.failures + res.errors],
                    "tail": text[-3000:]})
    except Exception as exc:
        rec.update({"ok": False, "all_ran": False, "error": repr(exc)[:1000]})
    with open(os.path.join(out_dir, "tests8.json"), "w") as fh:
        json.dump(rec, fh, indent=1)
    print("TESTS8 ok=%s all_ran=%s run=%s failures=%s errors=%s skipped=%s" % (
        rec.get("ok"), rec.get("all_ran"), rec.get("run"), rec.get("failures"),
        rec.get("errors"), len(rec.get("skipped") or [])), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
