# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Run k82/test_kern82.py inside the sealed job (where the kernel builds and route 4 imports,
so nothing should be skipped) and write OUT/tests9.json.  Always exits 0."""
import io
import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
K82 = os.path.join(HERE, "k82")
for _p in (K82, os.path.join(HERE, "k72"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def main():
    out_root = sys.argv[1] if len(sys.argv) > 1 else "/out"
    os.makedirs(out_root, exist_ok=True)
    t0 = time.time()
    rec = {"ok": False, "run": 0, "skipped": None, "failures": None, "errors": None}
    try:
        suite = unittest.defaultTestLoader.loadTestsFromName("test_kern82")
        buf = io.StringIO()
        res = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
        rec.update({"ok": res.wasSuccessful(), "run": res.testsRun,
                    "skipped": len(res.skipped), "failures": len(res.failures),
                    "errors": len(res.errors),
                    "skipped_why": [[str(t), why] for t, why in res.skipped],
                    "failure_text": [[str(t), tb[-1500:]] for t, tb in res.failures + res.errors],
                    "log": buf.getvalue()[-6000:]})
    except Exception as exc:
        rec["load_error"] = repr(exc)[-2000:]
    try:
        import kern82 as K
        rec["kernel"] = K.info()
    except Exception as exc:
        rec["kernel"] = {"error": repr(exc)[-500:]}
    rec["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(out_root, "tests9.json"), "w") as fh:
        json.dump(rec, fh, indent=1)
    print("TESTS9 ok=%s run=%s skipped=%s failures=%s errors=%s %.0fs" % (
        rec["ok"], rec["run"], rec["skipped"], rec["failures"], rec["errors"], rec["seconds"]),
        flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
